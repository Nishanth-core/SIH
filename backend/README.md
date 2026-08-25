# SIH AI Skill Intelligence Platform — Backend

Standalone FastAPI service for SIH 26101. The frontend is a separate app; this repo exposes a versioned API under `/api/v1`.

## Stage 1 (current)

FastAPI → SQLAlchemy async → Supabase PostgreSQL → pgvector (extension on the database)

- `GET /api/v1` — API root
- `GET /api/v1/` — process health
- `GET /api/v1/db` — database + pgvector check
- Swagger: http://127.0.0.1:8000/docs

## Setup (Windows)

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`:

1. Paste your Supabase connection string as `DATABASE_URL`.
2. Prefix it with `postgresql+asyncpg://` (not `postgresql://`).
3. URL-encode any special characters in the password.
4. Set a strong `JWT_SECRET`.

Example:

```
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@db.YOUR_PROJECT.supabase.co:5432/postgres
```

If you use the **Session pooler** (`:6543`), keep `statement_cache_size=0` (already set when the host is Supabase).

Do not commit `.env`.

## Enable pgvector

In Supabase: **Database → Extensions → vector → Enable**.

## Run

```powershell
uvicorn app.main:app --reload
```

Then:

- http://127.0.0.1:8000/api/v1
- http://127.0.0.1:8000/api/v1/
- http://127.0.0.1:8000/api/v1/db

`/api/v1/db` should return `"database": "connected"` and `"pgvector": true`.

## Tests

```powershell
pytest
```

## Stage 2 — Authentication (done)

Register returns `{ user, tokens }`. Refresh tokens are SHA-256 hashed in `refresh_tokens` and rotated on `/refresh`. Passwords are bcrypt hashes (direct `bcrypt` library; passlib currently breaks on bcrypt 5 / Python 3.14).

Swagger: http://127.0.0.1:8000/docs → **Authorize** → paste the access token.

## Stage 2 — Authentication

| Method | Path | Auth |
|---|---|---|
| POST | `/api/v1/auth/register` | No |
| POST | `/api/v1/auth/login` | No |
| POST | `/api/v1/auth/refresh` | Refresh token body |
| POST | `/api/v1/auth/logout` | Refresh token body |
| GET | `/api/v1/users/me` | Bearer access token |
| PATCH | `/api/v1/users/me` | Bearer access token |

Roles: `learner`, `trainer`, `admin`. Self-registration always creates a `learner`. Refresh tokens are stored hashed, rotated on use, and revoked on logout.

After `DATABASE_URL` is a real Supabase URI:

```powershell
alembic upgrade head
```

Then register:

```json
POST /api/v1/auth/register
{
  "name": "Arjun Sharma",
  "email": "arjun.sharma@example.com",
  "password": "password123",
  "designation": "Statistical Officer",
  "department": "NSO",
  "job_role": "Statistical Officer",
  "experience_years": 6
}
```

## Push to GitHub (Nishanth-core/SIH)

From the SIH folder (do not commit `.env`):

```powershell
cd C:\Users\Nishanth\Downloads\SIH
git init
git add backend Frontend
git reset backend/.env
git commit -m "Add FastAPI Stage 1-2 foundation and JWT auth."
git branch -M main
git remote add origin https://github.com/Nishanth-core/SIH.git
git push -u origin main
```

If the repo already exists locally:

```powershell
git add backend
git commit -m "Add JWT auth with refresh-token rotation."
git push
```

## Stage 3 — Competency / skill-gap engine (done)

Seeded Official Statistics framework (Statistical, Technical, Digital Governance, Behavioural) plus job-role targets.

| Method | Path |
|---|---|
| GET | `/api/v1/competencies` |
| GET | `/api/v1/competencies/framework` |
| POST | `/api/v1/competencies/assess` |
| GET | `/api/v1/competencies/me` |
| GET | `/api/v1/competencies/gaps` |
| GET | `/api/v1/roles` |
| GET | `/api/v1/roles/{id}` |

Levels are 0–5. Gap = max(0, target − current). Priority: ≥2 high, 1 medium, 0 none.

## Stage 4 — Course catalogue + learning history (done)

Demo catalogue only (iGOT / NSSTA-style records, not live listings). No Cohere/pgvector yet.

| Method | Path |
|---|---|
| GET | `/api/v1/courses` |
| GET | `/api/v1/courses/{id}` |
| POST | `/api/v1/courses/{id}/competencies` |
| POST | `/api/v1/enrollments` |
| GET | `/api/v1/enrollments/me` |
| PATCH | `/api/v1/enrollments/{id}` |

Seed: `python scripts/seed_courses.py` (also runs on API startup). Completing an enrollment sets progress to 100%.

## Next

Stage 5 — Recommendation engine (skill gaps → ranked courses).
