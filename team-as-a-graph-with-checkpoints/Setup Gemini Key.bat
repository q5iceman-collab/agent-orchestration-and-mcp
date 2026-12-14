@echo off
setlocal
pushd "%~dp0"
if not exist ".env" (
  if not exist ".env.example" (
    echo Missing .env.example. Re-download this lecture's resource files.
    pause
    popd
    exit /b 1
  )
  copy /Y ".env.example" ".env" >nul
)
start "Gemini key setup" notepad.exe "%~dp0.env"
echo Add your own key after GEMINI_API_KEY=, save, and close Notepad.
echo Keep .env private. Never share it or commit it to GitHub.
pause
popd
