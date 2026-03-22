#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

if [ ! -f "$REPO_ROOT/requirements.txt" ]; then
  echo "requirements.txt not found under $REPO_ROOT"
  exit 1
fi

VENV_DIR="$HOME/.venvs/movie_faster"
mkdir -p "$(dirname "$VENV_DIR")"

echo "Creating venv at $VENV_DIR ..."
python3 -m venv "$VENV_DIR"

source "$VENV_DIR/bin/activate"

echo "Installing dependencies ..."
pip install -U pip -q
pip install -r "$REPO_ROOT/requirements.txt" -q

python -c "import fastapi, pydantic; print('fastapi', fastapi.__version__, 'pydantic', pydantic.__version__)"

echo "Running tests ..."
cd "$REPO_ROOT"
PYTHONPATH="$REPO_ROOT" python -m pytest -q tests/test_range.py
PYTHONPATH="$REPO_ROOT" python -m pytest -q tests/test_auth.py

echo "Bootstrap complete. Activate with:"
echo "  source $VENV_DIR/bin/activate"
