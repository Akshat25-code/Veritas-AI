# Tattvya AI Deployment Guide

## 1. Local (UI + API)
```powershell
pip install -r requirements.txt
python -m streamlit run main.py        # UI :8501
uvicorn api.service:app --port 8000    # API :8000/docs
```

## 2. Docker (both services)
```powershell
docker build -t tattvya-ai:latest .
docker run -p 8000:8000 -p 8501:8501 -e GEMINI_API_KEY=$env:GEMINI_API_KEY tattvya-ai:latest
```

## 3. Cloud Run (API)
```powershell
./deploy_cloud_run.ps1 -ProjectId YOUR_GCP_PROJECT -ServiceName tattvya-ai-api -Region us-central1
```
Set `GEMINI_API_KEY` (and optionally `FIREBASE_PROJECT_ID`) as Cloud Run env vars.

## 4. Firebase (production BaaS)
1. Create Firebase project → enable Google Auth + Firestore.
2. Deploy rules: `firebase deploy --only firestore:rules` (uses `firestore.rules`).
3. Service account JSON → set `FIREBASE_CREDENTIALS_JSON` (or file path via `GOOGLE_APPLICATION_CREDENTIALS`) + `FIREBASE_PROJECT_ID`.
4. In UI sidebar → Production Firebase sign-in → paste Firebase ID token (from your web auth flow).
5. Without these vars, app uses local SQLite (`data/baas_local.db`) — zero-config fallback.

## 5. Cloudflare Pages / Firebase Hosting (frontend)
- Static hosting config in `firebase.json` (`public/`). Build/share pages there, then `firebase deploy --only hosting`.
- Or connect repo to Cloudflare Pages (free, 300+ edge cities). Point `/share/*` to public dossier pages.
- API must still run on Cloud Run (above); set frontend `API_URL` accordingly.

## 6. Observability
- `ENABLE_TRACING=1` for local span logs.
- `OTEL_EXPORTER_OTLP_ENDPOINT=https://your-collector/v1/traces` for OTLP export (needs `opentelemetry-exporter-otlp`).
