"""Persisted NPC orders; each line has its requested and actually sold quantity."""
from sqlalchemy import ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base


class CustomerOrder(Base):
    __tablename__ = 'customer_orders'
    id: Mapped[int] = mapped_column(primary_key=True)
    store_id: Mapped[int] = mapped_column(ForeignKey('stores.id'), index=True)
    day: Mapped[int] = mapped_column(index=True)
    name: Mapped[str]
    personality: Mapped[str]
    wave: Mapped[int] = mapped_column(default=1)
    greeting: Mapped[str] = mapped_column(default='')
    ai_generated: Mapped[bool] = mapped_column(default=False)
    status: Mapped[str] = mapped_column(default='waiting')
    __table_args__ = (CheckConstraint("status IN ('waiting','served','rejected','partial')"),)


class CustomerOrderItem(Base):
    __tablename__ = 'customer_order_items'
    order_id: Mapped[int] = mapped_column(ForeignKey('customer_orders.id'), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'), primary_key=True)
    quantity: Mapped[int]
    sold: Mapped[int] = mapped_column(default=0)
    unit_price: Mapped[int] = mapped_column(default=0)
    __table_args__ = (CheckConstraint('quantity > 0'), CheckConstraint('sold >= 0 AND sold <= quantity'), CheckConstraint('unit_price >= 0'))
