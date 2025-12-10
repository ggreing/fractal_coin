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

        # Note: 'create_hypertable' would need to be run here if using TimescaleDB
        # usually via a raw SQL execution if the table was just created.
        # await conn.execute(text("SELECT create_hypertable('market_data', 'timestamp', if_not_exists => TRUE);"))

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
