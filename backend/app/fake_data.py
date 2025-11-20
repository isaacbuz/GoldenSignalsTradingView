from datetime import datetime, timedelta
from typing import List

from .models import (
    Candle,
    IndicatorPoint,
    MACDPoint,
    Zone,
    ChartData,
    Signal,
    Explanation,
    VisualInstruction,
)


def generate_demo_chart(symbol: str = "DEMO", days: int = 60) -> ChartData:
    now = datetime.utcnow()
    candles: List[Candle] = []
    ema20: List[IndicatorPoint] = []
    ema50: List[IndicatorPoint] = []
    rsi: List[IndicatorPoint] = []
    macd: List[MACDPoint] = []

    price = 50.0
    for i in range(days):
        t = now - timedelta(days=(days - i))
        # simple random walk
        change = (i % 7 - 3) * 0.2
        open_ = price
        close = max(40.0, price + change)
        high = max(open_, close) + 0.5
        low = min(open_, close) - 0.5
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

        # naive EMA approximation for demo
        ema20_val = 0.9 * (ema20[-1].value if ema20 else close) + 0.1 * close
        ema50_val = 0.95 * (ema50[-1].value if ema50 else close) + 0.05 * close
        ema20.append(IndicatorPoint(time=t, value=ema20_val))
        ema50.append(IndicatorPoint(time=t, value=ema50_val))

        rsi_val = 30 + (i % 40)  # fake oscillation 30-70
        rsi.append(IndicatorPoint(time=t, value=rsi_val))

        macd.append(
            MACDPoint(
                time=t,
                macd=ema20_val - ema50_val,
                signal=(ema20_val - ema50_val) * 0.8,
                hist=(ema20_val - ema50_val) * 0.2,
            )
        )

    zones = [
        Zone(
            type="support",
            from_time=candles[5].time,
            to_time=candles[20].time,
            low=44.0,
            high=46.0,
        ),
        Zone(
            type="resistance",
            from_time=candles[35].time,
            to_time=candles[-5].time,
            low=52.0,
            high=54.0,
        ),
    ]

    return ChartData(
        symbol=symbol,
        timeframe="1D",
        candles=candles,
        ema20=ema20,
        ema50=ema50,
        rsi=rsi,
        macd=macd,
        zones=zones,
    )


def generate_demo_signals(chart: ChartData) -> List[Signal]:
    candles = chart.candles
    signals: List[Signal] = []

    if len(candles) < 10:
        return signals

    # simple demo: BUY near support in middle, SELL near resistance later
    mid = len(candles) // 2
    late = int(len(candles) * 0.8)

    buy_candle = candles[mid]
    sell_candle = candles[late]

    signals.append(
        Signal(
            id="sig_buy_demo",
            symbol=chart.symbol,
            timeframe=chart.timeframe,
            time=buy_candle.time,
            price=buy_candle.close,
            type="BUY",
            reason_codes=["RSI_OVERSOLD", "SUPPORT_BOUNCE", "EMA_TURN_UP"],
            confidence=0.82,
        )
    )
    signals.append(
        Signal(
            id="sig_sell_demo",
            symbol=chart.symbol,
            timeframe=chart.timeframe,
            time=sell_candle.time,
            price=sell_candle.close,
            type="SELL",
            reason_codes=["RSI_OVERBOUGHT", "RESISTANCE_TOUCH", "WEAK_MOMENTUM"],
            confidence=0.78,
        )
    )
    return signals


def explanation_for_signal(signal: Signal) -> Explanation:
    if signal.type == "BUY":
        title = "Buy signal at support with rising momentum"
        paragraphs = [
            "A buy signal has been generated as the price has bounced off the support zone. "
            "Short-term momentum indicators are turning up.",
            "The 20-period EMA is flattening and starting to rise above the longer EMA, "
            "suggesting a potential trend reversal from the prior decline.",
        ]
        visuals = [
            VisualInstruction(
                type="zone",
                from_time=signal.time,
                to_time=signal.time,
                low=signal.price - 2,
                high=signal.price + 2,
                zone_kind="support",
            ),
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
        ]
    else:
        title = "Sell signal near resistance with stretched momentum"
        paragraphs = [
            "A sell signal has been generated as the price has pushed into a resistance zone after an extended advance.",
            "Momentum indicators show signs of exhaustion, and the faster EMA is rolling over, "
            "increasing the risk of a pullback.",
        ]
        visuals = [
            VisualInstruction(
                type="zone",
                from_time=signal.time,
                to_time=signal.time,
                low=signal.price - 2,
                high=signal.price + 2,
                zone_kind="resistance",
            ),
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
        ]

    return Explanation(
        signal_id=signal.id,
        title=title,
        paragraphs=paragraphs,
        visual_instructions=visuals,
    )
