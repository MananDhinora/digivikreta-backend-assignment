import os

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import create_engine as create_sync_engine

load_dotenv()

ASYNC_DB_URL = os.getenv("DATABASE_URL")
SYNC_DB_URL = ASYNC_DB_URL.replace("postgresql+asyncpg", "postgresql+psycopg2")


# ---------- ASYNC ENGINE ----------(for apis)
async_engine = create_async_engine(
    ASYNC_DB_URL,
    echo=True,
    future=True,
)


AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_async_session():
    async with AsyncSessionLocal() as session:
        yield session


# ---------- SYNC ENGINE ----------(for migrations)
def get_sync_engine():
    return create_sync_engine(SYNC_DB_URL, echo=False, future=True)
