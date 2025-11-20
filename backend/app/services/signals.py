"""Signal generation service."""
from typing import List
from datetime import datetime
import uuid

from ..models import ChartData, Signal, IndicatorPoint, MACDPoint
from ..core.config import settings


class SignalService:
    """Service for generating trading signals from chart data."""

    def generate_signals(self, chart: ChartData) -> List[Signal]:
        """
        Generate trading signals based on chart data and indicators.

        In demo mode, generates simple signals. In production, this would use
        more sophisticated pattern recognition and backtesting.
        """
        if settings.DEMO_MODE:
            return self._generate_demo_signals(chart)
        else:
            return self._generate_production_signals(chart)

    def _generate_demo_signals(self, chart: ChartData) -> List[Signal]:
        """Generate demo signals for testing."""
        signals: List[Signal] = []
        candles = chart.candles

        if len(candles) < 20:
            return signals

        # Find potential buy/sell points based on indicators
        for i in range(20, len(candles)):
            candle = candles[i]
            rsi = chart.rsi[i].value if i < len(chart.rsi) else 50.0
            macd = chart.macd[i] if i < len(chart.macd) else None

            # Buy signal: RSI oversold + MACD bullish crossover
            if rsi < 35 and macd and macd.hist > 0 and i > 0:
                prev_macd = chart.macd[i - 1] if i - 1 < len(chart.macd) else None
                if prev_macd and prev_macd.hist <= 0:  # Crossover
                    signals.append(
                        Signal(
                            id=f"sig_{uuid.uuid4().hex[:8]}",
                            symbol=chart.symbol,
                            timeframe=chart.timeframe,
                            time=candle.time,
                            price=candle.close,
                            type="BUY",
                            reason_codes=["RSI_OVERSOLD", "MACD_BULLISH_CROSSOVER", "SUPPORT_BOUNCE"],
                            confidence=0.75,
                        )
                    )

            # Sell signal: RSI overbought + MACD bearish crossover
            if rsi > 65 and macd and macd.hist < 0 and i > 0:
                prev_macd = chart.macd[i - 1] if i - 1 < len(chart.macd) else None
                if prev_macd and prev_macd.hist >= 0:  # Crossover
                    signals.append(
                        Signal(
                            id=f"sig_{uuid.uuid4().hex[:8]}",
                            symbol=chart.symbol,
                            timeframe=chart.timeframe,
                            time=candle.time,
                            price=candle.close,
                            type="SELL",
                            reason_codes=["RSI_OVERBOUGHT", "MACD_BEARISH_CROSSOVER", "RESISTANCE_TOUCH"],
                            confidence=0.72,
                        )
                    )

        # Limit to a few signals for demo
        return signals[:5]

    def _generate_production_signals(self, chart: ChartData) -> List[Signal]:
        """
        Production signal generation (more sophisticated).

        This would include:
        - Pattern recognition (head & shoulders, triangles, etc.)
        - Volume analysis
        - Multi-timeframe confirmation
        - Backtested strategies
        """
        # For now, use demo logic but could be enhanced
        return self._generate_demo_signals(chart)


# Global service instance
signal_service = SignalService()

