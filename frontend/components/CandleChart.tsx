"use client";

import { useEffect, useRef } from "react";
import { createChart, IChartApi, ISeriesApi, LineStyle } from "lightweight-charts";
import type { ChartData, Signal, Explanation, VisualInstruction } from "../lib/types";

interface Props {
  chartData: ChartData;
  signals: Signal[];
  activeSignal: Signal | null;
  explanation: Explanation | null;
}

export function CandleChart({ chartData, signals, activeSignal, explanation }: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const candleSeriesRef = useRef<ISeriesApi<"Candlestick"> | null>(null);
  const ema20SeriesRef = useRef<ISeriesApi<"Line"> | null>(null);
  const ema50SeriesRef = useRef<ISeriesApi<"Line"> | null>(null);
  const zoneSeriesRefs = useRef<ISeriesApi<"Area">[]>([]);

  useEffect(() => {
    if (!containerRef.current) return;

    const chart = createChart(containerRef.current, {
      layout: {
        background: { color: "#020617" },
        textColor: "#cbd5f5",
      },
      grid: {
        vertLines: { color: "#0f172a" },
        horzLines: { color: "#0f172a" },
      },
      rightPriceScale: {
        borderColor: "#1e293b",
      },
      timeScale: {
        borderColor: "#1e293b",
      },
    });

    const candleSeries = chart.addCandlestickSeries({
      upColor: "#22c55e",
      downColor: "#ef4444",
      borderVisible: false,
      wickUpColor: "#22c55e",
      wickDownColor: "#ef4444",
    });

    chartRef.current = chart;
    candleSeriesRef.current = candleSeries;

    const handleResize = () => {
      if (!containerRef.current || !chartRef.current) return;
      const { clientWidth, clientHeight } = containerRef.current;
      chartRef.current.applyOptions({ width: clientWidth, height: clientHeight });
    };

    handleResize();
    window.addEventListener("resize", handleResize);

    return () => {
      window.removeEventListener("resize", handleResize);
      chart.remove();
      chartRef.current = null;
      candleSeriesRef.current = null;
    };
  }, []);

  useEffect(() => {
    if (!chartRef.current || !candleSeriesRef.current) return;

    const candles = chartData.candles.map((c) => ({
      time: new Date(c.time).getTime() / 1000,
      open: c.open,
      high: c.high,
      low: c.low,
      close: c.close,
    }));

    candleSeriesRef.current.setData(candles);

    // EMA20 series
    if (!ema20SeriesRef.current) {
      ema20SeriesRef.current = chartRef.current.addLineSeries({
        color: "#f97316",
        lineWidth: 2,
        title: "EMA20",
      });
    }
    ema20SeriesRef.current.setData(
      chartData.ema20.map((p) => ({
        time: new Date(p.time).getTime() / 1000,
        value: p.value,
      }))
    );

    // EMA50 series
    if (!ema50SeriesRef.current) {
      ema50SeriesRef.current = chartRef.current.addLineSeries({
        color: "#e5e7eb",
        lineWidth: 2,
        lineStyle: LineStyle.Dotted,
        title: "EMA50",
      });
    }
    ema50SeriesRef.current.setData(
      chartData.ema50.map((p) => ({
        time: new Date(p.time).getTime() / 1000,
        value: p.value,
      }))
    );

    // Render zones as area series
    // Clear existing zone series
    zoneSeriesRefs.current.forEach((series) => {
      chartRef.current?.removeSeries(series);
    });
    zoneSeriesRefs.current = [];

    // Render zones from chart data
    chartData.zones.forEach((zone) => {
      const zoneSeries = chartRef.current!.addAreaSeries({
        lineColor: zone.type === "support" ? "#22c55e40" : "#ef444440",
        topColor: zone.type === "support" ? "#22c55e20" : "#ef444420",
        bottomColor: zone.type === "support" ? "#22c55e05" : "#ef444405",
        lineWidth: 1,
      });
      const from = new Date(zone.from_time).getTime() / 1000;
      const to = new Date(zone.to_time).getTime() / 1000;
      zoneSeries.setData([
        { time: from, value: zone.high },
        { time: to, value: zone.high },
        { time: to, value: zone.low },
        { time: from, value: zone.low },
      ]);
      zoneSeriesRefs.current.push(zoneSeries);
    });

    // Markers
    const markers = signals.map((s) => ({
      time: new Date(s.time).getTime() / 1000,
      position: s.type === "BUY" ? "belowBar" : "aboveBar",
      color: s.type === "BUY" ? "#22c55e" : "#ef4444",
      shape: s.type === "BUY" ? "arrowUp" : "arrowDown",
      text: s.type,
    })) as any[];

    candleSeriesRef.current.setMarkers(markers);

    chartRef.current.timeScale().fitContent();

    return () => {
      // Cleanup handled in next effect
    };
  }, [chartData, signals]);

  // Apply visual instructions from explanation
  useEffect(() => {
    if (!chartRef.current || !explanation) return;

    const instructions = explanation.visual_instructions || [];

    instructions.forEach((instruction: VisualInstruction) => {
      if (instruction.type === "indicator") {
        // Toggle indicator visibility
        if (instruction.indicator === "EMA20" && ema20SeriesRef.current) {
          ema20SeriesRef.current.applyOptions({
            visible: instruction.visible !== false,
          });
        } else if (instruction.indicator === "EMA50" && ema50SeriesRef.current) {
          ema50SeriesRef.current.applyOptions({
            visible: instruction.visible !== false,
          });
        }
      } else if (instruction.type === "zone" && instruction.from_time && instruction.to_time) {
        // Add zone from visual instruction
        const zoneSeries = chartRef.current.addAreaSeries({
          lineColor: instruction.zone_kind === "support" ? "#22c55e60" : "#ef444460",
          topColor: instruction.zone_kind === "support" ? "#22c55e30" : "#ef444430",
          bottomColor: instruction.zone_kind === "support" ? "#22c55e10" : "#ef444410",
          lineWidth: 2,
        });
        const from = new Date(instruction.from_time).getTime() / 1000;
        const to = new Date(instruction.to_time).getTime() / 1000;
        if (instruction.low !== undefined && instruction.high !== undefined) {
          zoneSeries.setData([
            { time: from, value: instruction.high },
            { time: to, value: instruction.high },
            { time: to, value: instruction.low },
            { time: from, value: instruction.low },
          ]);
          zoneSeriesRefs.current.push(zoneSeries);
        }
      } else if (instruction.type === "marker" && instruction.time && instruction.price) {
        // Highlight marker (already handled by signals, but we can emphasize)
        const markerTime = new Date(instruction.time).getTime() / 1000;
        const existingMarkers = candleSeriesRef.current?.markers() || [];
        const enhancedMarkers = [
          ...existingMarkers,
          {
            time: markerTime,
            position: instruction.marker_type === "BUY" ? "belowBar" : "aboveBar",
            color: instruction.marker_type === "BUY" ? "#22c55e" : "#ef4444",
            shape: instruction.marker_type === "BUY" ? "arrowUp" : "arrowDown",
            text: instruction.marker_type,
            size: 2,
          },
        ];
        candleSeriesRef.current?.setMarkers(enhancedMarkers as any);
      }
    });
  }, [explanation]);

  useEffect(() => {
    if (!chartRef.current || !activeSignal) return;
    const time = new Date(activeSignal.time).getTime() / 1000;
    chartRef.current.timeScale().setVisibleRange({
      from: time - 60 * 60 * 24 * 10,
      to: time + 60 * 60 * 24 * 10,
    });
  }, [activeSignal]);

  return <div ref={containerRef} className="chart-container" />;
}
