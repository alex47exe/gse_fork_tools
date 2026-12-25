@echo off
setlocal
cd /d "%~dp0"

set "ARCH=%~1"
if "%ARCH%"=="" set "ARCH=x64"

call "%~dp0bat\_bootstrap_uv.bat"
if defined GSE_UV_EXE (
  set "PY=%GSE_PYTHON_EXE%"
  if not defined PY set "PY=3.14"
  "%GSE_UV_EXE%" run --no-project --python "%PY%" python package_release.py --platform windows --arch "%ARCH%"
  exit /b %ERRORLEVEL%
)
if not defined GSE_PYTHON_EXE (
  echo [X] Python 3.14 was not found and uv could not be installed.
  echo     Install uv: https://docs.astral.sh/uv/getting-started/installation/
  echo     Or install Python 3.14: https://www.python.org/downloads/
  exit /b 1
)
"%GSE_PYTHON_EXE%" package_release.py --platform windows --arch "%ARCH%"
exit /b %ERRORLEVEL%
