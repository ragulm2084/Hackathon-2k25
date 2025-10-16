# Shop Floor Safety Monitoring - Backend

## Quick start

- Python 3.13+
- Optional: set env vars in `.env`

Install deps:

```bash
python3 -m pip install --user -r backend/requirements.txt
```

Run API:

```bash
python3 -m uvicorn app.main:app --reload --port 8000 --app-dir backend
```

Health check: `GET http://localhost:8000/healthz`

Auth:
- Seed admin: email `admin@example.com`, password `admin123` (override via env)
- `POST /api/login` -> Bearer token
- Use `Authorization: Bearer <token>` for protected routes

Streaming:
- `GET /api/live_monitor` webcam 0
- `GET /api/live_monitor?camera_id=<id>` for saved IP camera

WebSocket alerts:
- `ws://localhost:8000/ws/alerts?token=<JWT>`

