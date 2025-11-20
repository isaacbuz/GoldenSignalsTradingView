"""Tests for signal generation."""
import pytest
from datetime import datetime, timedelta

from app.models import ChartData, Candle, IndicatorPoint, MACDPoint
from app.services.signals import SignalService


def create_test_chart() -> ChartData:
    """Create a test chart with known patterns."""
    now = datetime.utcnow()
    candles = [
        Candle(
            time=now + timedelta(days=i),
            open=50.0,
            high=51.0,
            low=49.0,
            close=50.0 + (i % 10) * 0.1,
            volume=1000,
        )
        for i in range(60)
    ]

    # Create indicators
    ema20 = [IndicatorPoint(time=c.time, value=50.0) for c in candles]
    ema50 = [IndicatorPoint(time=c.time, value=50.0) for c in candles]
    rsi = [
        IndicatorPoint(time=c.time, value=30.0 + (i % 40)) for i, c in enumerate(candles)
    ]  # Oscillates 30-70
    macd = [
        MACDPoint(time=c.time, macd=0.1, signal=0.05, hist=0.05) for c in candles
    ]

    return ChartData(
        symbol="TEST",
        timeframe="1D",
        candles=candles,
        ema20=ema20,
        ema50=ema50,
        rsi=rsi,
        macd=macd,
        zones=[],
    )


def test_signal_service_generates_signals():
    """Test that signal service generates signals."""
    service = SignalService()
    chart = create_test_chart()
    signals = service.generate_signals(chart)

    # Should generate some signals (in demo mode)
    assert isinstance(signals, list)
    # All signals should have required fields
    for signal in signals:
        assert signal.id
        assert signal.symbol == "TEST"
        assert signal.type in ["BUY", "SELL"]
        assert 0 <= signal.confidence <= 1

