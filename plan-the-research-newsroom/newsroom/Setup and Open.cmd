@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Install Python 3.11 from python.org, then reopen this file.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" py -3.11 -m venv .venv
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install -r requirements-lock.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" workbench.py
goto :eof
:fail
echo Setup failed. Check Python 3.11, internet access, and the resource guide.
pause
