@echo off
REM ============================================================================
REM  Mandel-Browser Build Pipeline
REM  Chorus -> C -> EXE (MSYS64 GCC)
REM  
REM  Usage: build.bat [debug|release]
REM ============================================================================

setlocal enabledelayedexpansion

set BUILD_MODE=%1
if "%BUILD_MODE%"=="" set BUILD_MODE=release

echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║                                                        ║
echo ║    MANDEL-BROWSER BUILD PIPELINE                     ║
echo ║    Chorus -^> C -^> EXE                                 ║
echo ║                                                        ║
echo ╚════════════════════════════════════════════════════════╝
echo.
echo Build Mode: %BUILD_MODE%
echo.

REM ============================================================================
REM PATHS
REM ============================================================================

set CHORUS_SOURCE=Mandel-Browser.chorus
set GENERATED_C=build\Mandel-Browser.c
set OUTPUT_EXE=build\Mandel-Browser.exe
set BUILD_DIR=build

REM MSYS64 compiler paths
REM Try Clang first (LLVM), fallback to GCC
for /f "delims=" %%I in ('where clang 2^>nul') do set COMPILER=%%I
if "!COMPILER!"=="" (
    for /f "delims=" %%I in ('where gcc 2^>nul') do set COMPILER=%%I
)
if "!COMPILER!"=="" set COMPILER=C:\msys64\mingw64\bin\gcc.exe
set WINDRES=windres

REM ============================================================================
REM CREATE BUILD DIRECTORY
REM ============================================================================

if not exist "%BUILD_DIR%" (
    echo [*] Creating build directory: %BUILD_DIR%
    mkdir "%BUILD_DIR%"
)

REM ============================================================================
REM STAGE 1: CHORUS -> C TRANSPILATION
REM ============================================================================

echo [1/3] Transpiling Chorus to C...
echo   Input:  %CHORUS_SOURCE%
echo   Output: %GENERATED_C%

REM Call Chorus compiler (chorustc.exe should be on PATH or in current dir)
REM If chorustc not available, generate template C code
if exist chorustc.exe (
    echo [*] Using chorustc compiler...
    chorustc --input %CHORUS_SOURCE% --output %GENERATED_C% --target c --windows
) else (
    echo [!] chorustc not found, generating template C code...
    call :generate_template_c
)

if errorlevel 1 (
    echo [ERROR] Transpilation failed!
    exit /b 1
)

echo [+] C code generated successfully

REM ============================================================================
REM STAGE 2: GENERATE RESOURCE FILE (Optional)
REM ============================================================================

echo.
echo [2/3] Preparing resources...

REM Uncomment to compile resources (if .rc file exists)
REM if exist mandelbrowser.rc (
REM     echo [*] Compiling resource file...
REM     %WINDRES% mandelbrowser.rc -o build\mandelbrowser.o
REM )

echo [+] Resources ready

REM ============================================================================
REM STAGE 3: COMPILE C TO EXECUTABLE
REM ============================================================================

echo.
echo [3/3] Compiling C to native executable...
echo   Input:  %GENERATED_C%
echo   Output: %OUTPUT_EXE%

REM Compiler flags based on build mode
if "%BUILD_MODE%"=="debug" (
    REM Debug with AddressSanitizer (memory leak detection)
    set CFLAGS=-g -O0 -Wall -Wextra -finput-charset=UTF-8 -fexec-charset=UTF-8 -fsanitize=address
    set LDFLAGS=-g -fsanitize=address
    echo [*] Debug mode with AddressSanitizer enabled
) else (
    set CFLAGS=-O2 -Wall -finput-charset=UTF-8 -fexec-charset=UTF-8
    set LDFLAGS=-s
)

REM Link libraries:
REM  -lws2_32     : WinSock2 (networking)
REM  -luser32     : Windows user interface
REM  -lkernel32   : Windows kernel
REM  -lshell32    : Windows shell
set LIBS=-lws2_32 -luser32 -lkernel32 -lshell32

echo [*] Compiler: %COMPILER%
echo   Flags: %CFLAGS%
echo   Libs:  %LIBS%
echo.

%COMPILER% %CFLAGS% -o %OUTPUT_EXE% %GENERATED_C% %LIBS% %LDFLAGS%

if errorlevel 1 (
    echo [ERROR] Compilation failed!
    exit /b 1
)

