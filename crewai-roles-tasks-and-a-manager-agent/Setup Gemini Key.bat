@echo off
setlocal
pushd "%~dp0"
set "COURSE_KEY=%~dp0..\..\..\.env\.env"
if exist "%COURSE_KEY%" goto open_key
if not exist ".env" copy /Y ".env.example" ".env" >nul
set "COURSE_KEY=%~dp0.env"
:open_key
start "Gemini key setup" notepad.exe "%COURSE_KEY%"
echo Keep the key file private. Never share it or commit it to GitHub.
pause
popd
