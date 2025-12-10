from pydantic import BaseModel
from typing import List, Optional, Any

class PatternRequest(BaseModel):
    segment: List[float]
    symbol: str = "BTCUSDT"
    timeframe: str = "1h"
    metric: str = "pearson" # pearson, cosine, dtw
    top_k: int = 20

class Candidate(BaseModel):
    index: int
    score: float
    start_time: Any
    values: List[float]

class AIAnalysisResult(BaseModel):
    top_3_indices: List[int]
    reasoning: str
    prediction: str

class AnalysisResponse(BaseModel):
    candidates: List[Candidate]
    ai_analysis: Optional[AIAnalysisResult]
