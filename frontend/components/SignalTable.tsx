"use client";

import type { Signal } from "../lib/types";

interface Props {
  signals: Signal[];
  activeSignalId: string | null;
  onActiveSignalChange: (id: string | null) => void;
}

export function SignalTable({ signals, activeSignalId, onActiveSignalChange }: Props) {
  return (
    <div className="h-full flex flex-col px-4 py-2 text-xs">
      <div className="flex items-center justify-between mb-2">
        <h3 className="font-semibold text-slate-200 text-sm">Signals</h3>
        <span className="text-slate-500 text-[11px]">{signals.length} events</span>
      </div>
      <div className="flex-1 overflow-y-auto border border-slate-800 rounded-md">
        <table className="w-full border-collapse text-[11px]">
          <thead className="bg-slate-900/80 text-slate-400">
            <tr>
              <th className="text-left px-2 py-1 font-medium">Time</th>
              <th className="text-left px-2 py-1 font-medium">Type</th>
              <th className="text-right px-2 py-1 font-medium">Price</th>
              <th className="text-right px-2 py-1 font-medium">Conf.</th>
            </tr>
          </thead>
          <tbody>
            {signals.map((s) => {
              const active = s.id === activeSignalId;
              return (
                <tr
                  key={s.id}
                  className={
                    "cursor-pointer border-t border-slate-800/80 " +
                    (active ? "bg-slate-900/80" : "hover:bg-slate-900/60")
                  }
                  onClick={() => onActiveSignalChange(s.id)}
                >
                  <td className="px-2 py-1">
                    {new Date(s.time).toLocaleDateString(undefined, {
                      month: "short",
                      day: "2-digit",
                    })}
                  </td>
                  <td className="px-2 py-1">
                    <span
                      className={
                        "inline-flex items-center px-2 py-[2px] rounded-full text-[10px] font-semibold " +
                        (s.type === "BUY"
                          ? "bg-emerald-500/10 text-emerald-300 ring-1 ring-emerald-500/30"
                          : "bg-rose-500/10 text-rose-300 ring-1 ring-rose-500/30")
                      }
                    >
                      {s.type}
                    </span>
                  </td>
                  <td className="px-2 py-1 text-right">{s.price.toFixed(2)}</td>
                  <td className="px-2 py-1 text-right">{Math.round(s.confidence * 100)}%</td>
                </tr>
              );
            })}
            {signals.length === 0 && (
              <tr>
                <td colSpan={4} className="px-2 py-3 text-center text-slate-500">
                  No signals.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
