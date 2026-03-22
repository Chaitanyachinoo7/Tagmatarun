# Movie Faster (FastAPI + Streamlit) — Codebase & Workflow Guide

## What this repo is

This repository is a small full-stack app for:

- User authentication (JWT)
- A SQLite-backed user store
- Local file video streaming with HTTP `Range` request support
- Remote URL video proxy streaming with an SSRF guard
- Optional “AI recommendations” endpoint (OpenAI) with caching
- A Streamlit UI that drives the backend
- Deployment scaffolding (Docker, docker-compose, Kubernetes, GitHub Actions, GitOps, Terraform stubs)

If you are on Windows, the recommended developer experience is **WSL (Ubuntu)**.

## Directory layout

- `api/` — FastAPI backend
  - `main.py` — app entrypoint and router registration
  - `core/` — configuration + security utilities
  - `routes/` — HTTP endpoints
  - `utils/` — Range parsing and SSRF protection
  - `db.py` — SQLite initialization and connection
  - `cache.py` — caching (SQLite table or Redis)
- `streamlit_app/` — Streamlit frontend
- `tests/` — unit/integration tests
- `scripts/` — bootstrap scripts for Git Bash and WSL
- `data/` — runtime data directory (SQLite file)
- `media/` — place local media files here (default)
- `Dockerfile.api`, `Dockerfile.streamlit`, `docker-compose.yml` — containerization
- `k8s/` — Kubernetes manifests
- `gitops/` — Argo CD + Flux examples
- `infra/terraform/` — AWS/GCP/Azure Terraform stubs
- `.github/workflows/ci.yml` — CI pipeline

## Architecture overview

### Backend (FastAPI)

- The app is created in `api/main.py` and mounts routers from `api/routes/*`.
- On startup, the backend initializes SQLite tables (`users`, `cache`) and exposes Prometheus metrics.

### Frontend (Streamlit)

- `streamlit_app/app.py` is the UI entrypoint.
- The UI:
  - registers/logs in via the API
  - lists local media from the API
  - plays local/remote video streams
  - calls the recommendations endpoint (if configured)

## Key runtime configuration

Configuration is loaded from environment variables (and `.env` if present), defined in `api/core/config.py`.

Important settings:

- `JWT_SECRET` — JWT signing secret (change this for non-dev)
- `JWT_ALGORITHM` — default `HS256`
- `JWT_EXPIRES_MINUTES` — default `1440`
- `DATABASE_URL` — default `sqlite+aiosqlite:///./data/app.sqlite3`
- `CACHE_BACKEND` — `sqlite` (default) or `redis`
- `REDIS_URL` — required if `CACHE_BACKEND=redis`
- `MEDIA_DIR` — default `./media`
- `OPENAI_API_KEY` — optional; if missing, `/recommend` returns `503`
- `OPENAI_MODEL` — default `gpt-4o-mini`

## API endpoints (what exists)

### Health

- `GET /health` — basic health check

### Auth

- `POST /auth/register` — create user and return JWT
- `POST /auth/login` — verify password and return JWT

Authentication is accepted either as:

- `Authorization: Bearer <token>`
- or `?token=<token>` query param (used by Streamlit for video URLs)

### Media listing

- `GET /media/list` — lists files in `MEDIA_DIR` (requires auth)

### Streaming

- `GET /stream/local?path=<relative-or-absolute>` — streams a local file
  - supports `Range` requests
  - blocks path traversal
  - requires auth
- `GET /stream/remote?url=<http(s) URL>` — proxies a remote video URL
  - forwards `Range` to upstream
  - blocks localhost/private IP targets (SSRF guard)
  - requires auth

### AI recommendations (optional)

- `POST /recommend` — returns a JSON list of recommended movies
  - requires auth
  - caches results (default 1 hour)
  - uses OpenAI Chat Completions API when `OPENAI_API_KEY` is set

## Security notes

- Remote streaming is protected by an SSRF guard that blocks private network targets.
- Local streaming rejects path traversal attempts.
- JWT secret defaults are for development only.

Password hashing uses `passlib` with `pbkdf2_sha256` (stable across environments and avoids bcrypt length/compat issues).

## Recommended workflow (WSL)

### 1) Bootstrap environment

From WSL Ubuntu:

```bash
cd /mnt/c/Users/Chimappa/movie_faster
bash scripts/bootstrap_wsl.sh
```

This creates a venv at `~/.venvs/movie_faster` and installs dependencies in a way that avoids common Windows/PowerShell pip issues.

### 2) Run the backend

```bash
cd /mnt/c/Users/Chimappa/movie_faster
source ~/.venvs/movie_faster/bin/activate
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### 3) Run the frontend

```bash
cd /mnt/c/Users/Chimappa/movie_faster
source ~/.venvs/movie_faster/bin/activate
streamlit run streamlit_app/app.py --server.port 8501
```

## Alternative workflow (Git Bash on Windows)

If you prefer Git Bash:

```bash
cd /c/Users/Chimappa/movie_faster
bash scripts/bootstrap_gitbash.sh
```

This creates `.venv/` under the repo and installs dependencies there.

## Testing

Run tests in WSL:

```bash
cd /mnt/c/Users/Chimappa/movie_faster
source ~/.venvs/movie_faster/bin/activate
PYTHONPATH=$PWD pytest -q tests/test_range.py
PYTHONPATH=$PWD pytest -q tests/test_auth.py
```

Notes:

- `tests/test_auth.py` uses `httpx.ASGITransport` to test FastAPI in-process.
- `tests/test_range.py` validates HTTP Range parsing behavior.
- Running `pytest` without specifying files may result in “collected 0 items” depending on environment; prefer explicit test file paths.

## Data and media

- SQLite DB file defaults to `./data/app.sqlite3`.
- Place videos under `./media/` (default) so `/media/list` can show them.

## Docker (local)

`docker-compose.yml` defines two services: `api` and `streamlit`.

Typical use:

```bash
docker compose up --build
```

## Kubernetes + GitOps

- `k8s/` contains example deployments/services.
- `gitops/argocd/application.yaml` and `gitops/flux/kustomization.yaml` show how to point GitOps tools at the same manifests.

Important: the K8s manifests currently use `emptyDir` volumes (ephemeral). For real usage, swap in a PersistentVolume/PVC.

## Terraform

`infra/terraform/*` are provider stubs meant as starting points. They are not a complete infrastructure module.

## CI (GitHub Actions)

`.github/workflows/ci.yml` runs tests and builds both Docker images.

## Troubleshooting

### Pip/venv issues on Windows

If `pip` disappears or installs are inconsistent in PowerShell, use WSL and the bootstrap script (`scripts/bootstrap_wsl.sh`).

### `/recommend` returns 503

Set `OPENAI_API_KEY` (and optionally `OPENAI_MODEL`) in your environment or `.env` file.

