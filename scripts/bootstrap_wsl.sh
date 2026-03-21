set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

if [ ! -f "$REPO_ROOT/requirements.txt" ]; then
  echo "requirements.txt not found under $REPO_ROOT"
  exit 1
fi

VENV_DIR="$HOME/.venvs/movie_faster"
mkdir -p "$(dirname "$VENV_DIR")"

rm -rf "$VENV_DIR"

python3 -m venv --without-pip "$VENV_DIR"

source "$VENV_DIR/bin/activate"
export PIP_DISABLE_PIP_VERSION_CHECK=1
export PIP_PROGRESS_BAR=on
SITE_PACKAGES_PATH="$($VENV_DIR/bin/python -c 'import site; print(site.getsitepackages()[0])')"

/usr/bin/python3 -m pip install --break-system-packages --target "$SITE_PACKAGES_PATH" pip==26.0.1 -v

python -m pip install \
  fastapi==0.115.6 \
  'uvicorn[standard]'==0.30.6 \
  httpx==0.27.2 \
  aiosqlite==0.20.0 \
  'python-jose[cryptography]'==3.3.0 \
  passlib==1.7.4 \
  pydantic==2.10.3 \
  pydantic-settings==2.6.1 \
  redis==5.2.0 \
  prometheus-client==0.21.1 \
  prometheus-fastapi-instrumentator==7.0.0 \
  pytest==8.3.4 \
  pytest-asyncio==0.24.0

python -m pip install --disable-pip-version-check -v \
  https://files.pythonhosted.org/packages/c2/87/b2e162869500062a94dde7589c167367b5538dab6eacce2e7c0f00d5c9c5/streamlit-1.41.1-py2.py3-none-any.whl

python -c "import fastapi, pydantic; print('fastapi', fastapi.__version__, 'pydantic', pydantic.__version__)"

cd "$REPO_ROOT"
PYTHONPATH="$REPO_ROOT" python -m pytest -q tests/test_range.py
PYTHONPATH="$REPO_ROOT" python -m pytest -q tests/test_auth.py
