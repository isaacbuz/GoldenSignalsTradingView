# Changelog

All notable changes to this project will be documented in this file.

## [0.2.0] - 2024-01-XX

### Added
- Production-ready architecture with service layer separation
- Configuration system using Pydantic Settings with DEMO_MODE toggle
- Proper technical indicator calculations (RSI, MACD, EMA)
- LLM abstraction layer for pluggable AI providers
- WebSocket endpoint for real-time updates
- Frontend WebSocket client with HTTP polling fallback
- Visual instructions rendering (zones, markers, indicator toggles)
- Comprehensive test suite (pytest for backend, Vitest for frontend)
- Linting and formatting configurations (ruff, ESLint)
- Docker Compose setup for easy development
- CI/CD workflow with GitHub Actions
- Makefile for common development tasks
- Comprehensive README with architecture and integration guide

### Changed
- Refactored backend from demo code to production-ready service architecture
- Enhanced frontend to support AI-driven visual instructions
- Improved chart rendering with zone overlays
- Updated all routes to use service layer

### Fixed
- Proper indicator calculations (replaced naive approximations)
- Type safety improvements throughout codebase
- WebSocket connection handling and error recovery

## [0.1.0] - Initial Demo

### Added
- Basic FastAPI backend with demo endpoints
- Next.js 14 frontend with TradingView-style UI
- Synthetic data generation
- Basic signal and explanation endpoints

