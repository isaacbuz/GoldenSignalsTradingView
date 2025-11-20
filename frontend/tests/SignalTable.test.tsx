import { render, screen, fireEvent } from "@testing-library/react";
import { vi } from "vitest";
import { SignalTable } from "../components/SignalTable";
import type { Signal } from "../lib/types";

const mockSignals: Signal[] = [
  {
    id: "sig1",
    symbol: "TEST",
    timeframe: "1D",
    time: "2024-01-01T00:00:00Z",
    price: 50.0,
    type: "BUY",
    reason_codes: ["TEST"],
    confidence: 0.8,
  },
  {
    id: "sig2",
    symbol: "TEST",
    timeframe: "1D",
    time: "2024-01-02T00:00:00Z",
    price: 52.0,
    type: "SELL",
    reason_codes: ["TEST"],
    confidence: 0.75,
  },
];

describe("SignalTable", () => {
  it("renders signals", () => {
    const onActiveSignalChange = vi.fn();
    render(
      <SignalTable
        signals={mockSignals}
        activeSignalId={null}
        onActiveSignalChange={onActiveSignalChange}
      />
    );

    expect(screen.getByText("BUY")).toBeInTheDocument();
    expect(screen.getByText("SELL")).toBeInTheDocument();
  });

  it("calls onActiveSignalChange when row is clicked", () => {
    const onActiveSignalChange = vi.fn();
    render(
      <SignalTable
        signals={mockSignals}
        activeSignalId={null}
        onActiveSignalChange={onActiveSignalChange}
      />
    );

    const buyRow = screen.getByText("BUY").closest("tr");
    if (buyRow) {
      fireEvent.click(buyRow);
      expect(onActiveSignalChange).toHaveBeenCalledWith("sig1");
    }
  });

  it("highlights active signal", () => {
    const onActiveSignalChange = vi.fn();
    const { container } = render(
      <SignalTable
        signals={mockSignals}
        activeSignalId="sig1"
        onActiveSignalChange={onActiveSignalChange}
      />
    );

    const activeRow = container.querySelector("tr.bg-slate-900\\/80");
    expect(activeRow).toBeInTheDocument();
  });
});

