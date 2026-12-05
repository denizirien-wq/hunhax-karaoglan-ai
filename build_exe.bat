@echo off
setlocal
chcp 65001 >nul
title HUNHAX PC DOKTORU - EXE BUILD

echo ==========================================
echo   HUNHAX PC DOKTORU 0.5.0 - EXE OLUSTURUCU
echo ==========================================
echo.

where py >nul 2>nul
if errorlevel 1 (
    echo Python py launcher bulunamadi.
    pause
    exit /b 1
)

echo [1/4] Paketler kuruluyor...
py -m pip install --upgrade pip
if errorlevel 1 goto :error
py -m pip install -r requirements.txt
if errorlevel 1 goto :error
py -m pip install -r requirements-dev.txt
if errorlevel 1 goto :error

echo.
echo [2/4] Eski derleme dosyalari temizleniyor...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist HUNHAX_PC_DOKTORU.spec del /q HUNHAX_PC_DOKTORU.spec

echo.
echo [3/4] EXE derleniyor...
py -m PyInstaller ^
 --noconfirm ^
 --clean ^
 --windowed ^
 --onedir ^
 --name HUNHAX_PC_DOKTORU ^
 --hidden-import repair_engine ^
 --hidden-import advanced_diagnostics ^
 --collect-all psutil ^
 main.py

if errorlevel 1 goto :error

echo.
echo [4/4] Tamamlandi!
echo EXE konumu:
echo dist\HUNHAX_PC_DOKTORU\HUNHAX_PC_DOKTORU.exe
echo.
echo Dagitmak icin EXE ile birlikte dist\HUNHAX_PC_DOKTORU klasorunun
echo TAMAMINI kopyala. Yonetici olarak calistir.
echo.
pause
exit /b 0

:error
echo.
echo DERLEME BASARISIZ. Yukaridaki hata mesajini kontrol et.
pause
exit /b 1
