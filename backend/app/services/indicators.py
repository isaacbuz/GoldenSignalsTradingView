"""Technical analysis indicator calculations."""
from typing import List
from datetime import datetime

from ..models import Candle, IndicatorPoint, MACDPoint


def calculate_ema(prices: List[float], period: int) -> List[float]:
    """
    Calculate Exponential Moving Average (EMA).

    Args:
        prices: List of closing prices
        period: EMA period (e.g., 20, 50)

    Returns:
        List of EMA values (same length as prices)
    """
    if not prices or period <= 0:
        return []

    multiplier = 2.0 / (period + 1)
    ema_values: List[float] = []
    ema = prices[0]  # Start with first price

    for price in prices:
        ema = (price - ema) * multiplier + ema
        ema_values.append(ema)

    return ema_values


def calculate_rsi(prices: List[float], period: int = 14) -> List[float]:
    """
    Calculate Relative Strength Index (RSI).

    Args:
        prices: List of closing prices
        period: RSI period (default 14)

    Returns:
        List of RSI values (same length as prices, NaN for first period-1 values)
    """
    if len(prices) < period + 1:
        return [50.0] * len(prices)  # Default neutral if not enough data

    rsi_values: List[float] = [float("nan")] * period

    # Calculate price changes
    deltas = [prices[i] - prices[i - 1] for i in range(1, len(prices))]

    # Initial average gain and loss
    gains = [d if d > 0 else 0.0 for d in deltas[:period]]
    losses = [-d if d < 0 else 0.0 for d in deltas[:period]]

    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period

    # Calculate RSI for remaining periods
    for i in range(period, len(deltas)):
        delta = deltas[i]
        gain = delta if delta > 0 else 0.0
        loss = -delta if delta < 0 else 0.0

        # Smoothed moving average
        avg_gain = (avg_gain * (period - 1) + gain) / period
        avg_loss = (avg_loss * (period - 1) + loss) / period

        if avg_loss == 0:
            rsi = 100.0
        else:
            rs = avg_gain / avg_loss
            rsi = 100.0 - (100.0 / (1.0 + rs))

        rsi_values.append(rsi)

    # Fill NaN values with first valid RSI
    first_valid = next((v for v in rsi_values if not (isinstance(v, float) and v != v)), 50.0)
    return [first_valid if (isinstance(v, float) and v != v) else v for v in rsi_values]


def calculate_macd(
    prices: List[float],
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9,
) -> tuple[List[float], List[float], List[float]]:
    """
    Calculate MACD (Moving Average Convergence Divergence).

    Args:
        prices: List of closing prices
        fast_period: Fast EMA period (default 12)
        slow_period: Slow EMA period (default 26)
        signal_period: Signal line EMA period (default 9)

    Returns:
        Tuple of (macd_line, signal_line, histogram)
    """
    if len(prices) < slow_period:
        # Not enough data
        default = [0.0] * len(prices)
        return (default, default, default)

    # Calculate EMAs
    fast_ema = calculate_ema(prices, fast_period)
    slow_ema = calculate_ema(prices, slow_period)

    # MACD line = fast EMA - slow EMA
    macd_line = [fast_ema[i] - slow_ema[i] for i in range(len(prices))]

    # Signal line = EMA of MACD line
    signal_line = calculate_ema(macd_line, signal_period)

    # Histogram = MACD - Signal
    histogram = [macd_line[i] - signal_line[i] for i in range(len(prices))]

    return (macd_line, signal_line, histogram)


def compute_indicators_from_candles(
    candles: List[Candle],
) -> tuple[List[IndicatorPoint], List[IndicatorPoint], List[IndicatorPoint], List[MACDPoint]]:
    """
    Compute all indicators from a list of candles.

    Returns:
        Tuple of (ema20, ema50, rsi, macd)
    """
    if not candles:
        return ([], [], [], [])

    prices = [c.close for c in candles]
    times = [c.time for c in candles]

    # Calculate indicators
    ema20_values = calculate_ema(prices, 20)
    ema50_values = calculate_ema(prices, 50)
    rsi_values = calculate_rsi(prices, 14)
    macd_line, signal_line, histogram = calculate_macd(prices)

    # Build indicator point lists
    ema20 = [
        IndicatorPoint(time=times[i], value=ema20_values[i])
        for i in range(len(candles))
    ]
    ema50 = [
        IndicatorPoint(time=times[i], value=ema50_values[i])
        for i in range(len(candles))
    ]
    rsi = [
        IndicatorPoint(time=times[i], value=rsi_values[i])
        for i in range(len(candles))
    ]
    macd = [
        MACDPoint(
            time=times[i],
            macd=macd_line[i],
            signal=signal_line[i],
            hist=histogram[i],
        )
        for i in range(len(candles))
    ]

    return (ema20, ema50, rsi, macd)

