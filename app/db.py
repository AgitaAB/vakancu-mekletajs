"""Datubāzes savienojums. DATABASE_URL nāk no vides mainīgā (nekad no koda)."""
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()

url = os.getenv("DATABASE_URL", "sqlite:///vakances.sqlite3")
# Neon/Render dod postgresql://, SQLAlchemy ar psycopg3 vajag postgresql+psycopg://
if url.startswith("postgres://"):
    url = url.replace("postgres://", "postgresql+psycopg://", 1)
elif url.startswith("postgresql://"):
    url = url.replace("postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(url, pool_pre_ping=True)
if engine.dialect.name == "sqlite":
    # SQLite lower() saprot tikai ASCII; latviešu burtiem (Ā, Ē ...) vajag Unicode versiju
    @event.listens_for(engine, "connect")
    def _unicode_lower(conn, _):
        conn.create_function("lower", 1, lambda s: s.lower() if isinstance(s, str) else s, deterministic=True)

SessionLocal = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def init_db():
    from . import models  # noqa: F401

    Base.metadata.create_all(engine)
