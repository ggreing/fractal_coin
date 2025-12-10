from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from src.ingestion.binance_fetcher import BinanceFetcher
from src.infra.database import AsyncSessionLocal
import logging

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

async def run_ingestion_job():
    logger.info("Starting scheduled ingestion job...")
    async with AsyncSessionLocal() as session:
        fetcher = BinanceFetcher(session=session)
        # Fetch data for today (or catch up since last fetch)
        # For simplicity, we just trigger historical fetch which handles latest data
        # Ideally, we track last ingestion time
        await fetcher.fetch_historical_data()
    logger.info("Ingestion job completed.")

def start_scheduler():
    # Run at 00:00 daily
    trigger = CronTrigger(hour=0, minute=0)
    scheduler.add_job(run_ingestion_job, trigger=trigger)
    scheduler.start()
    logger.info("Scheduler started.")
