from typing import List, Literal, Optional
from datetime import datetime
from pydantic import BaseModel, Field


Timeframe = Literal["1m", "5m", "15m", "1h", "4h", "1D"]


class Candle(BaseModel):
    time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class IndicatorPoint(BaseModel):
    time: datetime
    value: float


class Zone(BaseModel):
    type: Literal["support", "resistance"]
    from_time: datetime
    to_time: datetime
    low: float
    high: float


class MACDPoint(BaseModel):
    time: datetime
    macd: float
    signal: float
    hist: float


class ChartData(BaseModel):
    symbol: str
    timeframe: Timeframe
    candles: List[Candle]
    ema20: List[IndicatorPoint]
    ema50: List[IndicatorPoint]
    rsi: List[IndicatorPoint]
    macd: List[MACDPoint]
    zones: List[Zone]


class SignalType(str):
    BUY = "BUY"
    SELL = "SELL"


class Signal(BaseModel):
    id: str
    symbol: str
    timeframe: Timeframe
    time: datetime
    price: float
    type: Literal["BUY", "SELL"]
    reason_codes: List[str] = Field(default_factory=list)
    confidence: float = 0.0


class SignalsResponse(BaseModel):
    signals: List[Signal]


class VisualInstruction(BaseModel):
    """LLM-controlled description of what to draw on the chart.

    type:
      - indicator: show/hide an indicator line
      - zone: draw a support/resistance zone
      - marker: draw a BUY/SELL tag at a point
    """

    type: Literal["indicator", "zone", "marker"]
    indicator: Optional[str] = None  # e.g. "EMA20", "RSI"
    visible: Optional[bool] = None

    # For zones
    from_time: Optional[datetime] = None
    to_time: Optional[datetime] = None
    low: Optional[float] = None
    high: Optional[float] = None
    zone_kind: Optional[Literal["support", "resistance"]] = None

    # For markers
    time: Optional[datetime] = None
    price: Optional[float] = None
    marker_type: Optional[Literal["BUY", "SELL"]] = None


class Explanation(BaseModel):
    signal_id: str
    title: str
    paragraphs: List[str]
    visual_instructions: List[VisualInstruction] = Field(default_factory=list)
