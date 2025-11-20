"use client";

import type { ChartData } from "../lib/types";

interface Props {
  chartData: ChartData;
}

export function IndicatorsStack({ chartData }: Props) {
  const lastRsi = chartData.rsi.at(-1)?.value ?? 50;
  const lastMacd = chartData.macd.at(-1);

  return (
    <div className="flex h-full">
      <div className="flex-1 border-r border-slate-800 px-4 py-2 flex flex-col">
        <h3 className="text-xs font-semibold text-slate-300 mb-1">RSI</h3>
        <div className="flex-1 flex items-center justify-between text-xs text-slate-400">
          <span>Last: {lastRsi.toFixed(1)}</span>
          <span>
            Regime:{" "}
            <span className="font-semibold text-slate-100">
              {lastRsi < 30 ? "Oversold" : lastRsi > 70 ? "Overbought" : "Neutral"}
            </span>
          </span>
        </div>
      </div>
      <div className="flex-1 px-4 py-2 flex flex-col">
        <h3 className="text-xs font-semibold text-slate-300 mb-1">MACD</h3>
        <div className="flex-1 flex items-center justify-between text-xs text-slate-400">
          <span>
            MACD:{" "}
            <span className="font-semibold text-slate-100">
              {lastMacd ? lastMacd.macd.toFixed(3) : "--"}
            </span>
          </span>
          <span>
            Hist:{" "}
            <span className="font-semibold text-slate-100">
              {lastMacd ? lastMacd.hist.toFixed(3) : "--"}
            </span>
          </span>
        </div>
      </div>
    </div>
  );
}
