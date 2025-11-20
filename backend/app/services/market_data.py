"""Market data provider abstraction."""
from abc import ABC, abstractmethod
from typing import Protocol
from datetime import datetime, timedelta

from ..models import ChartData, Candle, Zone
from ..core.config import settings
from .indicators import compute_indicators_from_candles


class MarketDataProvider(Protocol):
    """Protocol for market data providers."""

    def get_chart_data(
        self, symbol: str, timeframe: str, start_time: datetime | None = None, end_time: datetime | None = None
    ) -> ChartData:
        """Fetch chart data for a symbol and timeframe."""
        ...


class DemoMarketDataProvider:
    """Demo market data provider that generates synthetic data."""

    def get_chart_data(
        self, symbol: str, timeframe: str, start_time: datetime | None = None, end_time: datetime | None = None
    ) -> ChartData:
        """Generate synthetic chart data."""
        now = datetime.utcnow()
        days = 60
        candles: list[Candle] = []

        # Generate synthetic price data (random walk with trend)
        price = 50.0
        trend = 0.05  # Slight upward trend

        for i in range(days):
            t = now - timedelta(days=(days - i))
            if start_time and t < start_time:
                continue
            if end_time and t > end_time:
                break

            # Random walk with slight trend
            change = (i % 7 - 3) * 0.2 + trend
            open_ = price
            close = max(40.0, price + change)
            high = max(open_, close) + abs(change) * 0.5 + 0.3
            low = min(open_, close) - abs(change) * 0.5 - 0.3
            volume = 1000 + (i % 10) * 100
            price = close

            candles.append(
                Candle(
                    time=t,
                    open=open_,
                    high=high,
                    low=low,
                    close=close,
                    volume=volume,
                )
            )

        if not candles:
            # Return empty chart if no candles
            return ChartData(
                symbol=symbol,
                timeframe=timeframe,
                candles=[],
                ema20=[],
                ema50=[],
                rsi=[],
                macd=[],
                zones=[],
            )

        # Compute indicators
        ema20, ema50, rsi, macd = compute_indicators_from_candles(candles)

        # Generate zones (simple support/resistance detection)
        zones = self._detect_zones(candles)

        return ChartData(
            symbol=symbol,
            timeframe=timeframe,
            candles=candles,
            ema20=ema20,
            ema50=ema50,
            rsi=rsi,
            macd=macd,
            zones=zones,
        )

    def _detect_zones(self, candles: list[Candle]) -> list[Zone]:
        """Simple zone detection (support/resistance)."""
        if len(candles) < 20:
            return []

        zones: list[Zone] = []

        # Find local minima (support) and maxima (resistance)
        prices = [c.close for c in candles]
        window = 5

        for i in range(window, len(candles) - window):
            local_prices = prices[i - window : i + window + 1]
            current_price = prices[i]

            # Support: local minimum
            if current_price == min(local_prices):
                zones.append(
                    Zone(
                        type="support",
                        from_time=candles[i - window].time,
                        to_time=candles[i + window].time,
                        low=current_price - 1.0,
                        high=current_price + 1.0,
                    )
                )

            # Resistance: local maximum
            if current_price == max(local_prices):
                zones.append(
                    Zone(
                        type="resistance",
                        from_time=candles[i - window].time,
                        to_time=candles[i + window].time,
                        low=current_price - 1.0,
                        high=current_price + 1.0,
                    )
                )

        # Limit to 2-3 zones
        return zones[:3]


# Factory function to get the appropriate provider
def get_market_data_provider() -> MarketDataProvider:
    """Get the configured market data provider."""
    if settings.DEMO_MODE or settings.MARKET_DATA_PROVIDER == "demo":
        return DemoMarketDataProvider()

    # Future: Add real providers here
    # if settings.MARKET_DATA_PROVIDER == "alpaca":
    #     return AlpacaMarketDataProvider(api_key=settings.MARKET_DATA_API_KEY)
    # elif settings.MARKET_DATA_PROVIDER == "finnhub":
    #     return FinnhubMarketDataProvider(api_key=settings.MARKET_DATA_API_KEY)

    return DemoMarketDataProvider()  # Default fallback

