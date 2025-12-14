"use client";

import React from 'react';

interface Candidate {
  index: number;
  score: number;
  start_time: string | number;
  values: number[];
}

interface AIAnalysis {
  top_3_indices: number[];
  reasoning: string;
  prediction: string;
}

interface ResultPanelProps {
  candidates: Candidate[];
  aiAnalysis: AIAnalysis | null;
  loading: boolean;
}

export const ResultPanel: React.FC<ResultPanelProps> = ({ candidates, aiAnalysis, loading }) => {
  if (loading) {
    return <div className="p-4 text-center text-white">AI 분석 중입니다... (Gemini)</div>;
  }

  if (!candidates.length && !aiAnalysis) {
    return <div className="p-4 text-gray-500">차트에서 분석할 구간을 선택해주세요.</div>;
  }

  return (
    <div className="bg-gray-800 p-4 rounded-lg text-white mt-4">
      <h2 className="text-xl font-bold mb-4">🔮 AI 프랙탈 분석 결과</h2>

      {aiAnalysis && (
        <div className="mb-6 border-b border-gray-700 pb-4">
          <h3 className="text-lg font-semibold text-purple-400 mb-2">Gemini Insight</h3>
          <div className="bg-gray-700 p-3 rounded">
            <p className="mb-2"><strong>예측:</strong> <span className={aiAnalysis.prediction === 'Bullish' ? 'text-green-400' : 'text-red-400'}>{aiAnalysis.prediction}</span></p>
            <p className="text-sm text-gray-300 whitespace-pre-wrap">{aiAnalysis.reasoning}</p>
          </div>
        </div>
      )}

      <div>
        <h3 className="text-lg font-semibold mb-2">유사 패턴 Top Candidates</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {candidates.slice(0, 6).map((cand, idx) => (
            <div key={idx} className={`p-3 rounded border ${aiAnalysis?.top_3_indices.includes(idx) ? 'border-purple-500 bg-gray-750' : 'border-gray-700 bg-gray-900'}`}>
              <div className="flex justify-between items-center mb-2">
                <span className="text-sm font-mono text-gray-400">Idx: {cand.index}</span>
                <span className="text-xs bg-blue-900 text-blue-200 px-2 py-1 rounded">{(cand.score * 100).toFixed(1)}% 일치</span>
              </div>
              {/* Mini chart placeholder - visualizing array of numbers using SVG/Canvas is complex for this snippet, so we show stats */}
              <div className="h-16 flex items-end gap-0.5 opacity-70">
                 {/* Simple sparkline */}
                 {cand.values.map((v, i) => {
                    const min = Math.min(...cand.values);
                    const max = Math.max(...cand.values);
                    const h = ((v - min) / (max - min)) * 100;
                    return (
                        <div key={i} style={{ height: `${h}%` }} className="w-1 bg-gray-400"></div>
                    )
                 })}
              </div>
              <div className="text-xs text-gray-500 mt-2">Start: {String(cand.start_time)}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
