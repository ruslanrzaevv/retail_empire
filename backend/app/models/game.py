from __future__ import annotations
from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

class Game(Base):
    __tablename__='game'
    id: Mapped[int] = mapped_column(primary_key=True)
    day: Mapped[int] = mapped_column(default=1)
    seed: Mapped[int] = mapped_column(default=42)
class Store(Base):
    __tablename__='stores'
    id: Mapped[int] = mapped_column(primary_key=True)
    game_id: Mapped[int] = mapped_column(ForeignKey('game.id'), index=True)
    name: Mapped[str]
    level: Mapped[int] = mapped_column(default=1)
    cash: Mapped[int] = mapped_column(default=0)
    __table_args__=(CheckConstraint('cash >= 0'),)
class Product(Base):
    __tablename__='products'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    category: Mapped[str]
    cost: Mapped[int]
    retail: Mapped[int]
    demand: Mapped[int]
    unlock: Mapped[int]
class Stock(Base):
    __tablename__='inventory'
    store_id: Mapped[int] = mapped_column(ForeignKey('stores.id'),primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'),primary_key=True)
    quantity: Mapped[int] = mapped_column(default=0)
    value: Mapped[int] = mapped_column(default=0)
    price: Mapped[int]
    forecast: Mapped[float]
    __table_args__=(CheckConstraint('quantity >= 0'),CheckConstraint('value >= 0'),CheckConstraint('price > 0'))
class Operation(Base):
    __tablename__='operations'
    id: Mapped[int] = mapped_column(primary_key=True)
    day: Mapped[int] = mapped_column(index=True)
    store_id: Mapped[int] = mapped_column(ForeignKey('stores.id'), index=True)
    product_id: Mapped[int|None] = mapped_column(ForeignKey('products.id'),nullable=True,index=True)
    kind: Mapped[str] = mapped_column(index=True)
    quantity: Mapped[int] = mapped_column(default=0)
    unit_price: Mapped[int] = mapped_column(default=0)
    cash_delta: Mapped[int] = mapped_column(default=0)
    stock_delta: Mapped[int] = mapped_column(default=0)
    inventory_delta: Mapped[int] = mapped_column(default=0)
    cogs: Mapped[int] = mapped_column(default=0)
    cash_after: Mapped[int]
    stock_after: Mapped[int|None] = mapped_column(nullable=True)
    note: Mapped[str] = mapped_column(default='')
class Rule(Base):
    __tablename__='automation_rules'
    store_id: Mapped[int] = mapped_column(ForeignKey('stores.id'),primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'),primary_key=True)
    enabled: Mapped[bool] = mapped_column(default=True)
    minimum: Mapped[int] = mapped_column(default=5)
    target: Mapped[int] = mapped_column(default=25)
    adaptive: Mapped[bool] = mapped_column(default=True)
class Adaptation(Base):
    __tablename__='adaptation_settings'
    id: Mapped[int] = mapped_column(primary_key=True)
    alpha: Mapped[float] = mapped_column(default=.3)
class Signal(Base):
    __tablename__='adaptation_logs'
    id: Mapped[int] = mapped_column(primary_key=True)
    day: Mapped[int]
    store_id: Mapped[int] = mapped_column(ForeignKey('stores.id'),index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'))
    requested: Mapped[int]
    sold: Mapped[int]
    old: Mapped[float]
    new: Mapped[float]
    alpha: Mapped[float]
    kind: Mapped[str] = mapped_column(default='update')
class AutoLog(Base):
    __tablename__='automation_logs'
    id: Mapped[int] = mapped_column(primary_key=True)
    day: Mapped[int]
    store_id: Mapped[int] = mapped_column(ForeignKey('stores.id'),index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'))
    status: Mapped[str]
    message: Mapped[str]
    operation_id: Mapped[int|None] = mapped_column(ForeignKey('operations.id'),nullable=True)

