"""persist customer queue

Revision ID: b61f24a7ce01
Revises: ca40247f1cf3
"""
from alembic import op
import sqlalchemy as sa

revision = 'b61f24a7ce01'
down_revision = 'ca40247f1cf3'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('customer_orders',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('store_id', sa.Integer(), sa.ForeignKey('stores.id'), nullable=False),
        sa.Column('day', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('personality', sa.String(), nullable=False),
        sa.Column('status', sa.String(), nullable=False),
        sa.CheckConstraint("status IN ('waiting','served','rejected','partial')"))
    op.create_index('ix_customer_orders_store_id','customer_orders',['store_id'])
    op.create_index('ix_customer_orders_day','customer_orders',['day'])
    op.create_table('customer_order_items',
        sa.Column('order_id',sa.Integer(),sa.ForeignKey('customer_orders.id'),primary_key=True),
        sa.Column('product_id',sa.Integer(),sa.ForeignKey('products.id'),primary_key=True),
        sa.Column('quantity',sa.Integer(),nullable=False),
        sa.Column('sold',sa.Integer(),nullable=False),
        sa.Column('unit_price',sa.Integer(),nullable=False),
        sa.CheckConstraint('quantity > 0'),
        sa.CheckConstraint('sold >= 0 AND sold <= quantity'),
        sa.CheckConstraint('unit_price >= 0'))


def downgrade():
    op.drop_table('customer_order_items')
    op.drop_index('ix_customer_orders_day',table_name='customer_orders')
    op.drop_index('ix_customer_orders_store_id',table_name='customer_orders')
    op.drop_table('customer_orders')
