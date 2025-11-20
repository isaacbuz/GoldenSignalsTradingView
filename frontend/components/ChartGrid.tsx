"use client";

import { useMemo } from "react";
import type { ChartData, Signal, Explanation } from "../lib/types";
import { CandleChart } from "./CandleChart";
import { AICommentary } from "./AICommentary";
import { SignalTable } from "./SignalTable";
import { IndicatorsStack } from "./IndicatorsStack";

interface Props {
  chartData: ChartData | null;
  signals: Signal[];
  activeSignalId: string | null;
  onActiveSignalChange: (id: string | null) => void;
  explanation: Explanation | null;
}

export function ChartGrid({
  chartData,
  signals,
  activeSignalId,
  onActiveSignalChange,
  explanation,
}: Props) {
  const activeSignal = useMemo(
    () => signals.find((s) => s.id === activeSignalId) || null,
    [signals, activeSignalId]
  );

  return (
    <div className="flex flex-1 overflow-hidden">
      <div className="flex-1 flex flex-col border-r border-slate-800">
        <div className="flex-1 grid grid-rows-[3fr_1fr_1fr]">
          <div className="border-b border-slate-800 bg-slate-900/60">
            {chartData && (
              <CandleChart
                chartData={chartData}
                signals={signals}
                activeSignal={activeSignal}
                explanation={explanation}
              />
            )}
          </div>
          <div className="border-b border-slate-800 bg-slate-950/80">
            {chartData && <IndicatorsStack chartData={chartData} />}
          </div>
          <div className="bg-slate-950/80">
            <SignalTable
              signals={signals}
              activeSignalId={activeSignalId}
              onActiveSignalChange={onActiveSignalChange}
            />
          </div>
        </div>
      </div>
      <div className="w-[340px] bg-slate-950 px-5 py-4 flex flex-col">
        <AICommentary explanation={explanation} />
      </div>
    </div>
  );
}
