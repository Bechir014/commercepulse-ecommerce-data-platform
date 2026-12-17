"""Database engine lifecycle and health helpers."""

from functools import lru_cache

from sqlalchemy import Engine, create_engine, text

from commercepulse.common.config import get_settings


@lru_cache
def get_engine() -> Engine:
    """Create a pooled SQLAlchemy engine without exposing credentials."""
    return create_engine(get_settings().sqlalchemy_url, pool_pre_ping=True, future=True)


def database_is_healthy(engine: Engine | None = None) -> bool:
    """Return whether PostgreSQL accepts a trivial query."""
    try:
        with (engine or get_engine()).connect() as connection:
            return connection.execute(text("SELECT 1")).scalar_one() == 1
    except Exception:
        return False

