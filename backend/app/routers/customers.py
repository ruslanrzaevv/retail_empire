from fastapi import APIRouter, Depends
from app.dependencies import current_user
from app.models.users import User
from sqlalchemy.orm import Session
from app.db import engine
from app.models.game import Game
from app.schemas.customers import OpenQueue, CustomerAction
from app.services.economy import transaction, get_store
from app.services.customers import open_queue, queue_json, checkout

router = APIRouter(prefix='/api/customers', tags=['Customers'])


@router.get('')
def get_queue(store_id: int=1, user: User=Depends(current_user)):
    with Session(engine) as s:
        return queue_json(s,s.get(Game,user.game_id),get_store(s,store_id,user.game_id))


@router.post('/open')
def open_customers(body: OpenQueue, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        store=get_store(s,body.store_id,user.game_id)
        open_queue(s,g,store)
        return queue_json(s,g,store)


@router.post('/checkout')
def serve_customer(body: CustomerAction, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        store=get_store(s,body.store_id,user.game_id)
        checkout(s,g,store,body.order_id)
        open_queue(s,g,store)
        return queue_json(s,g,store)


@router.post('/reject')
def reject_customer(body: CustomerAction, user: User=Depends(current_user)):
    with transaction(user.game_id) as (s,g):
        store=get_store(s,body.store_id,user.game_id)
        checkout(s,g,store,body.order_id,reject=True)
        open_queue(s,g,store)
        return queue_json(s,g,store)
