@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
 echo Python is needed only for optional live mode. Open Budget Lab.html to inspect the recorded run.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" measure.py
if errorlevel 1 goto failed
".venv\Scripts\python.exe" refresh_page.py
start "" "Budget Lab.html"
pause
exit /b 0
:failed
echo The live run could not finish. Check the local key, connection or quota. The recorded HTML still works.
pause
