#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${0}")" && pwd)
cd "$script_dir"

source "$script_dir/uv_bootstrap.sh"

if [ -n "$GSE_UV_CMD" ]; then
  uv_python="${GSE_PYTHON_CMD:-3.14}"
  "$GSE_UV_CMD" venv .venv --python "$uv_python" --clear
  "$GSE_UV_CMD" pip install --python ".venv/bin/python" -r requirements.txt
  exit 0
fi

if [ -z "$GSE_PYTHON_CMD" ]; then
  echo "[X] Python 3.14 was not found and uv could not be installed." >&2
  echo "    Install uv: https://docs.astral.sh/uv/getting-started/installation/" >&2
  echo "    Or install Python 3.14: https://www.python.org/downloads/" >&2
  exit 1
fi

rm -rf .venv
"$GSE_PYTHON_CMD" -m venv .venv
".venv/bin/python" -m pip install --upgrade pip
".venv/bin/python" -m pip install -r requirements.txt
