"""Account isolation, sessions and customer waves."""
from alembic import op
import sqlalchemy as sa
revision='c39e42f0a317'
down_revision='b61f24a7ce01'
branch_labels=None
depends_on=None

def upgrade():
    # Preserve existing unauthenticated game, but do not expose it to new accounts.
    with op.batch_alter_table('stores') as batch:
        batch.add_column(sa.Column('game_id',sa.Integer(),nullable=False,server_default='1'))
        batch.create_foreign_key('fk_stores_game','game',['game_id'],['id'])
        batch.create_index('ix_stores_game_id',['game_id'])
    with op.batch_alter_table('stores') as batch:
        batch.alter_column('game_id',server_default=None)
    op.create_table('users',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('username',sa.String(32),nullable=False,unique=True),sa.Column('display_name',sa.String(80),nullable=False),sa.Column('password_hash',sa.String(256),nullable=False),sa.Column('game_id',sa.Integer(),sa.ForeignKey('game.id'),nullable=False,unique=True))
    op.create_table('auth_sessions',sa.Column('token_hash',sa.String(64),primary_key=True),sa.Column('user_id',sa.Integer(),sa.ForeignKey('users.id',ondelete='CASCADE'),nullable=False),sa.Column('expires_at',sa.Integer(),nullable=False))
    op.create_index('ix_auth_sessions_user_id','auth_sessions',['user_id'])
    op.add_column('customer_orders',sa.Column('wave',sa.Integer(),nullable=False,server_default='1'))
    op.add_column('customer_orders',sa.Column('greeting',sa.String(),nullable=False,server_default=''))
    op.add_column('customer_orders',sa.Column('ai_generated',sa.Boolean(),nullable=False,server_default=sa.false()))
    if op.get_bind().dialect.name=='postgresql':
        op.execute("SELECT setval(pg_get_serial_sequence('game','id'), COALESCE((SELECT MAX(id) FROM game),1), EXISTS(SELECT 1 FROM game))")

def downgrade():
    # Removing accounts would merge otherwise independent games: forbid destructive downgrade.
    raise RuntimeError('Account migration cannot be safely downgraded; restore a backup.')
