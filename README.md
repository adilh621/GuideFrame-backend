# Guideframe Backend

FastAPI backend for the Guideframe application.

## Setup

### 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:
- `SUPABASE_URL` — your Supabase project URL
- `SUPABASE_SERVICE_ROLE_KEY` — your Supabase service role key (not the anon key)
- `ANTHROPIC_API_KEY` — your Anthropic API key
- `ENVIRONMENT` — `development` or `production`
- `FRONTEND_URL` — URL of the frontend (for CORS)

### 4. Run the development server

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

Interactive docs: `http://localhost:8000/docs`

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | API status |
| GET | `/health` | Health check with Supabase connectivity |
| POST | `/api/v1/demos/create` | Create a demo job |
| GET | `/api/v1/demos/{job_id}` | Get demo job status |
| GET | `/api/v1/demos/{job_id}/steps` | Get demo job steps |
