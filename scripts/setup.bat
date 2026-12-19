@echo off
rem One-time setup: creates this project's own virtual environment (.venv)
rem inside this folder. Nothing is installed outside it except Playwright's
rem browser binaries, which go to %LOCALAPPDATA%\ms-playwright.
setlocal
cd /d "%~dp0.."

set PY=python
where python >nul 2>nul || set PY=py -3

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment in .venv ...
    %PY% -m venv .venv || goto :fail
)

set VPY=.venv\Scripts\python.exe
"%VPY%" -m pip install --upgrade pip || goto :fail
"%VPY%" -m pip install -r requirements.txt || goto :fail
"%VPY%" -m playwright install || goto :fail
if not exist ".env" copy ".env.example" ".env" >nul

echo.
echo Setup complete. To run the tests:
echo     .venv\Scripts\activate
echo     pytest
echo.
pause
exit /b 0

:fail
echo.
echo Setup FAILED - see the error above.
pause
exit /b 1
