import random
from sqlalchemy import select
from app.models.game import Store, Product, Adaptation, Signal
from app.services.economy import stock_rows, auto, sale, record, RENT
from app.services.customers import orders_for, settle_day

def simulate_day(s,g):
    alpha=s.get(Adaptation,g.id).alpha
    for st in s.scalars(select(Store).where(Store.game_id==g.id).order_by(Store.id)).all():
        if orders_for(s,st.id,g.day):
            settle_day(s,g,st,alpha)
        else:
            for x in stock_rows(s,st):
                p=s.get(Product,x.product_id)
                auto(s,g,st,x,p)
                rng=random.Random(f'{g.seed}:{g.day}:{st.id}:{p.id}')
                # Demand is independent from forecast; forecast changes future ordering, not past sales.
                ratio=max(.25,min(2.0,p.retail/x.price))
                demand=max(0,round(p.demand*(2 if st.level==2 else 1)*ratio*rng.uniform(.5,1.5)))
                sold=min(demand,x.quantity)
                # Individual customer receipts (one product per receipt in MVP).
                left=sold
                while left:
                    q=min(left,rng.randint(1,3)); sale(s,g,st,x,q,'Покупатель'); left-=q
                old=x.forecast; x.forecast=round((1-alpha)*old+alpha*demand,4)
                s.add(Signal(day=g.day,store_id=st.id,product_id=p.id,requested=demand,sold=sold,old=old,new=x.forecast,alpha=alpha))
        # No credit: unpaid remainder is logged as missed rent (not a fabricated cash debit).
        rent=RENT[st.level]; paid=min(rent,st.cash)
        record(s,g,st,'rent',cash=-paid,note=f'Аренда {rent}; не оплачено {rent-paid} центов' if paid<rent else 'Аренда за день')
    g.day+=1; s.flush()

