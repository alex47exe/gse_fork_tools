# Locates uv and Python 3.14 for the shell wrappers.
# Sets GSE_UV_CMD and GSE_PYTHON_CMD in the caller's shell.
# shellcheck shell=bash

GSE_UV_CMD=""
GSE_PYTHON_CMD=""

if command -v uv >/dev/null 2>&1; then
  GSE_UV_CMD=$(command -v uv)
elif [ -x "${HOME}/.local/bin/uv" ]; then
  GSE_UV_CMD="${HOME}/.local/bin/uv"
fi

if [ -z "$GSE_UV_CMD" ]; then
  echo "[ ] uv was not found, trying to install it..."
  if command -v curl >/dev/null 2>&1; then
    curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1 || true
  elif command -v wget >/dev/null 2>&1; then
    wget -qO- https://astral.sh/uv/install.sh | sh >/dev/null 2>&1 || true
  fi
  if [ -x "${HOME}/.local/bin/uv" ]; then
    GSE_UV_CMD="${HOME}/.local/bin/uv"
  elif command -v uv >/dev/null 2>&1; then
    GSE_UV_CMD=$(command -v uv)
  fi
fi

if [ -n "$GSE_UV_CMD" ]; then
  export PATH="$(dirname "$GSE_UV_CMD"):$PATH"
  echo "[ ] using uv: $GSE_UV_CMD"
else
  echo "[ ] uv is not available; falling back to Python venv/pip"
fi

if [ -n "${GSE_PYTHON:-}" ] && [ -x "${GSE_PYTHON}" ]; then
  GSE_PYTHON_CMD="${GSE_PYTHON}"
elif command -v python3.14 >/dev/null 2>&1; then
  GSE_PYTHON_CMD=$(command -v python3.14)
elif command -v python314 >/dev/null 2>&1; then
  GSE_PYTHON_CMD=$(command -v python314)
elif command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 14) else 1)' >/dev/null 2>&1; then
  GSE_PYTHON_CMD=$(command -v python3)
elif command -v python >/dev/null 2>&1 && python -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 14) else 1)' >/dev/null 2>&1; then
  GSE_PYTHON_CMD=$(command -v python)
fi
if [ -n "$GSE_PYTHON_CMD" ]; then
  echo "[ ] using Python: $GSE_PYTHON_CMD"
fi
