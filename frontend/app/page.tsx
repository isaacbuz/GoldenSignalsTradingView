"use client";

import { useEffect, useState, useRef } from "react";
import { ChartGrid } from "../components/ChartGrid";
import { LoadingSpinner } from "../components/LoadingSpinner";
import { fetchChartData, fetchSignals, fetchExplanation } from "../lib/api";
import { WSClient, PollingClient } from "../lib/websocket";
import type { ChartData, Signal, Explanation } from "../lib/types";

export default function HomePage() {
  const [chartData, setChartData] = useState<ChartData | null>(null);
  const [signals, setSignals] = useState<Signal[]>([]);
  const [activeSignalId, setActiveSignalId] = useState<string | null>(null);
  const [explanation, setExplanation] = useState<Explanation | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const wsClientRef = useRef<WSClient | null>(null);
  const pollingClientRef = useRef<PollingClient | null>(null);
  const symbol = "DEMO";
  const timeframe = "1D";

  // Initial load
  useEffect(() => {
    async function load() {
      setIsLoading(true);
      setError(null);
      try {
        const [chart, sigs] = await Promise.all([
          fetchChartData(symbol, timeframe),
          fetchSignals(symbol, timeframe),
        ]);
        setChartData(chart);
        setSignals(sigs);
        if (sigs.length > 0) {
          setActiveSignalId(sigs[0].id);
        }
      } catch (error) {
        console.error("Failed to load initial data:", error);
        setError(error instanceof Error ? error.message : "Failed to load data");
      } finally {
        setIsLoading(false);
      }
    }
    load();
  }, [symbol, timeframe]);

  // WebSocket connection with fallback to polling
  useEffect(() => {
    // Try WebSocket first
    const wsClient = new WSClient(symbol, timeframe, (msg) => {
      try {
        if (msg.type === "initial") {
          if (msg.chart) setChartData(msg.chart);
          if (msg.signals) {
            setSignals(msg.signals);
            setActiveSignalId((prev) => prev || (msg.signals && msg.signals.length > 0 ? msg.signals[0].id : null));
          }
        } else if (msg.type === "update") {
          // Handle incremental updates
          if (msg.candle) {
            setChartData((prev) => {
              if (!prev) return prev;
              // Append new candle (simplified - in production would merge properly)
              const updatedCandles = [...prev.candles, msg.candle];
              return { ...prev, candles: updatedCandles };
            });
          }
          if (msg.new_signals && msg.new_signals.length > 0) {
            setSignals((prev) => [...prev, ...msg.new_signals!]);
          }
        }
      } catch (error) {
        console.error("Error processing WebSocket message:", error);
      }
    });

    wsClientRef.current = wsClient;
    wsClient.connect();

    // Fallback to polling if WebSocket fails after a delay
    const fallbackTimeout = setTimeout(() => {
      if (!wsClient.isConnected()) {
        console.log("WebSocket not connected, falling back to polling");
        const pollingClient = new PollingClient(
          symbol,
          timeframe,
          (chart, sigs) => {
            setChartData(chart);
            setSignals(sigs);
          },
          5000
        );
        pollingClientRef.current = pollingClient;
        pollingClient.start();
      }
    }, 3000);

    return () => {
      clearTimeout(fallbackTimeout);
      wsClient.disconnect();
      pollingClientRef.current?.stop();
    };
  }, [symbol, timeframe]);

  // Load explanation when active signal changes
  useEffect(() => {
    if (!activeSignalId) {
      setExplanation(null);
      return;
    }
    async function loadExplanation() {
      try {
        const expl = await fetchExplanation(activeSignalId, symbol, timeframe);
        setExplanation(expl);
      } catch (error) {
        console.error("Failed to load explanation:", error);
        setExplanation(null);
      }
    }
    loadExplanation();
  }, [activeSignalId, symbol, timeframe]);

  return (
    <div className="min-h-screen flex flex-col">
      <header className="px-6 py-4 border-b border-slate-800 flex items-center justify-between bg-slate-950/80 backdrop-blur">
        <div className="flex items-center gap-3">
          <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <h1 className="text-lg font-semibold tracking-tight">
            GoldenSignals TradingView UI Demo
          </h1>
        </div>
        <div className="text-xs text-slate-400">
          Symbol: <span className="font-semibold text-slate-200">DEMO</span> • Timeframe:{" "}
          <span className="font-semibold text-slate-200">1D</span>
        </div>
      </header>
      <main className="flex-1 flex flex-col">
        {isLoading ? (
          <LoadingSpinner message="Loading chart data..." />
        ) : error ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <p className="text-red-400 mb-2">Error loading data</p>
              <p className="text-sm text-slate-400">{error}</p>
            </div>
          </div>
        ) : (
          <ChartGrid
            chartData={chartData}
            signals={signals}
            activeSignalId={activeSignalId}
            onActiveSignalChange={setActiveSignalId}
            explanation={explanation}
          />
        )}
      </main>
    </div>
  );
}
