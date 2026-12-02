@echo off
setlocal
cd /d "%~dp0.."
if not defined INVAERT_CLONE (
  echo Set INVAERT_CLONE to the separately prepared research workspace first.
  echo See docs\EXTERNAL_WORKSPACE.md. No model or evidence is downloaded automatically.
  exit /b 1
)
if not exist ".venv-dashboard\Scripts\python.exe" (
  echo Create .venv-dashboard and install dashboard\requirements.txt first.
  exit /b 1
)
.venv-dashboard\Scripts\python.exe -B scripts\check_external_workspace.py
if errorlevel 1 exit /b 1
.venv-dashboard\Scripts\python.exe -B -m uvicorn dashboard.app:app --host 127.0.0.1 --port 8765
exit /b %errorlevel%
