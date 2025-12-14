import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export interface AnalysisResponse {
  candidates: {
    index: number;
    score: number;
    start_time: string | number;
    values: number[];
  }[];
  ai_analysis: {
    top_3_indices: number[];
    reasoning: string;
    prediction: string;
  } | null;
}

export const analyzePattern = async (segment: number[]): Promise<AnalysisResponse> => {
  const response = await axios.post(`${API_URL}/analyze`, {
    segment,
    symbol: "BTCUSDT", // Fixed for now
    timeframe: "1h",
    metric: "pearson",
    top_k: 20
  });
  return response.data;
};

export const fetchHistory = async (symbol: string = "BTCUSDT", timeframe: string = "1h"): Promise<{ time: string; value: number }[]> => {
    try {
        const response = await axios.get(`${API_URL}/history`, {
            params: { symbol, timeframe }
        });
        return response.data;
    } catch (error) {
        console.error("Failed to fetch history", error);
        return [];
    }
};
