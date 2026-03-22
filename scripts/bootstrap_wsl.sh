#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

if [ ! -f "$REPO_ROOT/requirements.txt" ]; then
  echo "requirements.txt not found under $REPO_ROOT"
  exit 1
fi

if ! command -v pipenv >/dev/null 2>&1; then
  echo "pipenv not found, installing ..."
  pip install --user pipenv -q
fi

cd "$REPO_ROOT"

echo "Installing dependencies with pipenv ..."
pipenv install -r requirements.txt -q

python -c "import fastapi, pydantic; print('fastapi', fastapi.__version__, 'pydantic', pydantic.__version__)"

echo "Running tests ..."
PYTHONPATH="$REPO_ROOT" pipenv run python -m pytest -q tests/test_range.py
PYTHONPATH="$REPO_ROOT" pipenv run python -m pytest -q tests/test_auth.py

echo "Bootstrap complete. Activate with:"
echo "  pipenv shell"
