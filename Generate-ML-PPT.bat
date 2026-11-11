@echo off
title PhishShield - Generate ML-Only PowerPoint Presentation
echo ====================================================================
echo   Building PhishShield 9-Slide Machine Learning Presentation
echo ====================================================================
echo.

cd /d "%~dp0"

if exist "C:\Users\Admin\an\python.exe" (
    "C:\Users\Admin\an\python.exe" "%~dp0make_ml_ppt.py"
    goto done
)

python "%~dp0make_ml_ppt.py"

:done
if exist "%~dp0PhishShield_ML_Only_Presentation.pptx" (
    echo.
    echo ====================================================================
    echo   SUCCESS! Presentation generated:
    echo   %~dp0PhishShield_ML_Only_Presentation.pptx
    echo ====================================================================
) else (
    echo.
    echo [ERROR] Presentation could not be generated. Please ensure python-pptx is installed.
)
echo.
pause
