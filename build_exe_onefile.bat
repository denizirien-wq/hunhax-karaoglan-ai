@echo off
setlocal
chcp 65001 >nul
title HUNHAX PC DOKTORU - TEK DOSYA EXE

echo HUNHAX PC DOKTORU 0.5.0 tek dosya EXE derlemesi...
py -m pip install -r requirements.txt
if errorlevel 1 goto :error
py -m pip install -r requirements-dev.txt
if errorlevel 1 goto :error

py -m PyInstaller ^
 --noconfirm ^
 --clean ^
 --windowed ^
 --onefile ^
 --name HUNHAX_PC_DOKTORU ^
 --hidden-import repair_engine ^
 --hidden-import advanced_diagnostics ^
 --collect-all psutil ^
 main.py

if errorlevel 1 goto :error
echo.
echo EXE hazir: dist\HUNHAX_PC_DOKTORU.exe
echo Onarim icin EXE'yi Yonetici olarak calistir.
pause
exit /b 0

:error
echo Derleme hatasi. Mesaji kontrol et.
pause
exit /b 1
