import secrets
from sqlalchemy.orm import Session
from app.db import engine
from app.models.game import Game, Product, Store, Adaptation
from app.services.economy import CATALOG, add_catalog, record

def initialize():
    # Tables must be created by Alembic before startup (tests create explicitly).
    with Session(engine) as s, s.begin():
        for i,p in enumerate(CATALOG,1):
            if not s.get(Product,i):
                s.add(Product(id=i,name=p[0],category=p[1],cost=p[2],retail=p[3],demand=p[4],unlock=p[5]))

def create_game(s):
    g=Game(day=1,seed=secrets.randbelow(2**31-1));s.add(g);s.flush()
    s.add(Adaptation(id=g.id,alpha=.3))
    st=Store(game_id=g.id,name='Мой ларёк',level=1,cash=0);s.add(st);s.flush()
    add_catalog(s,st);record(s,g,st,'capital',cash=100000,note='Стартовый капитал')
    return g
