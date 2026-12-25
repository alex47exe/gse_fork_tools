@echo off
setlocal
cd /d "%~dp0"

call "%~dp0bat\_bootstrap_uv.bat"
if defined GSE_UV_EXE (
  set "PY=%GSE_PYTHON_EXE%"
  if not defined PY set "PY=3.14"
  "%GSE_UV_EXE%" venv .venv --python "%PY%" --clear || exit /b 1
  "%GSE_UV_EXE%" pip install --python ".venv\Scripts\python.exe" -r requirements.txt || exit /b 1
) else (
  if not defined GSE_PYTHON_EXE (
    echo [X] Python 3.14 was not found and uv could not be installed.
    echo     Install uv: https://docs.astral.sh/uv/getting-started/installation/
    echo     Or install Python 3.14: https://www.python.org/downloads/
    exit /b 1
  )
  if exist .venv rmdir /s /q .venv
  "%GSE_PYTHON_EXE%" -m venv .venv || exit /b 1
  ".venv\Scripts\python.exe" -m pip install --upgrade pip || exit /b 1
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || exit /b 1
)

endlocal
exit /b 0
