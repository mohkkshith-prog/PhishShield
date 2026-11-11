@echo off
title PhishShield - Logistic Regression Model Training
echo ====================================================================
echo   PhishShield: Logistic Regression Supervised Model Training
echo   Course: VTU 3rd Sem AIML — 1BCP308 (Community Project)
echo ====================================================================
echo.

cd /d "%~dp0"

if exist "C:\Users\Admin\an\python.exe" (
    "C:\Users\Admin\an\python.exe" "%~dp0train_phish_model.py"
    goto done
)

python "%~dp0train_phish_model.py"

:done
echo.
echo ====================================================================
echo   Model training and benchmark evaluation complete.
echo ====================================================================
echo.
pause
