@echo off
rem Runs the BDD scenario (tests/ui/bdd/features/bdd.feature) with this project's .venv
rem and writes the console output to test-reports\bdd-run.log.
setlocal
cd /d "%~dp0.."
if not exist test-reports mkdir test-reports
echo RUNNING > test-reports\bdd-run.status
".venv\Scripts\python.exe" -m pytest tests/ui/test_bdd.py -m bdd1 -v > test-reports\bdd-run.log 2>&1
echo EXIT %ERRORLEVEL% > test-reports\bdd-run.status
