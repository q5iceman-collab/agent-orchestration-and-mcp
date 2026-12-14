@echo off
cd /d "%~dp0"
docker rm -f jaeger >nul 2>&1
docker run -d --name jaeger -p 16686:16686 -p 4318:4318 jaegertracing/jaeger:2.23.0
if errorlevel 1 (echo Start Docker Desktop first.& pause & exit /b 1)
echo Jaeger UI: http://localhost:16686
pause
