"""Rule-based NPCs: deterministic demand, transactional basket checkout."""
import random
from collections import defaultdict
from sqlalchemy import select
from app.models.customers import CustomerOrder, CustomerOrderItem
from app.models.game import Product, Signal
from app.services.customer_ai import enrich_customers
from app.services.economy import stock_rows, get_stock, sale, auto, fail

NAMES = ['Анна','Михаил','София','Алексей','Елена','Даниил','Мария','Иван','Ольга','Тимур','Алина','Роман']
PERSONALITIES = ['За завтраком','Покупки для семьи','По пути домой','Спешит на работу','Обычные покупки']


def orders_for(s, store_id, day):
    return list(s.scalars(select(CustomerOrder).where(CustomerOrder.store_id==store_id, CustomerOrder.day==day).order_by(CustomerOrder.id)))


def lines_for(s, order):
    return list(s.scalars(select(CustomerOrderItem).where(CustomerOrderItem.order_id==order.id).order_by(CustomerOrderItem.product_id)))


MAX_WAVES = 3

def open_queue(s, g, st):
    existing = orders_for(s, st.id, g.day)
    if any(o.status == "waiting" for o in existing):
        return existing
    wave = max((o.wave for o in existing), default=0) + 1
    if wave > MAX_WAVES:
        return existing
    rng = random.Random(f'{g.seed}:{g.day}:{st.id}:customers:{wave}')
    quantities = {}
    prices = {}
    for stock in stock_rows(s, st):
        p = s.get(Product, stock.product_id)
        prng = random.Random(f'{g.seed}:{g.day}:{st.id}:{p.id}:{wave}')
        ratio = max(.25, min(2.0, p.retail / stock.price))
        quantities[p.id] = max(0, round(p.demand*(2 if st.level==2 else 1)*ratio*prng.uniform(.5,1.5)*(1 if wave==1 else .35)))
        prices[p.id] = stock.price
    if quantities and not any(quantities.values()):
        quantities[rng.choice(list(quantities))]=1
    # A basket can contain one to three different products, 1–3 units each.
    result = []
    while any(quantities.values()):
        available = [pid for pid, qty in quantities.items() if qty]
        rng.shuffle(available)
        order = CustomerOrder(store_id=st.id, day=g.day, name=rng.choice(NAMES), personality=rng.choice(PERSONALITIES), wave=wave, greeting=rng.choice(['Здравствуйте!','Добрый день!','Привет!','Можно, пожалуйста?']), status='waiting')
        s.add(order); s.flush()
        for pid in available[:rng.randint(1,3)]:
            qty = min(quantities[pid], rng.randint(1,3))
            quantities[pid] -= qty
            s.add(CustomerOrderItem(order_id=order.id, product_id=pid, quantity=qty, sold=0, unit_price=prices[pid]))
        result.append(order)
    s.flush()
    baskets=[dict(id=o.id,items=[dict(name=s.get(Product,l.product_id).name,quantity=l.quantity) for l in lines_for(s,o)]) for o in result]
    enriched=enrich_customers(baskets)
    for order in result:
        if order.id in enriched:
            for key,value in enriched[order.id].items(): setattr(order,key,value)
            order.ai_generated=True
    return existing+result


def queue_json(s, g, st):
    orders = []
    for order in orders_for(s, st.id, g.day):
        items = []
        for line in lines_for(s, order):
            stock, product = get_stock(s, st, line.product_id)
            # Waiting orders display current price; historical checkouts keep paid price.
            price = stock.price if order.status=='waiting' else line.unit_price
            items.append(dict(product_id=product.id, name=product.name, quantity=line.quantity,
                              sold=line.sold, unit_price=price, available=stock.quantity))
        orders.append(dict(id=order.id, name=order.name, personality=order.personality,
                           status=order.status, items=items, wave=order.wave, greeting=order.greeting, ai_generated=order.ai_generated,
                           total=sum(i['quantity']*i['unit_price'] for i in items),
                           paid=sum(i['sold']*i['unit_price'] for i in items)))
    return dict(day=g.day, store_id=st.id, orders=orders, wave=max((o["wave"] for o in orders),default=0), max_waves=MAX_WAVES)


def checkout(s, g, st, order_id, reject=False):
    order = s.get(CustomerOrder, order_id)
    if not order or order.store_id!=st.id or order.day!=g.day or order.status!='waiting':
        fail('Заказ не найден или уже обработан.')
    lines = lines_for(s, order)
    if reject:
        order.status='rejected'
        return
    # Prevalidate the entire basket before any stock or cash movement.
    for line in lines:
        stock, product = get_stock(s, st, line.product_id)
        if stock.quantity < line.quantity:
            fail(f'Не хватает товара: {product.name}. Пополните склад или откажите покупателю.')
    for line in lines:
        stock, _ = get_stock(s, st, line.product_id)
        line.unit_price=stock.price
        sale(s,g,st,stock,line.quantity,f'Заказ #{order.id} · {order.name}')
        line.sold=line.quantity
    order.status='served'


def settle_day(s, g, st, alpha):
    """Finish this day's queue instead of generating the same demand twice."""
    requested, sold = defaultdict(int), defaultdict(int)
    for stock in stock_rows(s, st):
        auto(s,g,st,stock,s.get(Product,stock.product_id))
    for order in orders_for(s, st.id, g.day):
        lines=lines_for(s,order)
        if order.status=='waiting':
            for line in lines:
                stock,_=get_stock(s,st,line.product_id)
                line.unit_price=stock.price
                qty=min(line.quantity,stock.quantity)
                if qty:
                    sale(s,g,st,stock,qty,f'Автокасса · заказ #{order.id} · {order.name}')
                    line.sold=qty
            order.status='served' if all(l.sold==l.quantity for l in lines) else ('partial' if any(l.sold for l in lines) else 'rejected')
        for line in lines:
            requested[line.product_id]+=line.quantity
            sold[line.product_id]+=line.sold
    for stock in stock_rows(s,st):
        old=stock.forecast
        demand=requested[stock.product_id]
        stock.forecast=round((1-alpha)*old+alpha*demand,4)
        s.add(Signal(day=g.day,store_id=st.id,product_id=stock.product_id,requested=demand,
                     sold=sold[stock.product_id],old=old,new=stock.forecast,alpha=alpha))
