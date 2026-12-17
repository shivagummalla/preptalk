@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"

echo [DEBUG] PrepTalk launcher started from %CD%.

if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] Missing .venv. Create it first with: python -m venv .venv
  pause
  exit /b 1
)
if not exist "frontend\node_modules" (
  echo [DEBUG] Missing frontend dependencies. Installing them now...
  pushd frontend
  call npm install
  if errorlevel 1 (
    echo [ERROR] npm install failed with exit code !errorlevel!.
    popd
    pause
    exit /b 1
  )
  popd
)

echo [DEBUG] Freeing ports 5000 and 5173 if a previous session left them in use...
for %%P in (5000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano -p tcp ^| findstr /R /C:":%%P .*LISTENING"') do (
    if not "%%A"=="" (
      echo   Stopping stale TCP listener on port %%P (PID %%A)
      taskkill /F /PID %%A >nul 2>&1
      if errorlevel 1 echo [WARN] Could not stop PID %%A on port %%P.
    )
  )
)

echo [DEBUG] Starting backend window...
start "PrepTalk backend" /D "%~dp0backend" "%~dp0.venv\Scripts\python.exe" app.py
if errorlevel 1 echo [ERROR] Could not start the backend process.
echo [DEBUG] Starting frontend window...
start "PrepTalk frontend" /D "%~dp0frontend" cmd /k "npm.cmd run dev -- --host localhost --strictPort"
if errorlevel 1 echo [ERROR] Could not start the frontend process.

echo [DEBUG] Checking whether curl.exe is available on PATH...
where curl.exe >nul 2>&1
if errorlevel 1 (
  echo [WARN] curl.exe was not found. Skipping HTTP probes and waiting 10 seconds.
  echo [WARN] The browser will still be opened after the fallback wait.
  for /l %%S in (1,1,10) do (
    echo [DEBUG] Fallback wait %%S/10...
    timeout /t 1 /nobreak >nul
  )
  goto openbrowser
)

echo [DEBUG] curl.exe found. Waiting up to 30 attempts for both servers...
set "tries=0"
:waitloop
set /a tries+=1
set "ready=1"
echo [DEBUG] Waiting for backend and frontend... attempt !tries!/30

curl.exe -s -o nul --max-time 1 http://localhost:5000/api/health
if errorlevel 1 (
  set "ready=0"
  echo [DEBUG] Backend is not ready.
) else (
  echo [DEBUG] Backend is ready.
)

curl.exe -s -o nul --max-time 1 http://localhost:5173/
if errorlevel 1 (
  set "ready=0"
  echo [DEBUG] Frontend is not ready.
) else (
  echo [DEBUG] Frontend is ready.
)

if "!ready!"=="1" (
  echo [DEBUG] Both servers responded successfully.
  goto openbrowser
)
if !tries! GEQ 30 (
  echo [WARN] Timed out after 30 attempts. Check the backend/frontend windows for errors.
  goto openbrowser
)
timeout /t 1 /nobreak >nul
goto waitloop

:openbrowser
echo [DEBUG] Attempting to open http://localhost:5173/ in the default browser...
start "" "http://localhost:5173/"
if errorlevel 1 (
  echo [ERROR] Windows could not launch the default browser for the URL.
  echo [ERROR] Check that an HTTP default app is configured and that security software is not blocking it.
) else (
  echo [DEBUG] Browser launch command completed.
)
echo [DEBUG] PrepTalk launcher finished. The server windows remain open.
