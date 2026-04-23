@echo off
title MakeClean - Email Verification Tool
color 0A

echo ========================================
echo    MakeClean - Email Verification Tool
echo ========================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed!
    echo.
    echo Please install Python from:
    echo https://www.python.org/downloads/
    echo.
    echo IMPORTANT: Check "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

:: Install required packages
echo [INFO] Checking dependencies...
pip install dnspython >nul 2>&1

:: Run MakeClean
echo.
echo [INFO] Starting MakeClean...
echo.
python MakeClean_Windows.py

pause
