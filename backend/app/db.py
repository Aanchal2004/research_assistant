from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DATABASE_URL


# Base for all ORM models. Alembic uses Base.metadata for migrations.
class Base(DeclarativeBase):
    pass


# Engine holds DB connection pool (SQLite for MVP).
engine = create_engine(DATABASE_URL, echo=False, future=True)
# SessionLocal creates scoped DB sessions for request handlers.
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)
