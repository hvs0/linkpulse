# LinkPulse

A small fullstack URL shortener. It has a FastAPI backend with Postgres, a React and TypeScript frontend, and Docker Compose for running the whole stack.

## Features

- Create a short link from any `http` or `https` URL.
- Redirects are counted in the database, using an atomic counter.
- Recent links and their click counts are shown in the dashboard.
- Health endpoint for container and load-balancer probes.

## Architecture

```
browser ──> frontend (nginx :8080) ──/api, /s──> backend (uvicorn :8000) ──> postgres
```

- `backend/app/links.py` holds the routes. Short codes are random base62 values from `secrets`.
- `backend/app/models.py` defines the `links` table with a unique index on `code`.
- The redirect route runs a single `UPDATE ... SET clicks = clicks + 1`, so concurrent clicks are not lost.
- nginx serves the built frontend and proxies `/api` and `/s` to the backend.

## Live demo

- App: https://linkpulse-web-jrb3.onrender.com
- API docs: https://linkpulse-udrk.onrender.com/docs
- Health: https://linkpulse-udrk.onrender.com/api/health

The API runs on Render's free web plan with Neon Postgres. Free instances spin down after inactivity, so the first request can take about 50 seconds.

## Run it locally

```bash
docker compose up --build
```

Open http://localhost:8080.

## Run the tests

```bash
cd backend
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest -q
```

The backend tests use SQLite, so no database server is needed.

## Frontend

```bash
cd frontend
npm ci
npm run dev      # Vite dev server on :5173, proxies /api and /s to :8000
npm run build    # type-checks and produces dist/
```

## API

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/links` | Body `{"url": "https://..."}`. Returns 201 with the short link. |
| GET | `/api/links?limit=20` | Recent links, newest first. |
| GET | `/api/links/{code}` | One link with its click count. |
| GET | `/s/{code}` | Counts a click and returns a 307 redirect. |
| GET | `/api/health` | Liveness probe. |

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./linkpulse.db` | SQLAlchemy URL. Use Postgres in containers. |
| `BASE_URL` | `http://localhost:8000` | Public base used when building short URLs. |
| `POSTGRES_PASSWORD` | `linkpulse-dev` | Compose only. Override it outside local development. |

## Design notes

- The schema is created on startup with `create_all`. A production deployment should use Alembic migrations.
- The redirect is a 307 so browsers do not cache it, and every click reaches the server.
- The backend container runs as a non-root user and has a health check.
