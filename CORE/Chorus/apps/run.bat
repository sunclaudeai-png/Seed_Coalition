@echo off
REM ============================================================================
REM Mandel-Browser Launcher
REM Automatically tries native C .exe, falls back to Python
REM ============================================================================

setlocal enabledelayedexpansion

set NATIVE_EXE=build\Mandel-Browser.exe
set PYTHON_SCRIPT=Mandel-Browser.py

echo.
echo [================= MANDEL-BROWSER LAUNCHER ================]
echo.

REM Try to run native C executable
if exist "%NATIVE_EXE%" (
    echo [+] Native executable found: %NATIVE_EXE%
    echo [*] Launching native browser...
    echo.
    call "%NATIVE_EXE%"
    exit /b 0
) else (
    echo [!] Native .exe not found
    echo [*] Checking for Python fallback...
)

REM Check for Python script fallback
if exist "%PYTHON_SCRIPT%" (
    echo [+] Python edition found: %PYTHON_SCRIPT%
    echo [*] Launching Python GUI browser...
    echo.
    python "%PYTHON_SCRIPT%"
    exit /b %errorlevel%
) else (
    echo [ERROR] Neither native .exe nor Python script found!
    echo [!] Please run: build.bat
    exit /b 1
)
