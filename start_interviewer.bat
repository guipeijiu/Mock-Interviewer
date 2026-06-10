@echo off
setlocal

cd /d "%~dp0"

set "HOST=127.0.0.1"
set "PORT=8000"
set "URL=http://%HOST%:%PORT%/"
set "CONDA_ENV=pytorch"

echo.
echo ==========================================
echo   AI Mock Interviewer
echo ==========================================
echo Project: %CD%
echo Conda env: %CONDA_ENV%
echo URL: %URL%
echo.
echo The browser will open automatically.
echo Keep this window open while using the app.
echo Press Ctrl+C in this window to stop the server.
echo.

start "" powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Sleep -Seconds 3; Start-Process '%URL%'"

call :find_conda

if defined CONDA_EXE (
    echo Using conda: %CONDA_EXE%
    "%CONDA_EXE%" run -n %CONDA_ENV% python -m uvicorn backend.main:app --host %HOST% --port %PORT%
) else (
    echo Conda was not found on PATH or common install paths.
    echo Falling back to current Python environment.
    python -m uvicorn backend.main:app --host %HOST% --port %PORT%
)

echo.
echo Server stopped.
pause
exit /b

:find_conda
where conda.exe >nul 2>nul
if not errorlevel 1 (
    for /f "delims=" %%i in ('where conda.exe') do (
        set "CONDA_EXE=%%i"
        exit /b
    )
)

if exist "E:\Anaconda\Scripts\conda.exe" (
    set "CONDA_EXE=E:\Anaconda\Scripts\conda.exe"
    exit /b
)

if exist "%USERPROFILE%\anaconda3\Scripts\conda.exe" (
    set "CONDA_EXE=%USERPROFILE%\anaconda3\Scripts\conda.exe"
    exit /b
)

if exist "C:\ProgramData\anaconda3\Scripts\conda.exe" (
    set "CONDA_EXE=C:\ProgramData\anaconda3\Scripts\conda.exe"
    exit /b
)

exit /b
