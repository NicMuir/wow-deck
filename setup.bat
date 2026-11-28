@echo off
rem One-time Windows setup: Python environment, packages, spell icons.
cd /d "%~dp0"
if not exist hidapi.dll (
  echo hidapi.dll is missing. Download hidapi-win.zip from https://github.com/libusb/hidapi/releases
  echo and copy x64\hidapi.dll into this folder, then run setup.bat again.
  pause
  exit /b 1
)
py -3 -m venv .venv || (echo Python 3.11+ not found. Install it from https://www.python.org/downloads/ & pause & exit /b 1)
.venv\Scripts\python -m pip install -r requirements.txt || (pause & exit /b 1)
.venv\Scripts\python test_deck.py || (pause & exit /b 1)
.venv\Scripts\python deck.py --fetch-icons
echo.
echo Setup done. Double-click start.bat to run the deck.
pause
