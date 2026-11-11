@echo off
setlocal enabledelayedexpansion
title PhishShield - Upload to Private GitHub Repository
color 0b

echo ================================================================================
echo           PHISHSHIELD: UPLOADING ALL CODE TO PRIVATE GITHUB REPOSITORY
echo           Repository: https://github.com/mohkkshith-prog/PhishShield
echo ================================================================================
echo.

cd /d "%~dp0"

:: ---- Locate Git installation (checks common install paths) ----
set "GIT_EXE="

:: Check if git is already in PATH
where git >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set "GIT_EXE=git"
    goto git_found
)

:: Check common Git for Windows install locations
for %%P in (
    "C:\Program Files\Git\cmd\git.exe"
    "C:\Program Files\Git\bin\git.exe"
    "C:\Program Files (x86)\Git\cmd\git.exe"
    "C:\Program Files (x86)\Git\bin\git.exe"
    "%LOCALAPPDATA%\Programs\Git\cmd\git.exe"
    "%USERPROFILE%\AppData\Local\Programs\Git\cmd\git.exe"
    "%USERPROFILE%\scoop\shims\git.exe"
    "C:\ProgramData\chocolatey\bin\git.exe"
    "C:\tools\git\cmd\git.exe"
) do (
    if exist %%P (
        set "GIT_EXE=%%~P"
        goto git_found
    )
)

:: Git not found anywhere
color 0c
echo [ERROR] Git could not be located on this system.
echo.
echo Please try one of these:
echo   1. Open a NEW Command Prompt, type "where git" and paste the path here.
echo   2. OR download Git from: https://git-scm.com/download/win
echo.
pause
exit /b 1

:git_found
echo [OK] Git found at: %GIT_EXE%
echo.

:: ---- Step 1: Initialize Git Repo ----
if not exist "%~dp0.git" (
    echo [Step 1/5] Initializing local Git repository...
    "%GIT_EXE%" init
    "%GIT_EXE%" branch -M main
) else (
    echo [Step 1/5] Local Git repository already exists.
    "%GIT_EXE%" branch -M main 2>nul
)

:: Set author identity
"%GIT_EXE%" config user.name "mohkkshith-prog" >nul 2>nul
"%GIT_EXE%" config user.email "mohkkshith-prog@users.noreply.github.com" >nul 2>nul

:: ---- Step 2: Set Remote Origin ----
echo [Step 2/5] Connecting to your private GitHub repository...
"%GIT_EXE%" remote remove origin 2>nul
"%GIT_EXE%" remote add origin https://github.com/mohkkshith-prog/PhishShield.git
echo     Remote: https://github.com/mohkkshith-prog/PhishShield.git

:: ---- Step 3: Stage All Files ----
echo [Step 3/5] Staging all working code, ML scripts, and documentation...
"%GIT_EXE%" add .
echo     Files staged. Summary:
"%GIT_EXE%" status --short

:: ---- Step 4: Commit ----
echo.
echo [Step 4/5] Creating Git commit...
"%GIT_EXE%" commit -m "PhishShield v1.0 - 11-Feature Logistic Regression ML Malicious Link Detector (VTU 1BCP308)"
if %ERRORLEVEL% equ 1 (
    echo     Already up-to-date — no new changes detected.
)

:: ---- Step 5: Push to GitHub ----
echo.
echo [Step 5/5] Pushing all code to GitHub...
echo     NOTE: A sign-in popup or credential prompt may appear.
echo     - Username: mohkkshith-prog
echo     - Password: Use a Personal Access Token (PAT), NOT your password.
echo       Create one at: https://github.com/settings/tokens/new
echo       Select scope: [x] repo ^(full control^), then Generate ^& copy the token.
echo.
"%GIT_EXE%" push -u origin main

if %ERRORLEVEL% neq 0 (
    color 0e
    echo.
    echo ================================================================================
    echo [!] Push failed. Most common fix:
    echo.
    echo     Step A: Go to https://github.com/settings/tokens/new
    echo     Step B: Note: "PhishShield" | Expiration: 90 days
    echo     Step C: Tick [x] repo under Scopes
    echo     Step D: Click "Generate token" - COPY the token shown
    echo     Step E: Run this script again - when prompted for password, PASTE the token
    echo ================================================================================
    echo.
    pause
    exit /b 1
)

:success
color 0a
echo.
echo ================================================================================
echo   SUCCESS! ALL CODE UPLOADED TO YOUR PRIVATE GITHUB REPOSITORY!
echo   https://github.com/mohkkshith-prog/PhishShield
echo ================================================================================
echo.
echo   Uploaded:
echo   [*] PhishShieldApp.java            - Full Java ML Desktop Application
echo   [*] train_phish_model.py           - Python Logistic Regression Training
echo   [*] make_ml_ppt.py                 - 9-Slide ML Presentation Generator
echo   [*] generate_latest_update_pdf.py  - Teammate PDF Guide Generator
echo   [*] quick_test_samples.txt         - 13 Benchmark Test Samples
echo   [*] README.md                      - Complete Academic Documentation
echo   [*] requirements.txt               - Python Dependencies
echo   [*] .gitignore                     - Git Ignore Rules
echo   [*] *.bat                          - 1-Click Windows Launchers
echo ================================================================================
echo.
pause
exit /b 0
