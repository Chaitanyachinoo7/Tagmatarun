# FastAPI + Streamlit Video Proxy Demo

This repo contains:

- FastAPI backend: JWT auth, SQLite user store, optional Redis/SQLite cache, HTTP Range streaming for local files and remote URLs, Prometheus metrics, optional OpenAI-based recommendations.
- Streamlit UI: login, choose local media or remote URL, play in-page.

## Quickstart (local)

1) Create a virtualenv and install deps:

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS/WSL
source .venv/Scripts/activate  # Git Bash on Windows
python -m pip install -r requirements.txt
```

If PowerShell gives you `pip`/venv issues on Windows, use Git Bash or WSL and run:

```bash
bash scripts/bootstrap_gitbash.sh
```

Or in Windows PowerShell (runs inside WSL):

```powershell
wsl -d Ubuntu -- bash -lc 'bash /mnt/c/Users/Chimappa/movie_faster/scripts/bootstrap_wsl.sh'
```

2) Create a `media/` folder and put a few `.mp4` files inside (optional):

```bash
mkdir -p media
```

3) Run the API:

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

4) Run Streamlit:

```bash
streamlit run streamlit_app/app.py --server.port 8501
```

Open Streamlit at `http://localhost:8501`.

## Environment variables

- `JWT_SECRET` (recommended): signing secret.
- `JWT_EXPIRES_MINUTES` (default: 1440)
- `DATABASE_URL` (default: `sqlite+aiosqlite:///./data/app.sqlite3`)
- `CACHE_BACKEND` (default: `sqlite`, options: `sqlite`, `redis`, `none`)
- `REDIS_URL` (required if `CACHE_BACKEND=redis`)
- `MEDIA_DIR` (default: `./media`)
- `API_BASE_URL` (Streamlit; default: `http://localhost:8000`)

Optional AI:

- `OPENAI_API_KEY` (optional)
- `OPENAI_MODEL` (default: `gpt-4o-mini`)

## Docker

```bash
docker compose up --build
```

API: `http://localhost:8000`  |  Streamlit: `http://localhost:8501`

## Notes

- Remote URL streaming is implemented as a proxy and includes basic SSRF protections (blocks localhost/private IPs). You should still add an allowlist in production.
