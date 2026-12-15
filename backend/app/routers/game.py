from __future__ import annotations
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.db import engine
from app.models.game import Game, Store, Product, Stock, Operation, Rule, Adaptation, Signal, AutoLog
from app.models.users import User
from app.services.economy import (CAPACITY, RENT, UPGRADE, BRANCH, RESERVE, transaction, record, stock_rows, get_store, get_stock, add_catalog, purchase, sale, auto, fail)
from app.services.simulation import simulate_day
from app.schemas.game import Trade, Price, Money, Days, RuleIn, Expand, Alpha
from app.dependencies import current_user
router = APIRouter(tags=['Game'])

def op_json(o,pnames):
    return {k:getattr(o,k) for k in ['id','day','store_id','product_id','kind','quantity','unit_price','cash_delta','stock_delta','inventory_delta','cogs','cash_after','stock_after','note']}|{'product':pnames.get(o.product_id,'—')}

def totals(s,game_id,sid=None,start=1,end=10000000):
    stmt=select(Operation.kind,func.coalesce(func.sum(Operation.cash_delta),0),func.coalesce(func.sum(Operation.cogs),0),func.count()).where(Operation.day.between(start,end), Operation.store_id.in_(select(Store.id).where(Store.game_id==game_id))).group_by(Operation.kind)
    if sid: stmt=stmt.where(Operation.store_id==sid)
    rows={k:(int(v),int(c),int(n)) for k,v,c,n in s.execute(stmt)}
    val=lambda k:rows.get(k,(0,0,0))[0]
    revenue=val('sale'); cogs=rows.get('sale',(0,0,0))[1]; rent=-val('rent'); expand=-val('upgrade'); purchases=-val('purchase')-val('auto_purchase')
    return dict(revenue=revenue,cogs=cogs,rent=rent,expansion=expand,purchases=purchases,withdrawn=-val('withdraw'),profit=revenue-cogs-rent,capital=val('capital'),cash_delta=sum(x[0] for x in rows.values()),operations=sum(x[2] for x in rows.values()),transfer_in=val('transfer_in'),transfer_out=-val('transfer_out'))
@router.get('/api/state')
def state(user: User=Depends(current_user)):
    with Session(engine) as s:
        g=s.get(Game,user.game_id); stores=[]; ps={p.id:p for p in s.scalars(select(Product))}
        for st in s.scalars(select(Store).where(Store.game_id==user.game_id).order_by(Store.id)):
            items=[]
            for x in stock_rows(s,st):
                p=ps[x.product_id]; r=s.get(Rule,(st.id,p.id))
                items.append(dict(id=p.id,name=p.name,category=p.category,cost=p.cost,price=x.price,quantity=x.quantity,value=x.value,forecast=x.forecast,rule=dict(enabled=r.enabled,minimum=r.minimum,target=r.target,adaptive=r.adaptive) if r else None))
            stores.append(dict(id=st.id,name=st.name,level=st.level,cash=st.cash,capacity=CAPACITY[st.level],rent=RENT[st.level],items=items,totals=totals(s,user.game_id,st.id)))
        sig=[dict(id=x.id,day=x.day,store_id=x.store_id,product=ps[x.product_id].name,requested=x.requested,sold=x.sold,old=x.old,new=x.new,alpha=x.alpha,kind=x.kind) for x in s.scalars(select(Signal).where(Signal.store_id.in_(select(Store.id).where(Store.game_id==user.game_id))).order_by(Signal.id.desc()).limit(50))]
        logs=[dict(id=x.id,day=x.day,store_id=x.store_id,product=ps[x.product_id].name,status=x.status,message=x.message,operation_id=x.operation_id) for x in s.scalars(select(AutoLog).where(AutoLog.store_id.in_(select(Store.id).where(Store.game_id==user.game_id))).order_by(AutoLog.id.desc()).limit(50))]
        return dict(day=g.day,stores=stores,stage=3 if len(stores)>1 else stores[0]['level'],alpha=s.get(Adaptation,user.game_id).alpha,totals=totals(s,user.game_id),signals=sig,automation=logs,upgrade_cost=UPGRADE,branch_cost=BRANCH,branch_reserve=RESERVE)
