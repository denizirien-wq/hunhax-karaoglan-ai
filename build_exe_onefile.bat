@echo off
setlocal
chcp 65001 >nul
title HUNHAX PC DOKTORU - TEK DOSYA EXE

echo Tek dosya EXE derlemesi baslatiliyor...
echo Not: Ses cihazlari ve Google SDK nedeniyle onefile surumu
echo onedir surumunden daha yavas acilabilir.
python -m pip install -r requirements.txt
if errorlevel 1 goto :error
python -m pip install pyinstaller
if errorlevel 1 goto :error

python -m PyInstaller ^
 --noconfirm ^
 --clean ^
 --windowed ^
 --onefile ^
 --name HUNHAX_PC_DOKTORU ^
 --hidden-import voice_chat ^
 --hidden-import advanced_diagnostics ^
 --hidden-import system_controls ^
 --collect-all google.genai ^
 --collect-all groq ^
 --collect-all sounddevice ^
 --collect-all numpy ^
 --collect-all psutil ^
 main.py

if errorlevel 1 goto :error
echo.
echo EXE hazir: dist\HUNHAX_PC_DOKTORU.exe
pause
exit /b 0

:error
echo Derleme hatasi. Mesaji kontrol et.
pause
exit /b 1

REM optimizer.py is imported by main.py and is bundled automatically by PyInstaller.
