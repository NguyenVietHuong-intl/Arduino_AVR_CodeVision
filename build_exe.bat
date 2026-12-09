@echo off
REM Build native Windows app: dist\AVRCodeWizard\AVRCodeWizard.exe
cd /d "%~dp0"
python -m pip install --quiet --upgrade pyinstaller pyside6 pillow || goto :err
if not exist assets\app.ico python tools\make_icon.py
python -m PyInstaller --noconfirm --clean --windowed --onedir ^
  --name AVRCodeWizard ^
  --icon assets\app.ico ^
  --add-data "assets;assets" ^
  --exclude-module tkinter ^
  --exclude-module PySide6.QtWebEngineCore ^
  --exclude-module PySide6.QtWebEngineWidgets ^
  --exclude-module PySide6.Qt3DCore ^
  --exclude-module PySide6.QtQuick ^
  --exclude-module PySide6.QtQml ^
  --exclude-module PySide6.QtMultimedia ^
  --exclude-module PySide6.QtCharts ^
  --exclude-module PySide6.QtDataVisualization ^
  main.py || goto :err
echo.
echo Build OK: dist\AVRCodeWizard\AVRCodeWizard.exe
exit /b 0
:err
echo Build FAILED
exit /b 1
