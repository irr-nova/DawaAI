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

Install the Tesseract OCR system executable separately and make it available on `PATH` (the Render Docker image installs it for you). The local OCR language defaults to English; set `DAWAAI_OCR_LANGUAGE` to an installed Tesseract language code if needed.

Frontend (Node.js):

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API docs are at http://localhost:8000/docs. Local SQLite data is stored at `backend/data/dawaai_demo.sqlite3`; set `DAWAAI_DB_PATH` to change the location. Copy `frontend/.env.example` to `.env` only if the API URL differs.

## Demo flow

1. Use **Start synthetic demo** or upload a JPG/PNG image.
2. Image uploads are preprocessed with OpenCV and read with local Tesseract OCR. OCR text is unverified and is never treated as approved medication data.
3. In the professional review screen, inspect the original image and OCR text, enter or correct structured medicine fields, and confirm each medicine against the source. Unknown fields remain blank; only the simulated professional can approve.
4. Approve a reviewed prescription to see the text-free visual patient plan; switch modes, select spoken language, and use browser speech synthesis.
5. Configure and acknowledge reminders, then review the caregiver adherence summary.

## Honest limitations

- SQLite is local persistence; Supabase is not configured.
- Local Tesseract OCR is best-effort and supports printed text better than handwriting. It only transcribes; it does not automatically determine medicine fields. Gemini is not configured, so structured fields are entered/confirmed by the simulated professional.
- OCR confidence and recognition quality vary with image quality and handwriting. Every field must be checked against the source image; unclear details must stay unresolved.
- Reviewer access is a demo-only switch, not healthcare credential verification.
- Browser speech synthesis is used; audio files are not generated.
- Reminder occurrences are persisted locally. There is no background push delivery; the caregiver interface is an in-app demonstration.
- The accessibility recommender is deterministic prototype logic, not a trained Adaption model or clinically validated recommendation.
- Never use synthetic demo data as patient instructions. Medication details must be professionally reviewed. No medical advice is provided.

## Render deployment

This repo includes a Dockerfile and render.yaml for a free Render web service. Push this branch, connect the GitHub repository in Render, and create a Blueprint from render.yaml. The service uses local /tmp storage for a demonstration only; free Render filesystems are ephemeral, so uploaded images and SQLite records are lost on restarts, redeploys, or spin-down. Do not store real patient data. Free web services may spin down after idle time.
