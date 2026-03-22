set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v pipenv >/dev/null 2>&1; then
  echo "pipenv not found, installing ..."
  pip install --user pipenv -q
fi

echo "Installing dependencies with pipenv ..."
pipenv install -r requirements.txt -q

pipenv run python -c "import fastapi, pydantic; print('fastapi', fastapi.__version__, 'pydantic', pydantic.__version__)"
pipenv run python -m pytest -q
