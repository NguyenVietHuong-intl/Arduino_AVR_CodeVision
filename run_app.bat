@echo off
cd /d "%~dp0"
if exist "dist\AVRCodeWizard\AVRCodeWizard.exe" (
  start "" "dist\AVRCodeWizard\AVRCodeWizard.exe"
) else (
  start "" pythonw main.py
)
