@echo off
rem Double-clic : ouvre l'interface sans console
cd /d "%~dp0"
start "" ".venv\Scripts\pythonw.exe" -m vtm.gui
