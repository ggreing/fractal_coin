"use client";

import React, { useEffect, useRef, useState } from 'react';
import { createChart, ColorType, IChartApi, ISeriesApi } from 'lightweight-charts';

interface ChartProps {
  data: { time: string | number; value: number }[];
  candidates?: { values: number[]; score: number; index: number }[];
  onSelectionComplete?: (segment: number[]) => void;
}

export const ChartComponent: React.FC<ChartProps> = ({ data, candidates, onSelectionComplete }) => {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<"Line"> | null>(null);

  useEffect(() => {
    if (!chartContainerRef.current) return;

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: '#1E1E1E' },
        textColor: '#DDD',
      },
      grid: {
        vertLines: { color: '#333' },
        horzLines: { color: '#333' },
      },
      width: chartContainerRef.current.clientWidth,
      height: 400,
      timeScale: {
        timeVisible: true,
        secondsVisible: false,
      },
    });

    const lineSeries = chart.addLineSeries({
      color: '#2962FF',
      lineWidth: 2,
    });

    // Formatting data for Line Series (we rely on 'close' usually)
    // Assuming data is passed as simple {time, value} objects
    lineSeries.setData(data);
    seriesRef.current = lineSeries;
    chartRef.current = chart;

    // Fit content
    chart.timeScale().fitContent();

    const handleResize = () => {
        if (chartContainerRef.current) {
            chart.applyOptions({ width: chartContainerRef.current.clientWidth });
        }
    };

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, [data]);

  // Visualize candidates if present
  useEffect(() => {
    if (!chartRef.current || !candidates || candidates.length === 0) return;

    // In a real app, we might want to overlay candidates.
    // However, candidates are from the PAST. So we might need to jump to them or show them in separate charts.
    // For this simple visualization, we will just keep the main chart.
    // Overlaying them on top of current price is tricky due to price level differences.
    // Normalization handles matching, but visualization needs re-scaling.

  }, [candidates]);

  const handleSelectRecent = () => {
    // Simple logic to select last 50 points as "Target Series"
    const recent = data.slice(-50).map(d => d.value);
    if (onSelectionComplete) {
      onSelectionComplete(recent);
    }
  };

  return (
    <div className="flex flex-col gap-2">
        <div ref={chartContainerRef} className="w-full h-[400px]" />
        <button
            onClick={handleSelectRecent}
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded self-end"
        >
            현재 구간 분석하기 (최근 50봉)
        </button>
    </div>
  );
};
