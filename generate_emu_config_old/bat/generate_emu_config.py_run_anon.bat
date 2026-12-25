@echo off
cd /d "%~dp0.."
call "%~dp0_bootstrap_uv.bat"
set /p arg="Generate Emu Config for Steam AppId: "
if defined GSE_UV_EXE (
  "%GSE_UV_EXE%" run --python 3.14 python "%~dp0..\generate_emu_config.py" -img -scr -vids_low -vids_max -scx -cdx -rne -acw -clr -anon %arg%
  exit /b %ERRORLEVEL%
)
set "PY=%~dp0..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=%GSE_PYTHON_EXE%"
if not defined PY (
  echo [X] Python 3.14 was not found and uv could not be installed.
  echo     Install uv: https://docs.astral.sh/uv/getting-started/installation/
  echo     Or install Python 3.14: https://www.python.org/downloads/
  exit /b 1
)
"%PY%" -W ignore::DeprecationWarning "%~dp0..\generate_emu_config.py" -img -scr -vids_low -vids_max -scx -cdx -rne -acw -clr -anon %arg%
exit /b %ERRORLEVEL%