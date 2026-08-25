import ssl
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


class Base(DeclarativeBase):
    pass


def _ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    if not settings.database_ssl_verify:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    return ctx


def _engine_kwargs() -> dict:
    kwargs: dict = {
        "echo": False,
        "pool_pre_ping": True,
    }
    if settings.is_supabase:
        kwargs["connect_args"] = {
            "ssl": _ssl_context(),
            "statement_cache_size": 0,
        }
        kwargs["pool_size"] = 5
        kwargs["max_overflow"] = 10
    return kwargs


engine = create_async_engine(settings.async_database_url, **_engine_kwargs())

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session
