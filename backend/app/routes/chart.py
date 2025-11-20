from fastapi import APIRouter, Query

from ..models import ChartData
from ..services.market_data import get_market_data_provider

router = APIRouter(tags=["chart"])


@router.get("/chart-data", response_model=ChartData)
async def get_chart_data(
    symbol: str = Query("DEMO"),
    timeframe: str = Query("1D"),
):
    """Fetch chart data for a symbol and timeframe."""
    provider = get_market_data_provider()
    chart = provider.get_chart_data(symbol=symbol, timeframe=timeframe)
    return chart
