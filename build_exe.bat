@echo off
chcp 65001 >nul
title Building WebScraperPro.exe

echo ========================================
echo     Web Scraper Pro - Build .EXE
echo ========================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python tidak ditemukan. Install Python terlebih dahulu.
    pause
    exit /b 1
)

:: Install dependencies
echo [1/3] Menginstall dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Gagal install dependencies.
    pause
    exit /b 1
)

:: Build dengan PyInstaller
echo [2/3] Membangun executable (ini bisa memakan waktu 1-5 menit)...
python -m PyInstaller build.spec --clean
if %errorlevel% neq 0 (
    echo [WARNING] Build dengan spec gagal, mencoba metode langsung...
    python -m PyInstaller --noconfirm --onefile --windowed --name WebScraperPro ^
        --hidden-import PySide6.QtCore ^
        --hidden-import PySide6.QtGui ^
        --hidden-import PySide6.QtWidgets ^
        --hidden-import bs4 ^
        --hidden-import requests ^
        --exclude-module tkinter ^
        --exclude-module matplotlib ^
        --exclude-module numpy ^
        main.py
)

:: Selesai
echo [3/3] Selesai!
echo.
if exist "dist\WebScraperPro.exe" (
    echo [SUCCESS] File .exe siap di: dist\WebScraperPro.exe
    echo Ukuran:
    for %%I in ("dist\WebScraperPro.exe") do echo %%~zI bytes
) else (
    echo [ERROR] File .exe tidak ditemukan. Cek error di atas.
)

echo.
pause
