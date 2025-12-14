"use client";

import { useState, useEffect } from "react";
import { ChartComponent } from "@/components/ChartComponent";
import { ResultPanel } from "@/components/ResultPanel";
import { analyzePattern, AnalysisResponse, fetchHistory } from "@/lib/api";

export default function Home() {
  const [data, setData] = useState<{ time: string | number; value: number }[]>([]);
  const [loading, setLoading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<AnalysisResponse | null>(null);

  useEffect(() => {
    // Fetch initial data
    const initData = async () => {
        const history = await fetchHistory("BTCUSDT", "1h");
        if (history.length > 0) {
            setData(history);
        } else {
             // If fetch fails (backend empty), maybe fallback or show empty?
             // We can keep empty array, chart handles it.
             console.log("No history data found or backend not reachable.");
        }
    };
    initData();
  }, []);

  const handleAnalysis = async (segment: number[]) => {
    setLoading(true);
    try {
        const result = await analyzePattern(segment);
        setAnalysisResult(result);
    } catch (error) {
        console.error("Analysis failed", error);
        alert("분석에 실패했습니다. 백엔드가 실행 중인지 확인해주세요.");
    } finally {
        setLoading(false);
    }
  };

  return (
    <main className="min-h-screen p-8 bg-gray-950 text-white">
      <header className="mb-8">
        <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 text-transparent bg-clip-text">
          Crypto Fractal & AI Prediction Service
        </h1>
        <p className="text-gray-400 mt-2">
          현재 차트 패턴과 유사한 과거 프랙탈을 찾고, AI가 시장의 방향성을 예측합니다.
        </p>
      </header>

      <section className="mb-8 border border-gray-800 rounded-xl overflow-hidden shadow-2xl bg-black">
        <div className="p-4 bg-gray-900 border-b border-gray-800 flex justify-between items-center">
          <h2 className="font-semibold text-lg">📈 BTCUSDT Analysis Target</h2>
          <span className="text-xs text-gray-500 bg-gray-800 px-2 py-1 rounded">1 Hour Timeframe</span>
        </div>
        <div className="p-4">
            <ChartComponent
                data={data}
                candidates={analysisResult?.candidates}
                onSelectionComplete={handleAnalysis}
            />
        </div>
      </section>

      <section>
        <ResultPanel
            candidates={analysisResult?.candidates || []}
            aiAnalysis={analysisResult?.ai_analysis || null}
            loading={loading}
        />
      </section>
    </main>
  );
}
