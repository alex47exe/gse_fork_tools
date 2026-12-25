@echo off
rem Locates uv and Python 3.14 for the batch wrappers.
rem Sets GSE_UV_EXE and GSE_PYTHON_EXE in the caller's environment.

set "GSE_UV_EXE="
set "GSE_PYTHON_EXE="

for /f "delims=" %%U in ('where uv 2^>nul') do set "GSE_UV_EXE=%%U"
if not defined GSE_UV_EXE if exist "%USERPROFILE%\.local\bin\uv.exe" set "GSE_UV_EXE=%USERPROFILE%\.local\bin\uv.exe"
if not defined GSE_UV_EXE if exist "%USERPROFILE%\.cargo\bin\uv.exe" set "GSE_UV_EXE=%USERPROFILE%\.cargo\bin\uv.exe"

if not defined GSE_UV_EXE (
  echo [ ] uv was not found, trying to install it...
  where powershell >nul 2>nul
  if not errorlevel 1 (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "try { irm https://astral.sh/uv/install.ps1 | iex } catch { exit 1 }" >nul 2>nul
  )
  if exist "%USERPROFILE%\.local\bin\uv.exe" set "GSE_UV_EXE=%USERPROFILE%\.local\bin\uv.exe"
  if not defined GSE_UV_EXE if exist "%USERPROFILE%\.cargo\bin\uv.exe" set "GSE_UV_EXE=%USERPROFILE%\.cargo\bin\uv.exe"
)

if defined GSE_UV_EXE (
  "%GSE_UV_EXE%" --version >nul 2>nul
  if errorlevel 1 set "GSE_UV_EXE="
)
if defined GSE_UV_EXE (
  for %%D in ("%GSE_UV_EXE%") do set "PATH=%%~dpD;%PATH%"
  echo [ ] using uv: %GSE_UV_EXE%
) else (
  echo [ ] uv is not available; falling back to Python venv/pip
)

if defined GSE_PYTHON if exist "%GSE_PYTHON%" set "GSE_PYTHON_EXE=%GSE_PYTHON%"
if not defined GSE_PYTHON_EXE (
  for /f "delims=" %%P in ('py -3.14 -c "import sys; print(sys.executable)" 2^>nul') do if not defined GSE_PYTHON_EXE set "GSE_PYTHON_EXE=%%P"
)
if not defined GSE_PYTHON_EXE (
  for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)" 2^>nul') do if not defined GSE_PYTHON_EXE (
    "%%~P" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 14) else 1)" >nul 2>nul
    if not errorlevel 1 set "GSE_PYTHON_EXE=%%~P"
  )
)
if defined GSE_PYTHON_EXE echo [ ] using Python: %GSE_PYTHON_EXE%
