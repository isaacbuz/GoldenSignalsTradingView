import { render, screen } from "@testing-library/react";
import { AICommentary } from "../components/AICommentary";
import type { Explanation } from "../lib/types";

const mockExplanation: Explanation = {
  signal_id: "sig1",
  title: "Test Explanation Title",
  paragraphs: ["First paragraph.", "Second paragraph."],
  visual_instructions: [],
};

describe("AICommentary", () => {
  it("renders explanation when provided", () => {
    render(<AICommentary explanation={mockExplanation} />);

    expect(screen.getByText("Test Explanation Title")).toBeInTheDocument();
    expect(screen.getByText("First paragraph.")).toBeInTheDocument();
    expect(screen.getByText("Second paragraph.")).toBeInTheDocument();
  });

  it("renders placeholder when no explanation", () => {
    render(<AICommentary explanation={null} />);

    expect(
      screen.getByText("Select a signal to see its explanation.")
    ).toBeInTheDocument();
  });
});

