@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
 echo Python is needed only for optional live mode. Open Eval Lab.html for the recorded walkthrough.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
 echo Live-mode dependencies could not be installed. The offline HTML still works.
 pause
 exit /b 1
)
start "" "http://127.0.0.1:8766"
".venv\Scripts\python.exe" eval_server.py
pause
