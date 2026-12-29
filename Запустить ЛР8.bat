@echo off
setlocal
chcp 65001 >nul
title Studyflow - LR8
cd /d "%~dp0" || goto missing
if exist "studyflow-lr8\backend\main.py" cd /d "studyflow-lr8" || goto missing
set "PY=%CD%\.venv\Scripts\python.exe"
if not exist "%PY%" goto missing
if not exist "frontend\node_modules\vite\bin\vite.js" goto missing
where node.exe >nul 2>nul || goto missing

set "API=http://127.0.0.1:8008"
set "WEB=http://127.0.0.1:5178"
set "API_TARGET=%API%"

echo Запускаю Studyflow...
call :check "%API%/openapi.json" "Studyflow"
if errorlevel 1 (
    start "Studyflow LR8 - API" /min "%PY%" -m uvicorn backend.main:app --host 127.0.0.1 --port 8008 --no-access-log
    call :wait "%API%/openapi.json" "Studyflow" || goto failed
)

call :check "%WEB%/" "Studyflow"
if errorlevel 1 (
    start "Studyflow LR8 - Web" /min /d "%CD%\frontend" node.exe node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5178 --strictPort
    call :wait "%WEB%/" "Studyflow" || goto failed
)
call :wait "%WEB%/api/health/ready" "ready" || goto failed
if "%STUDYFLOW_NO_BROWSER%"=="1" exit /b 0
start "" "%WEB%/"
exit /b 0

:wait
for /l %%i in (1,1,20) do (
    call :check "%~1" "%~2" && exit /b 0
    "%PY%" -c "import time; time.sleep(0.5)"
)
exit /b 1

:check
"%PY%" -c "from urllib.request import build_opener, ProxyHandler; import sys; data=build_opener(ProxyHandler({})).open(sys.argv[1],timeout=2).read(); sys.exit(sys.argv[2].encode() not in data)" "%~1" "%~2" 2>nul
exit /b %errorlevel%

:missing
echo Не найдены файлы проекта, Python или Node.js. Установи зависимости по README.md в папке studyflow-lr8.
goto error

:failed
echo Не удалось запустить Studyflow. Проверь окна API и Web и доступность портов 8008 и 5178.
:error
pause
exit /b 1
