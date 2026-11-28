@echo off
rem Runs the Stream Deck. Quit the Elgato Stream Deck app first. Ctrl+C or close this window to stop.
cd /d "%~dp0"
.venv\Scripts\python deck.py
pause
