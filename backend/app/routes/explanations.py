from fastapi import APIRouter, HTTPException, Query

from ..models import Explanation
from ..services.market_data import get_market_data_provider
from ..services.signals import signal_service
from ..services.explanations import explanation_service

router = APIRouter(tags=["explanations"])


@router.get("/explanations/{signal_id}", response_model=Explanation)
async def get_explanation(
    signal_id: str,
    symbol: str = Query("DEMO"),
    timeframe: str = Query("1D"),
):
    """Fetch AI explanation for a specific signal."""
    provider = get_market_data_provider()
    chart = provider.get_chart_data(symbol=symbol, timeframe=timeframe)
    signals = signal_service.generate_signals(chart)

    sig = next((s for s in signals if s.id == signal_id), None)
    if not sig:
        raise HTTPException(status_code=404, detail="Signal not found")

    explanation = explanation_service.generate_explanation(sig, chart)
    return explanation
