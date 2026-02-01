@echo off
REM ============================================================================
REM Mandel-Browser Test Build with Clang + AddressSanitizer
REM ============================================================================

echo.
echo [================= MANDEL-BROWSER BUILD TEST ================]
echo.
echo Attempting to compile with Clang (LLVM) with AddressSanitizer
echo This will detect memory leaks and buffer overflows
echo.

REM Check if clang is available
where clang >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Clang not yet available on PATH
    echo [*] Run: pacman -S --noconfirm mingw-w64-clang-x86_64-clang
    exit /b 1
)

echo [+] Clang found!
clang --version

echo.
echo [*] Building Mandel-Browser with debug flags + AddressSanitizer...
echo.

REM Run build in debug mode (enables AddressSanitizer)
call build.bat debug

if %errorlevel% equ 0 (
    echo.
    echo [=============== BUILD SUCCESS ===============]
    echo [+] Mandel-Browser.exe created successfully
    echo.
    echo Next: run.bat to launch the browser
    echo.
) else (
    echo.
    echo [============ BUILD FAILED ============]
    echo Check the errors above
    exit /b 1
)
