@echo off
rem One-time Windows setup: Python environment, packages, spell icons, and the Elgato profile.
cd /d "%~dp0"
py -3 -m venv .venv || (echo Python 3.11+ not found. Install it from https://www.python.org/downloads/ & pause & exit /b 1)
.venv\Scripts\python -m pip install -r requirements.txt || (pause & exit /b 1)
.venv\Scripts\python test_deck.py || (pause & exit /b 1)
.venv\Scripts\python deck.py --fetch-icons
.venv\Scripts\python deck.py --export-profile || (pause & exit /b 1)
echo.
echo Setup done. Double-click WoW.streamDeckProfile to add it to the Elgato Stream Deck app.
pause
