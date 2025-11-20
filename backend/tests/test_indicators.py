"""Tests for indicator calculations."""
import pytest
from datetime import datetime, timedelta

from app.models import Candle
from app.services.indicators import (
    calculate_ema,
    calculate_rsi,
    calculate_macd,
    compute_indicators_from_candles,
)


def test_calculate_ema():
    """Test EMA calculation."""
    prices = [10.0, 11.0, 12.0, 13.0, 14.0]
    ema = calculate_ema(prices, period=3)

    assert len(ema) == len(prices)
    assert ema[0] == prices[0]  # First value is the first price
    assert ema[-1] > ema[0]  # Should be trending up


def test_calculate_rsi():
    """Test RSI calculation."""
    # Create prices that oscillate
    prices = [50.0] * 20
    for i in range(10):
        prices[i] = 50.0 - (i * 0.5)  # Downward trend
    for i in range(10, 20):
        prices[i] = 45.0 + ((i - 10) * 0.5)  # Upward trend

    rsi = calculate_rsi(prices, period=14)

    assert len(rsi) == len(prices)
    # RSI should be between 0 and 100
    assert all(0 <= v <= 100 for v in rsi if not (isinstance(v, float) and v != v))


def test_calculate_macd():
    """Test MACD calculation."""
    prices = [50.0 + i * 0.1 for i in range(50)]
    macd_line, signal_line, histogram = calculate_macd(prices)

    assert len(macd_line) == len(prices)
    assert len(signal_line) == len(prices)
    assert len(histogram) == len(prices)
    # Histogram should be MACD - Signal
    assert abs(histogram[-1] - (macd_line[-1] - signal_line[-1])) < 0.001


def test_compute_indicators_from_candles():
    """Test computing all indicators from candles."""
    now = datetime.utcnow()
    candles = [
        Candle(
            time=now + timedelta(days=i),
            open=50.0 + i * 0.1,
            high=51.0 + i * 0.1,
            low=49.0 + i * 0.1,
            close=50.0 + i * 0.1,
            volume=1000,
        )
        for i in range(30)
    ]

    ema20, ema50, rsi, macd = compute_indicators_from_candles(candles)

    assert len(ema20) == len(candles)
    assert len(ema50) == len(candles)
    assert len(rsi) == len(candles)
    assert len(macd) == len(candles)

