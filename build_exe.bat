@echo off
setlocal
chcp 65001 >nul
title HUNHAX PC DOKTORU - EXE BUILD

echo ==========================================
echo   HUNHAX PC DOKTORU AI - EXE OLUSTURUCU
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo Python bulunamadi. Python kurulumunu ve PATH ayarini kontrol et.
    pause
    exit /b 1
)

echo [1/4] Paketler kuruluyor...
python -m pip install --upgrade pip
if errorlevel 1 goto :error
python -m pip install -r requirements.txt
if errorlevel 1 goto :error
python -m pip install pyinstaller
if errorlevel 1 goto :error

echo.
echo [2/4] Eski derleme dosyalari temizleniyor...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist HUNHAX_PC_DOKTORU.spec del /q HUNHAX_PC_DOKTORU.spec

echo.
echo [3/4] EXE derleniyor...
python -m PyInstaller ^
 --noconfirm ^
 --clean ^
 --windowed ^
 --onedir ^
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
echo [4/4] Tamamlandi!
echo EXE konumu:
echo dist\HUNHAX_PC_DOKTORU\HUNHAX_PC_DOKTORU.exe
echo.
echo Dagitmak icin EXE ile birlikte dist\HUNHAX_PC_DOKTORU klasorunun
echo TAMAMINI kopyala. Sadece EXE dosyasini ayirma.
echo.
pause
exit /b 0

:error
echo.
echo DERLEME BASARISIZ. Yukaridaki hata mesajini kontrol et.
pause
exit /b 1

REM optimizer.py is imported by main.py and is bundled automatically by PyInstaller.
