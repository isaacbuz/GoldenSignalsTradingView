"""AI explanation and visual instruction generation service."""
from abc import ABC, abstractmethod
from typing import Protocol

from ..models import ChartData, Signal, Explanation, VisualInstruction
from ..core.config import settings


class LLMClient(Protocol):
    """Protocol for LLM clients."""

    def generate_explanation(
        self, signal: Signal, chart: ChartData, context: dict
    ) -> tuple[str, str, list[VisualInstruction]]:
        """
        Generate explanation text and visual instructions.

        Returns:
            Tuple of (title, paragraphs_text, visual_instructions)
        """
        ...


class StubLLMClient:
    """Stub LLM client that generates deterministic explanations."""

    def generate_explanation(
        self, signal: Signal, chart: ChartData, context: dict
    ) -> tuple[str, str, list[VisualInstruction]]:
        """Generate a deterministic explanation based on signal type and context."""
        rsi = context.get("rsi", 50.0)
        macd_hist = context.get("macd_hist", 0.0)
        price_vs_ema20 = context.get("price_vs_ema20", 0.0)

        if signal.type == "BUY":
            title = "Buy Signal: Oversold Bounce with Momentum Shift"
            paragraphs = [
                f"A buy signal has been generated at ${signal.price:.2f} as the price has "
                f"bounced off a support level. The RSI reading of {rsi:.1f} indicates "
                "oversold conditions, suggesting the selling pressure may be exhausted.",
                "The MACD histogram has turned positive, indicating a shift in momentum "
                "from bearish to bullish. The faster EMA (20-period) is positioned to "
                "cross above the slower EMA (50-period), which would confirm the trend reversal.",
            ]
            visuals = [
                VisualInstruction(
                    type="marker",
                    time=signal.time,
                    price=signal.price,
                    marker_type="BUY",
                ),
                VisualInstruction(
                    type="indicator",
                    indicator="EMA20",
                    visible=True,
                ),
                VisualInstruction(
                    type="indicator",
                    indicator="EMA50",
                    visible=True,
                ),
            ]
        else:  # SELL
            title = "Sell Signal: Overbought Exhaustion with Momentum Divergence"
            paragraphs = [
                f"A sell signal has been generated at ${signal.price:.2f} as the price has "
                f"reached overbought levels. The RSI reading of {rsi:.1f} suggests the "
                "market may be due for a pullback.",
                "The MACD histogram has turned negative, indicating weakening momentum. "
                "The price is trading well above the moving averages, which increases the "
                "risk of a mean reversion move lower.",
            ]
            visuals = [
                VisualInstruction(
                    type="marker",
                    time=signal.time,
                    price=signal.price,
                    marker_type="SELL",
                ),
                VisualInstruction(
                    type="indicator",
                    indicator="EMA20",
                    visible=True,
                ),
                VisualInstruction(
                    type="indicator",
                    indicator="EMA50",
                    visible=True,
                ),
            ]

        return (title, "\n\n".join(paragraphs), visuals)


class OpenAILLMClient:
    """OpenAI LLM client (stub for future implementation)."""

    def __init__(self, api_key: str, model: str = "gpt-4"):
        self.api_key = api_key
        self.model = model

    def generate_explanation(
        self, signal: Signal, chart: ChartData, context: dict
    ) -> tuple[str, str, list[VisualInstruction]]:
        """Generate explanation using OpenAI API."""
        # TODO: Implement OpenAI API call
        # For now, fall back to stub
        stub = StubLLMClient()
        return stub.generate_explanation(signal, chart, context)


class ExplanationService:
    """Service for generating AI explanations with visual instructions."""

    def __init__(self, llm_client: LLMClient | None = None):
        self.llm_client = llm_client or self._get_llm_client()

    def _get_llm_client(self) -> LLMClient:
        """Get the configured LLM client."""
        if settings.LLM_PROVIDER == "openai" and settings.LLM_API_KEY:
            return OpenAILLMClient(api_key=settings.LLM_API_KEY, model=settings.LLM_MODEL)
        else:
            return StubLLMClient()

    def generate_explanation(self, signal: Signal, chart: ChartData) -> Explanation:
        """
        Generate a complete explanation for a signal.

        This includes:
        - Rich text explanation
        - Visual instructions for chart overlays
        """
        # Build context from chart data
        signal_idx = next(
            (i for i, c in enumerate(chart.candles) if c.time == signal.time),
            len(chart.candles) - 1,
        )

        rsi = chart.rsi[signal_idx].value if signal_idx < len(chart.rsi) else 50.0
        macd = chart.macd[signal_idx] if signal_idx < len(chart.macd) else None
        ema20 = chart.ema20[signal_idx].value if signal_idx < len(chart.ema20) else signal.price
        price_vs_ema20 = signal.price - ema20

        context = {
            "rsi": rsi,
            "macd_hist": macd.hist if macd else 0.0,
            "price_vs_ema20": price_vs_ema20,
            "signal_idx": signal_idx,
        }

        # Generate explanation from LLM
        title, paragraphs_text, visual_instructions = self.llm_client.generate_explanation(
            signal, chart, context
        )

        # Split paragraphs
        paragraphs = [p.strip() for p in paragraphs_text.split("\n\n") if p.strip()]

        # Add zone instructions if signal is near a zone
        for zone in chart.zones:
            if zone.low <= signal.price <= zone.high:
                visual_instructions.append(
                    VisualInstruction(
                        type="zone",
                        from_time=zone.from_time,
                        to_time=zone.to_time,
                        low=zone.low,
                        high=zone.high,
                        zone_kind=zone.type,
                    )
                )

        return Explanation(
            signal_id=signal.id,
            title=title,
            paragraphs=paragraphs,
            visual_instructions=visual_instructions,
        )


# Global service instance
explanation_service = ExplanationService()

