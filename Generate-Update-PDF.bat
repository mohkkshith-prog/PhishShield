@echo off
title PhishShield - Generate Teammate Update PDF
echo ====================================================================
echo   Building PhishShield 3-Page Teammate ML Guide (PDF)
echo ====================================================================
echo.

cd /d "%~dp0"

if exist "C:\Users\Admin\an\python.exe" (
    "C:\Users\Admin\an\python.exe" "%~dp0generate_latest_update_pdf.py"
    goto done
)

python "%~dp0generate_latest_update_pdf.py"

:done
if exist "%~dp0PhishShield_Latest_ML_Update_Guide.pdf" (
    echo.
    echo ====================================================================
    echo   SUCCESS! PDF generated successfully:
    echo   %~dp0PhishShield_Latest_ML_Update_Guide.pdf
    echo ====================================================================
) else (
    echo.
    echo [ERROR] Could not generate PDF. Please check if ReportLab is installed.
)
echo.
pause
