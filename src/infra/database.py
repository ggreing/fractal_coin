import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from src.domain.models import Base

# Database URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:password@localhost:5432/crypto_db")

engine = create_async_engine(DATABASE_URL, echo=False)

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def init_db():
    async with engine.begin() as conn:
        # In a real migration scenario, use Alembic.
        # Here we create tables for dev/test purposes.
        await conn.run_sync(Base.metadata.create_all)

        # Enable TimescaleDB Hypertable
        try:
             # Using execute directly might require a raw connection in some drivers, but sqlalchemy execute usually works
             # We catch error in case TimescaleDB extension is not installed/enabled in standard Postgres container
             from sqlalchemy import text
             await conn.execute(text("SELECT create_hypertable('market_data', 'timestamp', if_not_exists => TRUE);"))
        except Exception:
             # Suppress if extension missing (e.g. standard postgres image in dev)
             pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
