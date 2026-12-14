@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3.11 -m venv .venv
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install -r requirements-lock.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" test_team.py
if errorlevel 1 goto fail
echo Setup done. Next: copy .env.example to .env, add your key, then double-click Run Newsroom.cmd
pause
goto :eof
:fail
echo Check Python 3.11, internet access and the guide.
pause
