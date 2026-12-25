@echo off
cd /d "%~dp0.."
call "%~dp0..\recreate_venv_win.bat"
exit /b %ERRORLEVEL%

