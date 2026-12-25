#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${0}")" && pwd)
cd "$script_dir"

arch="${1:-x64}"
shift || true

source "$script_dir/uv_bootstrap.sh"

if [ -n "$GSE_UV_CMD" ]; then
  uv_python="${GSE_PYTHON_CMD:-3.14}"
  "$GSE_UV_CMD" run --no-project --python "$uv_python" python package_release.py --platform linux --arch "$arch" "$@"
  exit $?
fi

if [ -z "$GSE_PYTHON_CMD" ]; then
  echo "[X] Python 3.14 was not found and uv could not be installed." >&2
  echo "    Install uv: https://docs.astral.sh/uv/getting-started/installation/" >&2
  echo "    Or install Python 3.14: https://www.python.org/downloads/" >&2
  exit 1
fi

"$GSE_PYTHON_CMD" package_release.py --platform linux --arch "$arch" "$@"
