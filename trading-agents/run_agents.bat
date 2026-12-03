@echo off
REM Double-click to start the trading agents (DEMO). Keep this window open while trading.
cd /d "%~dp0"
if not exist .venv (
  echo First run: setting up Python packages...
  py -3 -m venv .venv || goto :err
  .venv\Scripts\python -m pip install -r requirements.txt || goto :err
)
.venv\Scripts\python run.py %*
pause
exit /b
:err
echo Setup failed. Is Python 3.11+ installed from python.org with "Add to PATH" ticked?
pause
