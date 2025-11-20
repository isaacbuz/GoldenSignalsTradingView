"""Tests for explanation generation."""
import pytest
from datetime import datetime

from app.models import ChartData, Candle, Signal, IndicatorPoint, MACDPoint
from app.services.explanations import ExplanationService, StubLLMClient


def create_test_chart() -> ChartData:
    """Create a minimal test chart."""
    now = datetime.utcnow()
    candles = [
        Candle(
            time=now,
            open=50.0,
            high=51.0,
            low=49.0,
            close=50.0,
            volume=1000,
        )
    ]

    return ChartData(
        symbol="TEST",
        timeframe="1D",
        candles=candles,
        ema20=[IndicatorPoint(time=now, value=50.0)],
        ema50=[IndicatorPoint(time=now, value=50.0)],
        rsi=[IndicatorPoint(time=now, value=50.0)],
        macd=[MACDPoint(time=now, macd=0.0, signal=0.0, hist=0.0)],
        zones=[],
    )


def test_stub_llm_client():
    """Test stub LLM client generates explanations."""
    client = StubLLMClient()
    chart = create_test_chart()
    signal = Signal(
        id="test_signal",
        symbol="TEST",
        timeframe="1D",
        time=datetime.utcnow(),
        price=50.0,
        type="BUY",
        reason_codes=["TEST"],
        confidence=0.8,
    )

    title, paragraphs, visuals = client.generate_explanation(signal, chart, {})

    assert title
    assert paragraphs
    assert isinstance(visuals, list)


def test_explanation_service():
    """Test explanation service."""
    service = ExplanationService()
    chart = create_test_chart()
    signal = Signal(
        id="test_signal",
        symbol="TEST",
        timeframe="1D",
        time=datetime.utcnow(),
        price=50.0,
        type="BUY",
        reason_codes=["TEST"],
        confidence=0.8,
    )

    explanation = service.generate_explanation(signal, chart)

    assert explanation.signal_id == signal.id
    assert explanation.title
    assert len(explanation.paragraphs) > 0
    assert isinstance(explanation.visual_instructions, list)

