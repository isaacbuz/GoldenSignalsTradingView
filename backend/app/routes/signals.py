from fastapi import APIRouter, Query

from ..models import SignalsResponse
from ..services.market_data import get_market_data_provider
from ..services.signals import signal_service

router = APIRouter(tags=["signals"])


@router.get("/signals", response_model=SignalsResponse)
async def get_signals(
    symbol: str = Query("DEMO"),
    timeframe: str = Query("1D"),
):
    """Fetch trading signals for a symbol and timeframe."""
    provider = get_market_data_provider()
    chart = provider.get_chart_data(symbol=symbol, timeframe=timeframe)
    signals = signal_service.generate_signals(chart)
    return SignalsResponse(signals=signals)
