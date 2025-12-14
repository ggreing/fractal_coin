import asyncio
import aiohttp
import pandas as pd
from datetime import datetime, timezone
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from src.domain.models import MarketData
from sqlalchemy.dialects.postgresql import insert

logger = logging.getLogger(__name__)

class BinanceFetcher:
    BASE_URL = "https://api.binance.com/api/v3/klines"

    def __init__(self, session: AsyncSession = None, symbol: str = "BTCUSDT", interval: str = "1h"):
        self.symbol = symbol
        self.interval = interval
        self.session = session

    async def fetch_data(self, session: aiohttp.ClientSession, start_time: int = None, end_time: int = None, limit: int = 1000):
        """
        Fetch OHLCV data from Binance.
        start_time, end_time: milliseconds timestamp
        """
        params = {
            "symbol": self.symbol,
            "interval": self.interval,
            "limit": limit
        }
        if start_time:
            params["startTime"] = start_time
        if end_time:
            params["endTime"] = end_time

        async with session.get(self.BASE_URL, params=params) as response:
            if response.status != 200:
                logger.error(f"Failed to fetch data: {response.status} {await response.text()}")
                return []

            data = await response.json()
            return self._parse_data(data)

    def _parse_data(self, raw_data: list):
        parsed = []
        for row in raw_data:
            parsed.append({
                "timestamp": datetime.fromtimestamp(row[0] / 1000, tz=timezone.utc),
                "open": float(row[1]),
                "high": float(row[2]),
                "low": float(row[3]),
                "close": float(row[4]),
                "volume": float(row[5])
            })
        return parsed

    async def fetch_historical_data(self, start_str: str = "2018-01-01"):
        """
        Fetch all historical data from start_str to now.
        This handles pagination as Binance has a limit of 1000 per request.
        """
        start_ts = int(datetime.strptime(start_str, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
        end_ts = int(datetime.now(timezone.utc).timestamp() * 1000)

        all_data = []
        current_start = start_ts

        # Increased safety limit for production-like behavior
        max_requests = 10000

        async with aiohttp.ClientSession() as session:
            for _ in range(max_requests):
                data = await self.fetch_data(session, start_time=current_start, limit=1000)
                if not data:
                    break

                # Save to DB if session is available
                if self.session:
                    await self._save_to_db(data)

                all_data.extend(data)
                last_time = data[-1]["timestamp"]
                current_start = int(last_time.timestamp() * 1000) + 1 # Next ms

                if current_start >= end_ts:
                    break

                # If we got less than 1000, we probably reached the end
                if len(data) < 1000:
                    break

        return all_data

    async def _save_to_db(self, data: list):
        if not data:
            return

        # Prepare values
        values = []
        for d in data:
            values.append({
                "symbol": self.symbol,
                "interval": self.interval,
                "timestamp": d["timestamp"],
                "open": d["open"],
                "high": d["high"],
                "low": d["low"],
                "close": d["close"],
                "volume": d["volume"]
            })

        # Upsert (ON CONFLICT DO UPDATE)
        stmt = insert(MarketData).values(values)
        stmt = stmt.on_conflict_do_update(
            index_elements=['symbol', 'interval', 'timestamp'],
            set_={
                'open': stmt.excluded.open,
                'high': stmt.excluded.high,
                'low': stmt.excluded.low,
                'close': stmt.excluded.close,
                'volume': stmt.excluded.volume
            }
        )

        try:
            await self.session.execute(stmt)
            await self.session.commit()
        except Exception as e:
            logger.error(f"DB Error: {e}")
            await self.session.rollback()

# Example usage (for testing)
if __name__ == "__main__":
    async def main():
        fetcher = BinanceFetcher()
        data = await fetcher.fetch_data(limit=5)
        print(data)

    asyncio.run(main())