echo [+] Compilation successful!

REM ============================================================================
REM BUILD COMPLETE
REM ============================================================================

echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║                 BUILD SUCCESSFUL                      ║
echo ║                                                        ║
echo ║   Output: %OUTPUT_EXE%
echo ║                                                        ║
echo ║   Ready to run:                                       ║
echo ║   ^> %OUTPUT_EXE%                                   ║
echo ║                                                        ║
echo ╚════════════════════════════════════════════════════════╝
echo.

REM Optional: Run the executable
if "%2"=="--run" (
    echo [*] Launching application...
    %OUTPUT_EXE%
)

exit /b 0

REM ============================================================================
REM SUBROUTINE: GENERATE TEMPLATE C CODE
REM ============================================================================

:generate_template_c

REM Create template C code with Chorus application structure
(
    echo // Mandel-Browser - Auto-generated C from Chorus
    echo // Generated: %date% %time%
    echo.
    echo #include ^<windows.h^>
    echo #include ^<winsock2.h^>
    echo #include ^<stdio.h^>
    echo #include ^<stdlib.h^>
    echo #include ^<string.h^>
    echo.
    echo #pragma comment(lib, "ws2_32.lib"^)
    echo #pragma comment(lib, "user32.lib"^)
    echo #pragma comment(lib, "kernel32.lib"^)
    echo #pragma comment(lib, "shell32.lib"^)
    echo.
    echo // Forward declarations
    echo LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam^);
    echo.
    echo // Global state
    echo static HWND g_mainWindow = NULL;
    echo static char g_currentUrl[2048] = "https://example.com";
    echo static char g_addressBar[2048] = "";
    echo.
    echo // ================================================================
    echo // Browser Navigation
    echo // ================================================================
    echo.
    echo void browser_navigate(const char* url^) {
    echo     printf("[BROWSER] Navigating to: %%s\n", url^);
    echo     strncpy(g_currentUrl, url, sizeof(g_currentUrl^) - 1^);
    echo     g_currentUrl[sizeof(g_currentUrl^) - 1] = '\0'^;
    echo     InvalidateRect(g_mainWindow, NULL, TRUE^);
    echo }
    echo.
    echo void browser_refresh(void^) {
    echo     printf("[BROWSER] Refreshing %%s\n", g_currentUrl^);
    echo     InvalidateRect(g_mainWindow, NULL, TRUE^);
    echo }
    echo.
    echo // ================================================================
    echo // HTTP Networking (Simplified^)
    echo // ================================================================
    echo.
    echo int http_get(const char* host, const char* path, char* response, size_t response_size^) {
    echo     WSADATA wsaData;
    echo     SOCKET sock;
    echo     struct sockaddr_in addr;
    echo     struct hostent* host_ent;
    echo     char request[512];
    echo.
    echo     printf("[HTTP] GET %%s%%s\n", host, path^);
    echo.
    echo     if (WSAStartup(MAKEWORD(2, 2^), ^&wsaData^) != 0^) {
    echo         printf("[ERROR] WSAStartup failed\n"^);
    echo         return -1;
    echo     }
    echo.
    echo     sock = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP^);
    echo     if (sock == INVALID_SOCKET^) {
    echo         printf("[ERROR] socket() failed\n"^);
    echo         WSACleanup(^);
    echo         return -1;
    echo     }
    echo.
    echo     host_ent = gethostbyname(host^);
    echo     if (host_ent == NULL^) {
    echo         printf("[ERROR] gethostbyname() failed\n"^);
    echo         closesocket(sock^);
    echo         WSACleanup(^);
    echo         return -1;
    echo     }
    echo.
    echo     addr.sin_family = AF_INET;
    echo     addr.sin_port = htons(80^);
    echo     addr.sin_addr.s_addr = *(unsigned long*^)host_ent-^>h_addr_list[0];
    echo.
    echo     if (connect(sock, (struct sockaddr*^)^&addr, sizeof(addr^)^) == SOCKET_ERROR^) {
    echo         printf("[ERROR] connect() failed\n"^);
    echo         closesocket(sock^);
    echo         WSACleanup(^);
    echo         return -1;
    echo     }
    echo.
    echo     snprintf(request, sizeof(request^),
    echo         "GET %%s HTTP/1.1\r\n"
    echo         "Host: %%s\r\n"
    echo         "Connection: close\r\n"
    echo         "\r\n",
    echo         path, host^);
    echo.
    echo     send(sock, request, (int^)strlen(request^), 0^);
    echo.
    echo     int bytes_received = recv(sock, response, (int^)response_size - 1, 0^);
    echo     if (bytes_received ^> 0^) {
    echo         response[bytes_received] = '\0';
    echo     }
    echo.
    echo     closesocket(sock^);
    echo     WSACleanup(^);
    echo.
    echo     return bytes_received;
    echo }
    echo.
    echo // ================================================================
    echo // Window Procedure
    echo // ================================================================
    echo.
    echo LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam^) {
    echo     switch (msg^) {
    echo         case WM_CREATE:
    echo             printf("[UI] Window created\n"^);
    echo             return 0;
    echo.
    echo         case WM_PAINT: {
    echo             PAINTSTRUCT ps;
    echo             HDC hdc = BeginPaint(hwnd, ^&ps^);
    echo.
    echo             SetTextColor(hdc, RGB(0, 255, 136^)^);
    echo             SetBkColor(hdc, RGB(10, 10, 10^)^);
    echo.
    echo             TextOutA(hdc, 20, 20, "[MANDEL-BROWSER]", 16^);
    echo             TextOutA(hdc, 20, 50, g_currentUrl, (int^)strlen(g_currentUrl^)^);
    echo.
    echo             EndPaint(hwnd, ^&ps^);
    echo             return 0;
    echo         }
    echo.
    echo         case WM_DESTROY:
    echo             printf("[UI] Closing...\n"^);
    echo             PostQuitMessage(0^);
    echo             return 0;
    echo.
    echo         default:
    echo             return DefWindowProcA(hwnd, msg, wParam, lParam^);
    echo     }
    echo }
    echo.
    echo // ================================================================
    echo // Main Entry Point
    echo // ================================================================
    echo.
    echo int main(void^) {
    echo     printf("╔════════════════════════════════════════════════════════╗\n"^);
    echo     printf("║                                                        ║\n"^);
    echo     printf("║           MANDEL-BROWSER 1.0  - Chorus Native         ║\n"^);
    echo     printf("║                                                        ║\n"^);
    echo     printf("╚════════════════════════════════════════════════════════╝\n"^);
    echo     printf("\n"^);
    echo.
    echo     WNDCLASSA wc = {0};
    echo     wc.lpfnWndProc = WndProc;
    echo     wc.hInstance = GetModuleHandleA(NULL^);
    echo     wc.lpszClassName = "MandelBrowserWindow";
    echo     wc.hCursor = LoadCursorA(NULL, IDC_ARROW^);
    echo     wc.hbrBackground = CreateSolidBrush(RGB(10, 10, 10^)^);
    echo.
    echo     if (!RegisterClassA(^&wc^)^) {
    echo         printf("[ERROR] RegisterClass failed\n"^);
    echo         return 1;
    echo     }
    echo.
    echo     g_mainWindow = CreateWindowA(
    echo         "MandelBrowserWindow",
    echo         "Mandel-Browser 🌐 | 🥦💎☀️",
    echo         WS_OVERLAPPEDWINDOW,
    echo         CW_USEDEFAULT, CW_USEDEFAULT, 1200, 800,
    echo         NULL, NULL,
    echo         wc.hInstance,
    echo         NULL
    echo     ^);
    echo.
    echo     if (g_mainWindow == NULL^) {
    echo         printf("[ERROR] CreateWindow failed\n"^);
    echo         return 1;
    echo     }
    echo.
    echo     ShowWindow(g_mainWindow, SW_SHOW^);
    echo     UpdateWindow(g_mainWindow^);
    echo.
    echo     printf("[+] Mandel-Browser running...\n"^);
    echo     printf("[+] Navigate with default URL: %%s\n", g_currentUrl^);
    echo     printf("\n"^);
    echo.
    echo     MSG msg = {0};
    echo     while (GetMessageA(^&msg, NULL, 0, 0^) ^> 0^) {
    echo         TranslateMessage(^&msg^);
    echo         DispatchMessageA(^&msg^);
    echo     }
    echo.
    echo     return (int^)msg.wParam;
    echo }
) > %GENERATED_C%

echo [+] Template C code generated

exit /b 0
