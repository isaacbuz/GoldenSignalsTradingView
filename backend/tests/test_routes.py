"""Tests for API routes."""
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "demo_mode" in data


def test_chart_data_endpoint():
    """Test chart data endpoint."""
    response = client.get("/api/chart-data?symbol=TEST&timeframe=1D")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "TEST"
    assert "candles" in data
    assert "ema20" in data
    assert "ema50" in data
    assert "rsi" in data
    assert "macd" in data


def test_signals_endpoint():
    """Test signals endpoint."""
    response = client.get("/api/signals?symbol=TEST&timeframe=1D")
    assert response.status_code == 200
    data = response.json()
    assert "signals" in data
    assert isinstance(data["signals"], list)


def test_explanations_endpoint():
    """Test explanations endpoint."""
    # First get signals to get a valid signal ID
    signals_response = client.get("/api/signals?symbol=TEST&timeframe=1D")
    signals = signals_response.json()["signals"]

    if signals:
        signal_id = signals[0]["id"]
        response = client.get(f"/api/explanations/{signal_id}?symbol=TEST&timeframe=1D")
        assert response.status_code == 200
        data = response.json()
        assert data["signal_id"] == signal_id
        assert "title" in data
        assert "paragraphs" in data
        assert "visual_instructions" in data
    else:
        pytest.skip("No signals generated for testing")

