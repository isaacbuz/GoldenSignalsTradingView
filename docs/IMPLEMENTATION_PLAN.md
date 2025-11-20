# Implementation Plan: Demo → Production-Ready TradingView UI

## Overview
Transform the demo codebase into a production-ready, extensible TradingView-style charting platform with AI-driven technical analysis overlays.

## Current State Analysis

### Backend
- ✅ Basic FastAPI structure with routes
- ✅ Pydantic models for data contracts
- ❌ All logic in `fake_data.py` (needs service layer)
- ❌ Hardcoded demo data generation
- ❌ No configuration management
- ❌ Naive indicator calculations
- ❌ Simple explanation generation (hardcoded)
- ❌ No WebSocket support

### Frontend
- ✅ Next.js 14 App Router setup
- ✅ TradingView-style dark theme UI
- ✅ Chart rendering with lightweight-charts
- ❌ Visual instructions not fully integrated
- ❌ No WebSocket client
- ❌ No real-time updates
- ❌ Limited error handling

## Implementation Phases

### Phase 1: Backend Architecture & Configuration
**Goal**: Clean separation of concerns, configurable demo/production modes

1. **Configuration System**
   - Create `app/core/config.py` with Pydantic Settings
   - Environment variables: `DEMO_MODE`, `API_BASE`, `LLM_PROVIDER`, `LLM_API_KEY`, etc.
   - Support for database URLs, Redis URLs when not in demo mode

2. **Service Layer Structure**
   - `app/services/market_data.py` - Market data provider interface + demo implementation
   - `app/services/indicators.py` - Technical analysis calculations (RSI, MACD, EMA)
   - `app/services/signals.py` - Signal generation logic
   - `app/services/explanations.py` - LLM integration and visual instruction builder
   - Keep routes thin, delegate to services

### Phase 2: Enhanced Indicator & Signal Engine
**Goal**: Proper technical analysis calculations

1. **Indicator Calculations**
   - Implement proper EMA calculation (exponential moving average)
   - Implement RSI (Relative Strength Index) with configurable period
   - Implement MACD (Moving Average Convergence Divergence) with proper signal line
   - Support multiple timeframes

2. **Signal Generation**
   - Move signal logic to service
   - Use real indicator values for signal generation
   - Add more sophisticated signal detection (crossovers, divergences, etc.)

### Phase 3: AI Explanation & Visual Instructions
**Goal**: Rich, LLM-driven explanations with structured visual overlays

1. **LLM Abstraction**
   - Create `LLMClient` interface
   - Default stub implementation (deterministic responses)
   - Easy to swap in OpenAI/xAI/Anthropic via config

2. **Explanation Service**
   - Build rich prompts from chart context + signals + indicators
   - Parse LLM responses into structured `Explanation` + `VisualInstruction[]`
   - Support for zones, markers, indicator visibility toggles

### Phase 4: WebSocket Real-Time Updates
**Goal**: Live data streaming capability

1. **Backend WebSocket**
   - Add `/ws/stream` endpoint
   - Stream synthetic updates in demo mode
   - Support symbol/timeframe subscriptions
   - Graceful error handling

2. **Frontend WebSocket Client**
   - Create `lib/websocket.ts` module
   - Connect to WS, handle reconnection
   - Merge updates into React state
   - Fallback to HTTP polling if WS unavailable

### Phase 5: Frontend Visual Instructions Integration
**Goal**: Render AI-driven visual overlays on chart

1. **Zone Rendering**
   - Use lightweight-charts area series or custom overlays for support/resistance zones
   - Apply visual instructions from explanations

2. **Marker Highlighting**
   - Enhance active signal markers
   - Apply marker instructions from visual_instructions

3. **Indicator Visibility**
   - Toggle indicator lines based on visual_instructions
   - Smooth show/hide transitions

### Phase 6: Testing & Quality
**Goal**: Comprehensive test coverage and code quality

1. **Backend Tests**
   - Unit tests for indicator calculations
   - Unit tests for signal generation
   - API integration tests with TestClient
   - WebSocket connection tests

2. **Frontend Tests**
   - Component tests for SignalTable, AICommentary
   - Integration test for ChartGrid
   - WebSocket client tests

3. **Linting & Formatting**
   - Backend: `ruff` for linting + formatting
   - Frontend: ESLint (already configured)
   - Pre-commit hooks (optional)

### Phase 7: Documentation & DevOps
**Goal**: Production-ready deployment and developer experience

1. **Docker Compose**
   - FastAPI service
   - Next.js service
   - Postgres (optional, for future)
   - Redis (optional, for future)

2. **Documentation**
   - Architecture overview
   - Setup instructions
   - Environment variables reference
   - Integration guide for GoldenSignalsAI
   - API documentation

3. **CI/CD (Optional)**
   - GitHub Actions workflow for lint + test

## Key Design Decisions

1. **Demo vs Production Mode**
   - Use `DEMO_MODE=true` env var to toggle
   - Demo mode: synthetic data, stub LLM
   - Production mode: real data sources, real LLM

2. **Service Interfaces**
   - Abstract market data provider (easy to swap Alpaca/Finnhub/etc.)
   - Abstract LLM provider (easy to swap OpenAI/xAI/etc.)
   - Keep implementations pluggable

3. **Visual Instructions**
   - Structured format already defined in models
   - Frontend interprets and renders
   - LLM generates deterministic, parseable instructions

4. **Real-Time Strategy**
   - WebSocket primary, HTTP polling fallback
   - Incremental updates (don't reload entire chart)
   - State management in React hooks

## Success Criteria

- ✅ Clean, testable service layer
- ✅ Configurable demo/production modes
- ✅ Proper technical indicator calculations
- ✅ LLM-driven explanations with visual instructions
- ✅ Real-time updates via WebSocket
- ✅ Visual instructions rendered on chart
- ✅ Comprehensive tests
- ✅ Production-ready documentation
- ✅ Easy to integrate into GoldenSignalsAI ecosystem

