@echo off
rem Direct mode: runs the Stream Deck without the Elgato app. Quit the Elgato app first. Ctrl+C or close this window to stop.
cd /d "%~dp0"
if not exist hidapi.dll (
  echo Direct mode needs hidapi.dll. Download hidapi-win.zip from https://github.com/libusb/hidapi/releases
  echo and copy x64\hidapi.dll into this folder. Or use the Elgato app with WoW.streamDeckProfile instead.
  pause
  exit /b 1
)
.venv\Scripts\python deck.py
pause
