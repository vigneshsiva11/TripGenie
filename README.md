# TripGenie — Multi-Agent Travel Planner & Real-Time Trip Manager

## Overview
TripGenie is a multi-agent travel concierge demonstrating Coordinator/Planner/Monitor/Notifier agents. This repo contains a FastAPI server and mock provider tools. Replace mocks with real provider APIs for production.

## Quickstart (local with VS Code)

1. Clone:
   ```bash
   git clone https://github.com/<your-org>/tripgenie.git
   cd tripgenie
   ```

2. Create virtual environment & install:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and fill keys:
   ```bash
   cp .env.example .env
   # Edit .env -> add keys for GOOGLE_API_KEY, AMADEUS_API_KEY, TWILIO, SMTP, etc.
   ```

4. Run locally:
   ```bash
   ./run_local.sh
   # or
   uvicorn app.main:app --reload
   ```

5. Basic endpoint examples:
   - Create session:
     ```bash
     curl -X POST "http://localhost:8000/session/create?user_id=vignesh"
     ```
   - Plan trip:
     ```bash
     curl -X POST "http://localhost:8000/plan" -H "Content-Type: application/json" -d '{"user_id":"vignesh","origin":"BLR","destination":"GOA","depart_date":"2025-12-10","days":3}'
     ```
   - Start monitor:
     ```bash
     curl -X POST "http://localhost:8000/monitor/start?session_id=SS-xxxx"
     ```

## Manual setup steps
1. Decide mock vs live mode — mocks work out-of-the-box.
2. Add API keys to `.env` if using live providers.
3. Replace mock tools in `app/tools.py` with provider API calls and normalize responses.
4. Do not commit `.env` — use secrets in deployment.
5. Deploy with Docker if desired.

## Tests
Run tests:
```bash
pytest -q
```

## Licence / Notes
- This repo uses mock data by default. For production, ensure you comply with provider terms and do not log PII.
