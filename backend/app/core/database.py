from __future__ import annotations

from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from backend.app.core.config import get_settings


@lru_cache(maxsize=4)
def get_engine(url: str | None = None):
    database_url = url or get_settings().database_url
    options = {"pool_pre_ping": True}
    if database_url.startswith("sqlite"):
        options["connect_args"] = {"check_same_thread": False}
        if database_url in {"sqlite://", "sqlite:///:memory:"}:
            from sqlalchemy.pool import StaticPool
            options["poolclass"] = StaticPool
    return create_engine(database_url, **options)


def get_session_factory(url: str | None = None):
    return sessionmaker(bind=get_engine(url), class_=Session, expire_on_commit=False)


def get_db():
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


def database_probe() -> bool:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
