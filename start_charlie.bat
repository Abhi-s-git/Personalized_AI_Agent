@echo off
title Agent Charlie

set "CHARLIE_ROOT=%~dp0"

set "TEMP=%CHARLIE_ROOT%.cache\temp"
set "TMP=%CHARLIE_ROOT%.cache\temp"
set "npm_config_cache=%CHARLIE_ROOT%.cache\npm"
set "ELECTRON_CACHE=%CHARLIE_ROOT%.cache\electron"
set "ELECTRON_BUILDER_CACHE=%CHARLIE_ROOT%.cache\electron-builder"
set "PIP_CACHE_DIR=%CHARLIE_ROOT%.cache\pip"
set "NEXT_TELEMETRY_DISABLED=1"

if not exist "%TEMP%" mkdir "%TEMP%"

cd /d "%CHARLIE_ROOT%electron"

echo ========================================
echo           AGENT CHARLIE
echo ========================================
echo.
echo Initializing Charlie...
echo.

call npm start

if errorlevel 1 (
    echo.
    echo Charlie encountered an error.
    pause
)