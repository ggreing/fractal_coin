from sqlalchemy import Column, String, Float, DateTime, MetaData
from sqlalchemy.orm import declarative_base

Base = declarative_base()
metadata = Base.metadata

class MarketData(Base):
    """
    OHLCV Market Data Model.
    Designed for TimescaleDB:
    - Partitioned by 'timestamp' (TimescaleDB default).
    - Composite Primary Key (symbol, timestamp).
    """
    __tablename__ = "market_data"

    symbol = Column(String(20), primary_key=True, index=True)
    interval = Column(String(5), primary_key=True) # e.g., "1h", "4h"
    timestamp = Column(DateTime(timezone=True), primary_key=True)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)

    def __repr__(self):
        return f"<MarketData(symbol={self.symbol}, time={self.timestamp}, close={self.close})>"

# DDL and TimescaleDB Hypertable instruction:
# After creating the table, execute:
# SELECT create_hypertable('market_data', 'timestamp');
