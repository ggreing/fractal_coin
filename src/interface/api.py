from fastapi import APIRouter, HTTPException, Depends
from src.interface.schemas import PatternRequest, AnalysisResponse, Candidate
from src.analysis.fractal_engine import FractalEngine
from src.ai.gemini_service import GeminiService
from src.ingestion.binance_fetcher import BinanceFetcher
from src.infra.database import AsyncSessionLocal
from src.domain.models import MarketData
from sqlalchemy import select
import pandas as pd
import asyncio

router = APIRouter()

async def get_market_data(symbol: str = "BTCUSDT", timeframe: str = "1h"):
    """
    Fetch data from DB for a specific symbol and timeframe.
    In production, this should be cached (Redis) or use a more efficient query.
    """
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(MarketData)
            .where(MarketData.symbol == symbol)
            .where(MarketData.interval == timeframe)
            .order_by(MarketData.timestamp)
        )
        data = result.scalars().all()

        if not data:
            # Fallback for demo: Try fetch from Binance if DB is empty
            fetcher = BinanceFetcher(session=session, symbol=symbol, interval=timeframe)
            # Use limited fetch for quick startup in demo/sandbox
            raw_data = await fetcher.fetch_historical_data(start_str="2023-01-01")
            df = pd.DataFrame(raw_data)
        else:
            # Convert ORM objects to Dict/DataFrame
            # Ideally use pandas.read_sql but asyncpg needs tweaking
            df_data = [{
                "timestamp": d.timestamp,
                "close": d.close,
                "open": d.open,
                "high": d.high,
                "low": d.low,
                "volume": d.volume
            } for d in data]
            df = pd.DataFrame(df_data)

        if not df.empty:
            df.set_index('timestamp', inplace=True)
            return df
    return None

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_pattern(request: PatternRequest):
    symbol = request.symbol
    timeframe = request.timeframe

    data = await get_market_data(symbol=symbol, timeframe=timeframe)
    if data is None or data.empty:
        # Final attempt to just return error if totally failed
        raise HTTPException(status_code=503, detail=f"Market data for {symbol} ({timeframe}) not available. Please ensure ingestion has run.")

    engine = FractalEngine(data)

    # 1. Search for fractals
    candidates_raw = engine.search(
        target_series=request.segment,
        metric=request.metric,
        top_k=request.top_k
    )

    # Convert to schema
    candidates = []
    for c in candidates_raw:
        candidates.append(Candidate(
            index=int(c['index']),  # Convert numpy.int64 to int
            score=float(c['score']), # Ensure float
            start_time=c['start_time'].item() if hasattr(c['start_time'], 'item') else c['start_time'],
            values=[float(v) for v in c['values']] # Ensure list of floats
        ))

    # 2. AI Analysis
    ai_service = GeminiService()
    ai_result = await ai_service.analyze_patterns(request.segment, candidates_raw)

    return AnalysisResponse(
        candidates=candidates,
        ai_analysis=ai_result
    )

@router.get("/history")
async def get_history(symbol: str = "BTCUSDT", timeframe: str = "1h", limit: int = 500):
    """
    Get recent historical data for chart visualization.
    """
    data = await get_market_data(symbol, timeframe)
    if data is None or data.empty:
         raise HTTPException(status_code=404, detail="No data found")

    # Return last N points
    # Lightweight charts expects {time, value} usually
    recent = data.iloc[-limit:]

    # Format for frontend
    result = []
    for index, row in recent.iterrows():
        result.append({
            "time": str(index) if isinstance(index, pd.Timestamp) else index, # ISO string usually works
            "value": row['close']
        })
    return result

@router.get("/health")
def health_check():
    return {"status": "ok"}