@router.post('/api/purchase')
def buy(b:Trade, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        st=get_store(s,b.store_id,user.game_id);x,p=get_stock(s,st,b.product_id);o=purchase(s,g,st,x,p,b.quantity);return {'id':o.id}
@router.post('/api/sale')
def sell(b:Trade, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        st=get_store(s,b.store_id,user.game_id);x,p=get_stock(s,st,b.product_id);o=sale(s,g,st,x,b.quantity);return {'id':o.id}
@router.post('/api/price')
def price(b:Price, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        st=get_store(s,b.store_id,user.game_id);x,_=get_stock(s,st,b.product_id);x.price=b.price;return {'ok':True}
@router.post('/api/withdraw')
def withdraw(b:Money, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        st=get_store(s,b.store_id,user.game_id);o=record(s,g,st,'withdraw',cash=-b.amount,note='Личные деньги игрока');return {'id':o.id}
@router.post('/api/simulate')
def simulate(b:Days, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        for _ in range(b.days): simulate_day(s,g)
        return {'day':g.day}
@router.post('/api/rule')
def rule(b:RuleIn, user: User=Depends(current_user)):
    if b.target<=b.minimum:fail('Целевой остаток должен быть выше минимального.')
    with transaction(user.game_id) as (s,g):
        st=get_store(s,b.store_id,user.game_id);get_stock(s,st,b.product_id)
        r=s.get(Rule,(st.id,b.product_id)) or Rule(store_id=st.id,product_id=b.product_id);s.add(r)
        for k in ['enabled','minimum','target','adaptive']:setattr(r,k,getattr(b,k))
        return {'ok':True}
@router.post('/api/automation/run')
def run_auto(b:Expand, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        st=get_store(s,b.store_id,user.game_id)
        for x in stock_rows(s,st):auto(s,g,st,x,s.get(Product,x.product_id))
        return {'ok':True}
@router.post('/api/expand')
def expand(b:Expand, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        st=get_store(s,b.store_id,user.game_id)
        if st.level==1:
            record(s,g,st,'upgrade',cash=-UPGRADE,note='Расширение до магазина');st.level=2;st.name='Главный магазин';add_catalog(s,st)
        else:
            if st.cash<BRANCH+RESERVE:fail('Для филиала нужно $10 000 на открытие и $1 000 оборотных средств.')
            record(s,g,st,'upgrade',cash=-BRANCH,note='Открытие филиала')
            n=Store(game_id=user.game_id,name=f'Филиал {s.scalar(select(func.count(Store.id)).where(Store.game_id==user.game_id)) }',level=2,cash=0);s.add(n);s.flush();add_catalog(s,n)
            record(s,g,st,'transfer_out',cash=-RESERVE,note=f'Оборотные средства: {n.name}')
            record(s,g,n,'transfer_in',cash=RESERVE,note=f'Перевод из магазина {st.id}')
        return {'ok':True}
@router.post('/api/adaptation/alpha')
def alpha(b:Alpha, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):s.get(Adaptation,user.game_id).alpha=b.alpha;return {'ok':True}
@router.post('/api/adaptation/reset')
def reset_adaptation(b:Expand, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        st=get_store(s,b.store_id,user.game_id);a=s.get(Adaptation,user.game_id);a.alpha=.3
        for x in stock_rows(s,st):
            old=x.forecast;x.forecast=float(s.get(Product,x.product_id).demand*(2 if st.level==2 else 1))
            s.add(Signal(day=g.day,store_id=st.id,product_id=x.product_id,requested=0,sold=0,old=old,new=x.forecast,alpha=.3,kind='reset'))
        return {'ok':True}
@router.get('/api/operations')
def operations(store_id:int|None=None,kind:str|None=None,q:str='',start:int=1,end:int=10000000,page:int=Query(1,ge=1),size:int=Query(25,ge=1,le=100), user: User=Depends(current_user)):
    with Session(engine) as s:
        filters=[Operation.day.between(start,end),Operation.store_id.in_(select(Store.id).where(Store.game_id==user.game_id))]
        if store_id:
            get_store(s,store_id,user.game_id);filters.append(Operation.store_id==store_id)
        if kind:filters.append(Operation.kind==kind)
        if q:filters.append(Operation.product_id.in_(select(Product.id).where(Product.name.ilike(f'%{q}%'))))
        count=s.scalar(select(func.count()).select_from(Operation).where(*filters))
        aggregate=s.execute(select(func.coalesce(func.sum(Operation.cash_delta),0),func.coalesce(func.sum(Operation.stock_delta),0)).where(*filters)).one()
        rows=s.scalars(select(Operation).where(*filters).order_by(Operation.id.desc()).offset((page-1)*size).limit(size));names={p.id:p.name for p in s.scalars(select(Product))}
        return dict(total=count,page=page,size=size,cash_delta=int(aggregate[0]),stock_delta=int(aggregate[1]),items=[op_json(o,names) for o in rows])
@router.get('/api/finance')
def finance(store_id:int|None=None,start:int=1,end:int=10000000, user: User=Depends(current_user)):
    with Session(engine) as s:
        if store_id: get_store(s,store_id,user.game_id)
        t=totals(s,user.game_id,store_id,start,end);opening=totals(s,user.game_id,store_id,1,start-1)['cash_delta'];return t|{'opening':opening,'closing':opening+t['cash_delta']}
@router.get('/api/audit')
def audit(user: User=Depends(current_user)):
    with Session(engine) as s:
        results=[]
        for st in s.scalars(select(Store).where(Store.game_id==user.game_id).order_by(Store.id)):
            expected=totals(s,user.game_id,st.id)['cash_delta']; discrepancies=[]
            for x in stock_rows(s,st):
                q,v=s.execute(select(func.coalesce(func.sum(Operation.stock_delta),0),func.coalesce(func.sum(Operation.inventory_delta),0)).where(Operation.store_id==st.id,Operation.product_id==x.product_id)).one()
                if q!=x.quantity or v!=x.value: discrepancies.append(x.product_id)
            results.append(dict(store_id=st.id,cash=st.cash,ledger_cash=expected,stock_discrepancies=discrepancies,ok=expected==st.cash and not discrepancies))
        return {'ok':all(r['ok'] for r in results),'stores':results}
@router.get('/api/health')
def health():return {'ok':True}
