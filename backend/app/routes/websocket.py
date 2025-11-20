"""WebSocket endpoint for real-time updates."""
import asyncio
import json
from datetime import datetime
from typing import Dict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from fastapi.websockets import WebSocketState

from ..core.config import settings
from ..models import ChartData, Signal
from ..services.market_data import get_market_data_provider
from ..services.signals import signal_service

router = APIRouter(tags=["websocket"])


class ConnectionManager:
    """Manages WebSocket connections."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, connection_id: str):
        """Accept a WebSocket connection."""
        await websocket.accept()
        self.active_connections[connection_id] = websocket

    def disconnect(self, connection_id: str):
        """Remove a WebSocket connection."""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]

    async def send_personal_message(self, message: dict, connection_id: str):
        """Send a message to a specific connection."""
        if connection_id in self.active_connections:
            websocket = self.active_connections[connection_id]
            if websocket.client_state == WebSocketState.CONNECTED:
                try:
                    await websocket.send_json(message)
                except Exception:
                    self.disconnect(connection_id)


manager = ConnectionManager()


@router.websocket("/ws/stream")
async def websocket_stream(
    websocket: WebSocket,
    symbol: str = Query("DEMO"),
    timeframe: str = Query("1D"),
):
    """
    WebSocket endpoint for streaming real-time chart updates.

    In demo mode, streams synthetic updates. In production, would stream
    real market data updates.
    """
    connection_id = f"{symbol}_{timeframe}_{datetime.utcnow().timestamp()}"
    await manager.connect(websocket, connection_id)

    try:
        # Send initial data
        provider = get_market_data_provider()
        chart = provider.get_chart_data(symbol=symbol, timeframe=timeframe)
        signals = signal_service.generate_signals(chart)

        await websocket.send_json({
            "type": "initial",
            "chart": chart.model_dump(),
            "signals": [s.model_dump() for s in signals],
        })

        # Stream updates
        update_interval = settings.WS_UPDATE_INTERVAL_SECONDS
        last_candle_time = chart.candles[-1].time if chart.candles else datetime.utcnow()

        while True:
            await asyncio.sleep(update_interval)

            if not settings.DEMO_MODE:
                # In production, fetch real updates
                # For now, just send heartbeat
                await websocket.send_json({"type": "heartbeat", "timestamp": datetime.utcnow().isoformat()})
                continue

            # Demo mode: generate incremental updates
            from datetime import timedelta
            from ..models import Candle

            if not chart.candles:
                await asyncio.sleep(update_interval)
                continue

            # Simulate a new candle
            last_price = chart.candles[-1].close
            new_time = last_candle_time + timedelta(days=1)
            new_price = last_price + (hash(str(new_time)) % 7 - 3) * 0.1

            new_candle_obj = Candle(
                time=new_time,
                open=last_price,
                high=max(last_price, new_price) + 0.2,
                low=min(last_price, new_price) - 0.2,
                close=new_price,
                volume=1000,
            )

            # Update chart with new candle (create new chart instance to avoid mutation issues)
            updated_candles = chart.candles + [new_candle_obj]

            # Recompute indicators (simplified - in production would be incremental)
            from ..services.indicators import compute_indicators_from_candles
            ema20, ema50, rsi, macd = compute_indicators_from_candles(updated_candles)

            # Create updated chart for signal generation
            updated_chart = ChartData(
                symbol=chart.symbol,
                timeframe=chart.timeframe,
                candles=updated_candles,
                ema20=ema20,
                ema50=ema50,
                rsi=rsi,
                macd=macd,
                zones=chart.zones,
            )

            # Check for new signals
            updated_signals = signal_service.generate_signals(updated_chart)
            new_signals = [s for s in updated_signals if s.time > last_candle_time]

            await websocket.send_json({
                "type": "update",
                "candle": new_candle_obj.model_dump(),
                "indicators": {
                    "rsi": rsi[-1].value if rsi else None,
                    "macd": macd[-1].model_dump() if macd else None,
                },
                "new_signals": [s.model_dump() for s in new_signals],
            })

            last_candle_time = new_time
            # Update chart reference for next iteration
            chart = updated_chart

    except WebSocketDisconnect:
        manager.disconnect(connection_id)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.exception("WebSocket error", exc_info=e)
        manager.disconnect(connection_id)

