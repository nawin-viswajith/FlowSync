# FlowSync

FlowSync is a standalone health and fitness app built from the vision in `plan.md` and refined into a practical MVP.

## What It Does

- Tracks posture and hydration reset blocks during office hours
- Logs meals with text, weight, and an optional image
- Stores biometric snapshots like weight and body-fat trends
- Tracks daily routines for mobility, recovery, and grooming
- Generates a grounded AI coach brief using local history stored in ChromaDB
- Falls back from Gemini to Groq to a deterministic local heuristic path

## Stack

- Backend: FastAPI + SQLAlchemy + SQLite + ChromaDB
- Frontend: Vite + React + TypeScript
- AI: Gemini first, Groq fallback, local heuristic fallback

## Docs

- Brainstorm: `docs/brainstorm.md`
- PRD: `docs/PRD.md`

## Run The Backend

```powershell
cd E:\Flowsync\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

By default, FlowSync stores runtime data in `%LOCALAPPDATA%\FlowSync` on Windows. Set `FLOWSYNC_DATA_DIR` in `.env` if you want a different location.

## Run The Frontend

```powershell
cd E:\Flowsync\frontend
npm install
npm run dev
```

The frontend expects the API at `http://localhost:8000` by default.

To change it, set `VITE_API_BASE` before running the frontend.

## Environment Variables

Backend values live in `backend/.env.example`.

Important keys:

- `FLOWSYNC_DATA_DIR`
- `GEMINI_API_KEY`
- `GROQ_API_KEY`
- `GEMINI_MODEL`
- `GROQ_MODEL`
- `CORS_ORIGINS`

## Notes

- The app is intentionally local-first and single-user.
- Meal estimates use the user-provided weight as truth.
- AI output is framed as coaching support, not medical advice.
- Runtime data includes SQLite, ChromaDB, and uploaded photos.
