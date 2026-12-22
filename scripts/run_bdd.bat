@echo off
rem Runs the BDD scenarios (tests/ui/bdd/features/login_chatby.feature) with this project's .venv
rem and writes the console output to test-reports\bdd-run.log.
setlocal
cd /d "%~dp0.."
if not exist test-reports mkdir test-reports
echo RUNNING > test-reports\bdd-run.status
".venv\Scripts\python.exe" -m pytest tests/ui/test_login_chatby.py -m login_chatby -v > test-reports\bdd-run.log 2>&1
echo EXIT %ERRORLEVEL% > test-reports\bdd-run.status
