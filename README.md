# GoldenSignals TradingView-Style UI

A production-ready, end-to-end TradingView-style charting platform with AI-driven technical analysis overlays, designed to integrate seamlessly into the GoldenSignalsAI ecosystem.

## Features

- **TradingView-Style UI**: Dark theme, responsive layout with candlestick charts, indicators, and signal tables
- **AI Explanations**: LLM-driven explanations with structured visual instructions for chart overlays
- **Real-Time Updates**: WebSocket streaming with HTTP polling fallback
- **Technical Analysis**: Proper RSI, MACD, and EMA calculations
- **Signal Generation**: Automated trading signal detection with confidence scores
- **Visual Instructions**: AI-controlled chart overlays (zones, markers, indicator toggles)
- **Production-Ready**: Clean architecture, tests, linting, and Docker support

## Architecture

### Backend (FastAPI)

```
backend/
├── app/
│   ├── core/
│   │   └── config.py          # Configuration (Pydantic Settings)
│   ├── services/
│   │   ├── market_data.py     # Market data provider abstraction
│   │   ├── indicators.py       # Technical analysis calculations
│   │   ├── signals.py         # Signal generation logic
│   │   └── explanations.py    # LLM integration & visual instructions
│   ├── routes/
│   │   ├── chart.py           # Chart data endpoint
│   │   ├── signals.py         # Signals endpoint
│   │   ├── explanations.py     # AI explanations endpoint
│   │   └── websocket.py       # WebSocket streaming
│   ├── models.py              # Pydantic data models
│   └── main.py                # FastAPI app factory
├── tests/                      # Pytest test suite
└── requirements.txt
```

**Key Design Decisions:**

- **Service Layer**: Business logic separated from routes for testability
- **Provider Pattern**: Market data and LLM providers are pluggable interfaces
- **Demo Mode**: Toggle between synthetic data and real data sources via `DEMO_MODE` env var
- **Type Safety**: Strong typing with Pydantic models throughout

### Frontend (Next.js 14)

```
frontend/
├── app/
│   ├── page.tsx               # Main dashboard page
│   ├── layout.tsx             # Root layout
│   └── globals.css            # Global styles
├── components/
│   ├── ChartGrid.tsx          # Main grid layout
│   ├── CandleChart.tsx        # TradingView-style chart (lightweight-charts)
│   ├── AICommentary.tsx       # AI explanation panel
│   ├── SignalTable.tsx        # Signals list
│   └── IndicatorsStack.tsx    # RSI/MACD summary
├── lib/
│   ├── api.ts                 # HTTP API client
│   ├── websocket.ts           # WebSocket client with polling fallback
│   └── types.ts               # TypeScript types
└── tests/                     # Vitest test suite
```

**Key Features:**

- **Visual Instructions**: Chart renders AI-driven zones, markers, and indicator toggles
- **Real-Time**: WebSocket client with automatic fallback to HTTP polling
- **Type Safety**: Full TypeScript coverage

## Quickstart

### Option 1: Docker Compose (Recommended)

```bash
# Start all services
docker compose up

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
```

### Option 2: Local Development

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

Open http://localhost:3000

## Configuration

### Environment Variables

#### Backend

Create `backend/.env`:

```env
# Application
DEMO_MODE=true                    # Use synthetic data (false for production)
DEBUG=false

# API
API_BASE_URL=http://localhost:8000
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# LLM Configuration
LLM_PROVIDER=stub                 # Options: stub, openai, xai, anthropic
LLM_API_KEY=                      # Required for non-stub providers
LLM_MODEL=gpt-4

# Market Data (for production)
MARKET_DATA_PROVIDER=demo         # Options: demo, alpaca, finnhub, polygon
MARKET_DATA_API_KEY=

# WebSocket
WS_ENABLED=true
WS_UPDATE_INTERVAL_SECONDS=2.0

# Database (for production)
DATABASE_URL=
REDIS_URL=
```

#### Frontend

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE=http://localhost:8000/api
```

## Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Linting & Formatting

### Backend

```bash
cd backend

# Lint
ruff check .

# Format
ruff format .
```

### Frontend

```bash
cd frontend

# Lint
npm run lint
```

## API Endpoints

### REST API

- `GET /health` - Health check
- `GET /api/chart-data?symbol=DEMO&timeframe=1D` - Get chart data
- `GET /api/signals?symbol=DEMO&timeframe=1D` - Get trading signals
- `GET /api/explanations/{signal_id}?symbol=DEMO&timeframe=1D` - Get AI explanation

### WebSocket

- `WS /api/ws/stream?symbol=DEMO&timeframe=1D` - Real-time updates

## Integration with GoldenSignalsAI

### 1. Replace Market Data Provider

Implement a custom provider in `backend/app/services/market_data.py`:

```python
class GoldenSignalsMarketDataProvider:
    def get_chart_data(self, symbol: str, timeframe: str, ...) -> ChartData:
        # Fetch from your Redis/Postgres
        # Use your existing TA engine
        ...
```

Update `get_market_data_provider()` to return your provider when `DEMO_MODE=false`.

### 2. Replace LLM Provider

Implement a custom LLM client in `backend/app/services/explanations.py`:

```python
class GoldenSignalsLLMClient:
    def generate_explanation(self, signal, chart, context):
        # Use your LLM service
        ...
```

Set `LLM_PROVIDER` env var to use your implementation.

### 3. Connect to Your Database

Update `backend/app/core/config.py` to read from your environment:

```python
DATABASE_URL=postgresql://user:pass@host/db
REDIS_URL=redis://host:6379
```

Then update services to use these connections instead of demo data.

### 4. Deploy

- **Backend**: Deploy FastAPI app (e.g., using Gunicorn + Uvicorn workers)
- **Frontend**: Build and deploy Next.js app (`npm run build` → `npm start`)

## Development

### Project Structure

- `docs/IMPLEMENTATION_PLAN.md` - Detailed implementation plan
- `backend/tests/` - Backend test suite
- `frontend/tests/` - Frontend test suite

### Adding New Indicators

1. Add calculation in `backend/app/services/indicators.py`
2. Add to `ChartData` model in `backend/app/models.py`
3. Update `compute_indicators_from_candles()` to include new indicator
4. Render in `frontend/components/CandleChart.tsx`

### Adding New Signal Types

1. Update `Signal` model in `backend/app/models.py`
2. Add detection logic in `backend/app/services/signals.py`
3. Update frontend `SignalTable` component to display new type

## License

[Your License Here]

## Contributing

[Your Contributing Guidelines Here]
