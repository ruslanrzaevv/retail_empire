from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db import Base, URL, engine
from app.services.bootstrap import initialize
from app.routers.game import router as game_router
from app.routers.customers import router as customer_router
from app.routers.auth import router as auth_router
from app.routers.users import router as user_router

@asynccontextmanager
async def lifespan(app):
    initialize()
    yield

app = FastAPI(title='Retail Empire API', version='0.3.0', lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173','http://127.0.0.1:5173','http://localhost:8080'], allow_methods=['*'], allow_headers=['*'])
for router in (auth_router, user_router, game_router, customer_router):
    app.include_router(router)
