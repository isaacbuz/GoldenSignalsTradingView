"use client";

import type { Explanation } from "../lib/types";

interface Props {
  explanation: Explanation | null;
}

export function AICommentary({ explanation }: Props) {
  return (
    <div className="flex flex-col h-full overflow-hidden">
      <h2 className="text-base font-semibold mb-3">AI Explanation</h2>
      <div className="flex-1 overflow-y-auto pr-1 text-sm leading-relaxed text-slate-300 space-y-3">
        {explanation ? (
          <>
            <p className="font-medium text-slate-100">{explanation.title}</p>
            {explanation.paragraphs.map((p, idx) => (
              <p key={idx}>{p}</p>
            ))}
          </>
        ) : (
          <p className="text-slate-500 text-sm">Select a signal to see its explanation.</p>
        )}
      </div>
    </div>
  );
}
