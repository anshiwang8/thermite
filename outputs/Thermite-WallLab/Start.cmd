@echo off
setlocal
cd /d "%~dp0"
set "PY=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" set "PY=py"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import numpy" >nul 2>nul
if errorlevel 1 (
  echo Install Python and NumPy as described in README.md, then try again.
  pause
  exit /b 1
)
echo THERMITE  /  WI-FI STATIC OBJECT TRIAL
echo This measures a fixed two-endpoint link and needs the optional T-Lab firmware.
echo The laptop must already be connected to T-Lab. Read the setup guide first.
echo Press Ctrl+C to cancel. No firmware will be installed.
set "DEST=trial-%RANDOM%-%RANDOM%"
echo Local output folder %DEST%
"%PY%" -B session.py "%DEST%"
pause
