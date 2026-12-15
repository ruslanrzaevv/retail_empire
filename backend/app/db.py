import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase

URL = os.getenv('DATABASE_URL', 'postgresql+psycopg://rzaevvr:heckfykisrab@localhost:5434/jobs')
engine = create_engine(URL, connect_args={'check_same_thread': False} if URL.startswith('sqlite') else {}, pool_pre_ping=True)
if URL.startswith('sqlite'):
    @event.listens_for(engine, 'connect')
    def sqlite_fk(conn, _):
        conn.execute('PRAGMA foreign_keys=ON')
class Base(DeclarativeBase): pass
