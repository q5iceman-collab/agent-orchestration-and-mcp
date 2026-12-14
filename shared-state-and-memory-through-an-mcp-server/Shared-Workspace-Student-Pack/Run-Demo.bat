@echo off
setlocal
cd /d "%~dp0"
if not exist ".env" (
  echo First, copy .env.example to .env and add your own GEMINI_API_KEY in Notepad.
  pause
  exit /b 1
)
SharedWorkspaceDemo.exe
echo.
echo Demo finished. Press any key to close this window.
pause >nul
