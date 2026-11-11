@echo off
title PhishShield - ML Malicious Link Detection System
echo ====================================================================
echo   Launching PhishShield Desktop ML Application...
echo ====================================================================
echo.

cd /d "%~dp0"

where java >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Java is not detected in your system PATH!
    echo Please install free OpenJDK from https://adoptium.net/
    echo.
    pause
    exit /b
)

if not exist "%~dp0bin" mkdir "%~dp0bin"

echo Compiling PhishShieldApp.java (Java SE 21)...
javac -d "%~dp0bin" "%~dp0PhishShieldApp.java"
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Compilation failed!
    pause
    exit /b %ERRORLEVEL%
)

echo Starting PhishShield Desktop GUI...
start javaw -cp "%~dp0bin" PhishShieldApp
exit
