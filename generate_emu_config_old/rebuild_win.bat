@echo off
setlocal
cd /d "%~dp0"

set "ARCH=%~1"
if "%ARCH%"=="" set "ARCH=x64"

if not defined GSE_PYTHON if /I "%ARCH%"=="x86" (
  for /f "delims=" %%P in ('py -3.14-32 -c "import sys; print(sys.executable)" 2^>nul') do set "GSE_PYTHON=%%P"
)
call "%~dp0bat\_bootstrap_uv.bat"
if defined GSE_UV_EXE (
  set "PY=%GSE_PYTHON_EXE%"
  if not defined PY set "PY=3.14"
  "%GSE_UV_EXE%" run --no-project --python "%PY%" python build_release.py --platform windows --arch "%ARCH%" %2 %3 %4 %5 %6 %7 %8 %9
  exit /b %ERRORLEVEL%
)
if not defined GSE_PYTHON_EXE (
  echo [X] Python 3.14 was not found and uv could not be installed.
  echo     Install uv: https://docs.astral.sh/uv/getting-started/installation/
  echo     Or install Python 3.14: https://www.python.org/downloads/
  exit /b 1
)
"%GSE_PYTHON_EXE%" build_release.py --platform windows --arch "%ARCH%" %2 %3 %4 %5 %6 %7 %8 %9
exit /b %ERRORLEVEL%
  