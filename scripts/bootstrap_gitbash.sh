set -euo pipefail

cd "$(dirname "$0")/.."

if command -v py >/dev/null 2>&1; then
  PYTHON_BIN="py"
else
  PYTHON_BIN="python"
fi

"$PYTHON_BIN" -m venv .venv

if [ -f ".venv/Scripts/activate" ]; then
  source ".venv/Scripts/activate"
else
  source ".venv/bin/activate"
fi

python -m pip install -U pip setuptools wheel
python -m pip install -r requirements.txt

python -c "import fastapi, pydantic; print('fastapi', fastapi.__version__, 'pydantic', pydantic.__version__)"
python -m pytest -q

