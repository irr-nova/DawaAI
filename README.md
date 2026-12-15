# DawaAI Demo Backup

Local-first prototype for Unscripted 2026. This is a separate backup branch, not a replacement for team work.

## Run locally

Backend (Python 3.10+), from the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

Frontend (Node.js):

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API docs are at http://localhost:8000/docs. Local SQLite data is stored at `backend/data/dawaai_demo.sqlite3`; set `DAWAAI_DB_PATH` to change the location. Copy `frontend/.env.example` to `.env` only if the API URL differs.

## Demo flow

1. Use **Start synthetic demo** or upload an image.
2. For image uploads, no OCR is configured in the local fallback; the image remains pending and no medicine is fabricated.
3. Synthetic demo data is clearly labelled. The review interface uses a simulated reviewer header, not real authentication.
4. Approve the synthetic sample to see the visual-only patient plan; switch modes, select spoken language, and use browser speech synthesis.
5. Configure/acknowledge reminders and review the caregiver adherence summary.

## Honest limitations

- SQLite is local persistence; Supabase is not configured.
- OCR and Gemini extraction are unavailable unless separately configured; uploads remain pending review.
- Reviewer access is a demo-only switch, not healthcare credential verification.
- Browser speech synthesis is used; audio files are not generated.
- Reminder occurrences are persisted locally. There is no background push delivery; the caregiver interface is an in-app demonstration.
- The accessibility recommender is deterministic prototype logic, not a trained Adaption model or clinically validated recommendation.
- Never use synthetic demo data as patient instructions. Medication details must be professionally reviewed. No medical advice is provided.

## Render deployment

This repo includes a Dockerfile and render.yaml for a free Render web service. Push this branch, connect the GitHub repository in Render, and create a Blueprint from render.yaml. The service uses local /tmp storage for a demonstration only; free Render filesystems are ephemeral, so uploaded images and SQLite records are lost on restarts, redeploys, or spin-down. Do not store real patient data. Free web services may spin down after idle time.
