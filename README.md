# Smart Support & Lead Triage Hub

A full-stack application for collecting customer inquiries, classifying them with an LLM, persisting them in a database, and managing their status from a dashboard.

## Features
- Customer form: name, email, phone, message.
- FastAPI REST API.
- Gemini API integration with strict JSON parsing and validation.
- Safe fallback if the LLM is unavailable, times out, or returns invalid data:
  - category: `Needs Manual Review`
  - urgency: `Medium`
- Database persistence using SQLAlchemy. SQLite works locally; PostgreSQL/Supabase can be used in deployment.
- Dashboard with category, urgency, summary, suggested reply, status updates, and filters.
- No login wall (as required by the assignment).

## Tech stack
- Frontend: React + Vite
- Backend: Python + FastAPI
- ORM/database: SQLAlchemy + SQLite by default (PostgreSQL supported)
- LLM: Google Gemini REST API
- Frontend hosting: Vercel
- Backend hosting: Render

## Project structure
```text
smart-support-lead-triage-hub/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── services/
│   │       ├── __init__.py
│   │       └── triage.py
│   ├── requirements.txt
│   ├── render.yaml
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── .gitignore
└── README.md
```

## Run locally

### 1. Backend
Use Python 3.10+.

```bash
cd backend
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Copy `backend/.env.example` to `backend/.env`. Add your Gemini API key if available. The app still works without a key; inquiries are saved with the required fallback classification.

Start the API:
```bash
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

### 2. Frontend
Open a second terminal:
```bash
cd frontend
npm install
```

Copy `frontend/.env.example` to `frontend/.env` (default API URL is already localhost).

Start:
```bash
npm run dev
```

Open the URL printed by Vite (normally http://localhost:5173).

## Test the required fallback
1. Leave `GEMINI_API_KEY` blank in `backend/.env`, or set `LLM_FORCE_FALLBACK=true`.
2. Submit an inquiry through the form.
3. Confirm it appears in the dashboard with category `Needs Manual Review` and urgency `Medium`.
4. Refresh the page. The inquiry should still be present because it is stored in the database.

Set `LLM_FORCE_FALLBACK=false` and configure a valid Gemini key to test live AI classification.

## API endpoints
- `GET /api/health` — health check
- `POST /api/inquiries` — create inquiry and run AI triage
- `GET /api/inquiries` — list inquiries; optional `status` and `category` filters
- `PATCH /api/inquiries/{inquiry_id}/status` — update status

## Database configuration
- Default: SQLite file `backend/inquiries.db`.
- For Supabase/PostgreSQL, set `DATABASE_URL` to your PostgreSQL connection string in the backend environment. For SQLAlchemy, use a URL such as `postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME`.

## Deploy

### Backend on Render
1. Push the repository to GitHub.
2. In Render, create a new **Web Service** connected to the repository.
3. Set Root Directory to `backend`.
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Add environment variables:
   - `DATABASE_URL` (use a managed PostgreSQL database for production)
   - `GEMINI_API_KEY`
   - `GEMINI_MODEL` (default `gemini-2.0-flash`)
   - `FRONTEND_ORIGIN` (your deployed Vercel URL)
   - `LLM_FORCE_FALLBACK=false`

### Frontend on Vercel
1. Import the GitHub repository into Vercel.
2. Set Root Directory to `frontend`.
3. Framework preset: Vite.
4. Add `VITE_API_BASE_URL` with your Render backend URL, without a trailing slash.
5. Deploy.

Update the backend `FRONTEND_ORIGIN` to the Vercel URL and redeploy the backend.

> Never commit `.env` files or real API keys. The included `.env.example` files contain placeholders only.

## Important before submission
- Test the deployed URL in an incognito window.
- Test successful AI classification with a valid key.
- Test fallback by temporarily forcing fallback.
- Confirm refresh persistence and status updates.
- Record a 2-minute video: 60 seconds live demo + 60 seconds bug/fix explanation.
- Add your own actual bug/fix story to the video; do not claim a bug you did not encounter.
