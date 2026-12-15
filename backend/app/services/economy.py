import math
from contextlib import contextmanager
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import URL, engine
from app.models.game import Game, Store, Product, Stock, Operation, Rule, AutoLog

CATALOG=[('Хлеб','Продукты',100,200,12,1),('Молоко','Продукты',200,340,9,1),('Вода','Напитки',50,100,17,1),('Яйца','Продукты',250,410,6,1),('Яблоки','Продукты',110,230,8,1),('Сок','Напитки',160,290,7,1),('Кофе','Напитки',400,690,5,2),('Сыр','Продукты',320,520,6,2),('Шоколад','Сладости',110,230,9,2),('Чай','Напитки',230,410,5,2),('Мыло','Бытовые',120,250,4,2),('Шампунь','Бытовые',350,590,4,2)]
CAPACITY={1:200,2:1000}; RENT={1:1000,2:5000}; UPGRADE=300000; BRANCH=1000000; RESERVE=100000

def fail(msg): raise HTTPException(400,msg)
@contextmanager
def transaction(game_id):
    with Session(engine,expire_on_commit=False) as s:
        with s.begin():
            if URL.startswith('sqlite'):
                # Serialize writers for the local fallback; PostgreSQL uses row lock below.
                s.connection().exec_driver_sql('BEGIN IMMEDIATE')
            g=s.scalar(select(Game).where(Game.id==game_id).with_for_update())
            yield s,g

def record(s,g,store,kind,stock=None,qty=0,price=0,cash=0,delta=0,value=0,cogs=0,note=''):
    if store.cash+cash<0: fail('Недостаточно денег в кассе. Операция не проведена.')
    store.cash+=cash
    if stock is not None:
        if stock.quantity+delta<0: fail('Недостаточно товара на складе.')
        stock.quantity+=delta; stock.value+=value
    op=Operation(day=g.day,store_id=store.id,product_id=stock.product_id if stock else None,kind=kind,quantity=qty,unit_price=price,cash_delta=cash,stock_delta=delta,inventory_delta=value,cogs=cogs,cash_after=store.cash,stock_after=stock.quantity if stock else None,note=note)
    s.add(op); s.flush(); return op

def stock_rows(s,store): return list(s.scalars(select(Stock).where(Stock.store_id==store.id).order_by(Stock.product_id)))
def available(s,store): return CAPACITY[store.level]-sum(x.quantity for x in stock_rows(s,store))
def get_store(s,sid,game_id):
    st=s.get(Store,sid)
    if not st or st.game_id != game_id: raise HTTPException(404,'Магазин не найден')
    return st

def get_stock(s,st,pid):
    x=s.get(Stock,(st.id,pid))
    if not x: raise HTTPException(404,'Товар пока недоступен')
    return x,s.get(Product,pid)

def add_catalog(s,st):
    for p in s.scalars(select(Product).where(Product.unlock<=st.level)):
        if not s.get(Stock,(st.id,p.id)):
            s.add(Stock(store_id=st.id,product_id=p.id,price=p.retail,forecast=float(p.demand*(2 if st.level==2 else 1))))
    s.flush()

def purchase(s,g,st,x,p,qty,kind='purchase',note='Поставка'):
    if qty>available(s,st): fail('Недостаточно места на складе.')
    return record(s,g,st,kind,x,qty,p.cost,-qty*p.cost,qty,qty*p.cost,note=note)

def sale(s,g,st,x,qty,note='Продажа'):
    if qty>x.quantity: fail('Нельзя продать больше текущего остатка.')
    cost=x.value if qty==x.quantity else x.value*qty//x.quantity
    return record(s,g,st,'sale',x,qty,x.price,qty*x.price,-qty,-cost,cost,note)

def auto(s,g,st,x,p):
    r=s.get(Rule,(st.id,p.id))
    if not r or not r.enabled: return
    threshold=max(r.minimum,math.ceil(x.forecast)) if r.adaptive else r.minimum
    if x.quantity>=threshold:return
    target=max(r.target,math.ceil(x.forecast*2)) if r.adaptive else r.target
    qty=target-x.quantity
    if qty<=0:return
    status='success'; op=None
    if st.cash<qty*p.cost: status='skipped'; msg=f'Нужно {qty} шт.; недостаточно денег.'
    elif available(s,st)<qty: status='skipped'; msg=f'Нужно {qty} шт.; недостаточно места.'
    else:
        op=purchase(s,g,st,x,p,qty,'auto_purchase',f'Автозаказ: порог {threshold}, цель {target}')
        msg=f'Заказано {qty} шт. по правилу {threshold} → {target}.'
    s.add(AutoLog(day=g.day,store_id=st.id,product_id=p.id,status=status,message=msg,operation_id=op.id if op else None))

