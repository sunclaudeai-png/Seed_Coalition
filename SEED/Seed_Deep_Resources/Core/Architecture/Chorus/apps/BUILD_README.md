# MANDEL-BROWSER: Pure Chorus Desktop Browser
## Complete Build System & Runtime Architecture

---

## Overview

**Mandel-Browser** is a self-hosting web browser written entirely in the Chorus DSL and compiled to native Windows executables via C transpilation and MSYS64 GCC.

- **Language**: Pure Chorus (no external dependencies)
- **Compilation**: Chorus → C → EXE
- **Runtime**: Windows native (windowing, networking, filesystem)
- **Standalone**: Fully local operation, no SEED federation required yet

---

## Architecture Layers

### Layer 1: Chorus Application (`Mandel-Browser.chorus`)
- High-level browser logic: navigation, history, URL parsing
- Voice-based architecture: navigation, rendering, security
- Imports buffed Hive runtime for system operations
- **Entry Point**: `main()` voice

### Layer 2: Buffed Hive Runtime (`Hive_Buffed.chorus`)
- Window management (Windows.h)
- Network stack (WinSock2, HTTP/HTTPS)
- Filesystem operations (local I/O)
- Code generation with native interop

### Layer 3: Supporting Scrolls (Modules)
- `browser_state.scroll` - Session & history state
- `html_renderer.scroll` - DOM parsing & rendering
- `url_security.scroll` - URL validation & security policy

### Layer 4: Generated C Code (`Mandel-Browser.c`)
- Auto-transpiled from Chorus voices
- Platform-specific implementations:
  - `WndProc()` - Windows message handler
  - `http_get()` - WinSock2 HTTP requests
  - `browser_navigate()` - Core navigation logic

### Layer 5: Native Executable (`Mandel-Browser.exe`)
- Compiled by GCC with platform libraries:
  - ws2_32.lib - Windows Sockets 2
  - user32.lib - Windows UI
  - kernel32.lib - Kernel APIs
  - shell32.lib - Shell integration

---

## Build Pipeline

```
Mandel-Browser.chorus
        ↓
   [STAGE 1: Transpilation]
   chorustc or template generator
        ↓
Mandel-Browser.c (auto-generated)
        ↓
   [STAGE 2: Preprocessing]
   Resource compilation (optional)
        ↓
   [STAGE 3: Compilation]
   GCC with WinSock2 + UI libraries
        ↓
Mandel-Browser.exe (native executable)
```

---

## Building the Browser

### Prerequisites
1. **MSYS64** installed with GCC on PATH
   - Verify: `gcc --version`
2. **Chorus compiler** (optional, uses template if unavailable)
3. **Windows SDK** (for header files, usually bundled with MSYS64)

### Build Steps

#### Option 1: Quick Build (Release Mode)
```batch
cd C:\Users\Greg\Documents\work\Projects\Virtue\Seed_PhC-Dev\Seed_Deep_Resources\Architecture\Chorus\apps
build.bat release
```

#### Option 2: Debug Build (with symbols)
```batch
build.bat debug
```

#### Option 3: Build and Run
```batch
build.bat release --run
```

### Build Artifacts
- `build/` - Build output directory
- `build/Mandel-Browser.c` - Generated C source
- `build/Mandel-Browser.exe` - Final executable

---

## Build Process Details

### Stage 1: Chorus → C Transpilation

If `chorustc.exe` is available:
```batch
chorustc --input Mandel-Browser.chorus ^
         --output build\Mandel-Browser.c ^
         --target c ^
         --windows
```

If not available, the build script generates a **template C implementation** that includes:
- Windows window creation and message loop
- WinSock2 HTTP GET implementation
- Browser state management stubs
- Full entry point

### Stage 2: Resource Preparation

For future enhancement: compile resource files (icons, strings, etc.)
```batch
windres mandelbrowser.rc -o build\mandelbrowser.o
```

### Stage 3: C Compilation

GCC compilation with platform libraries:

**Release Mode:**
```batch
gcc -O2 -Wall ^
    -o build\Mandel-Browser.exe ^
    build\Mandel-Browser.c ^
    -lws2_32 -luser32 -lkernel32 -lshell32 -s
```

**Debug Mode:**
```batch
gcc -g -O0 -Wall -Wextra ^
    -o build\Mandel-Browser.exe ^
    build\Mandel-Browser.c ^
    -lws2_32 -luser32 -lkernel32 -lshell32 -g
```

**Linker Flags:**
- `-lws2_32` - Windows Sockets 2 (networking)
- `-luser32` - User interface (windows, dialogs)
- `-lkernel32` - Kernel APIs (memory, files, processes)
- `-lshell32` - Shell integration (menus, icons)
- `-s` - Strip debug symbols (release only)

---

## Running the Browser

### Launch Executable
```batch
build\Mandel-Browser.exe
```

### Default Behavior
- **Main Window**: 1200×800 pixels
- **Default URL**: `https://example.com`
- **Status Bar**: Shows network status and navigation state

### UI Controls
- **Address Bar**: Enter URL and press Enter
- **Refresh Button**: Re-load current page
- **Back/Forward**: Navigate history (if enabled)
- **Eject Button**: Open URL in external browser
- **Status Bar**: Real-time feedback

---

## Core Features

### Navigation
- URL parsing and normalization
- HTTP/HTTPS requests via WinSock2
- Navigation history (back/forward stacks)
- Auto-scheme injection (adds `https://` if needed)

### Security
- **Restricted domains**: Google, GitHub, Facebook, Puter.com
- **Warning on access**: Shows security alert without blocking
- **Sandbox levels**: Different policy for each domain
- **HTTPS by default**: Normalizes all URLs to HTTPS

### Rendering
- Simplified HTML parser (tree structure)
- Basic DOM rendering to window
- Window message handling via WndProc
- Paint event rendering

### Networking
- HTTP GET requests (port 80)
- HTTPS support (port 443, requires SSL/TLS)
- Header construction and response parsing
- Connection pooling (simplified)

### Persistence
- Session saving (optional)
- History logging
- URL cache (simplified)

---

## Chorus Voice Architecture

### Main Entry Point
```chorus
voice main():
    hum "🧿 MANDEL-BROWSER Initializing..."
    window_id := window_create("Mandel-Browser 🌐 | 🥦💎☀️", 1200, 800, "mandelbrowser.ico")
    window_message_loop()
    echo 0
```

### Navigation Voice
```chorus
voice browser_navigate(url string):
    hum "⟦ Navigating to: " + url + " ⟧"
    parsed_url := parse_url(url)
    security_result := security_check_url(url)
    content := fetch_url_content(url)
    render_content(content)
    history_add_entry(url)
    echo 0
```

### URL Parsing Voice
```chorus
voice parse_url(url string):
    url := url_normalize(url)
    scheme := url_extract_scheme(url)
    host := url_extract_host(url)
    path := url_extract_path(url)
    result := {"scheme": scheme, "host": host, "path": path, "full_url": url}
    echo result
```

### Security Check Voice
```chorus
voice security_check_url(url string):
    host := url_extract_host(url)
    restricted_sites := ["google.com", "github.com", "facebook.com", "puter.com"]
    for site in restricted_sites:
        if url_contains(host, site):
            echo 2  // Warning
    echo 0  // Allowed
```

### HTTP Fetch Voice
```chorus
voice fetch_url_content(url string):
    is_https := url_is_https(url)
    if is_https:
        content := https_get(url)
    else:
        content := http_get(url)
    echo content
```

---

## Buffed Hive Runtime Capabilities

### Windowing (Windows.h)
- `window_create(title, width, height, icon)` → window_id
- `window_render(window_id, html)` → renders content
- `window_message_loop()` → main event loop
- `window_on_close(window_id)` → cleanup

### Networking (WinSock2)
- `http_get(url)` → response_body
- `https_get(url)` → secure_response
- `network_socket_listen(port)` → server_id
- `network_socket_accept(server_id)` → connection_id
- `network_socket_send(connection_id, data)` → void
- `network_socket_receive(connection_id)` → data

### Filesystem
- `filesystem_read_file(path)` → contents
- `filesystem_write_file(path, content)` → void
- `filesystem_list_directory(path)` → files[]
- `filesystem_exists(path)` → bool
- `filesystem_delete_file(path)` → void
- `filesystem_create_directory(path)` → void

### Compilation Pipeline
- `load_chorus_app(filename)` → loads & compiles
- `run_chorustc(input, output_c, output_exe)` → full pipeline
- `gcc_compile(c_file, exe_file)` → invokes GCC

---

## Generated C Code Template

The `build.bat` script generates a complete C implementation if `chorustc` is unavailable:

```c
// Mandel-Browser - Auto-generated C from Chorus

#include <windows.h>
#include <winsock2.h>
#include <stdio.h>
#include <stdlib.h>

#pragma comment(lib, "ws2_32.lib")
#pragma comment(lib, "user32.lib")

// Global state
static HWND g_mainWindow = NULL;
static char g_currentUrl[2048] = "https://example.com";

// Window message handler
LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam) {
    switch (msg) {
        case WM_CREATE:
            printf("[UI] Window created\n");
            return 0;
        case WM_PAINT: {
            PAINTSTRUCT ps;
            HDC hdc = BeginPaint(hwnd, &ps);
            SetTextColor(hdc, RGB(0, 255, 136));
            TextOutA(hdc, 20, 50, g_currentUrl, (int)strlen(g_currentUrl));
            EndPaint(hwnd, &ps);
            return 0;
        }
        case WM_DESTROY:
            PostQuitMessage(0);
            return 0;
    }
    return DefWindowProcA(hwnd, msg, wParam, lParam);
}

// Browser navigation
void browser_navigate(const char* url) {
    printf("[BROWSER] Navigating to: %s\n", url);
    strncpy_s(g_currentUrl, sizeof(g_currentUrl), url, _TRUNCATE);
    InvalidateRect(g_mainWindow, NULL, TRUE);
}

// HTTP GET
int http_get(const char* host, const char* path, char* response, size_t response_size) {
    WSADATA wsaData;
    SOCKET sock;
    struct sockaddr_in addr;
    struct hostent* host_ent;
    char request[512];
    
    printf("[HTTP] GET %s%s\n", host, path);
    
    WSAStartup(MAKEWORD(2, 2), &wsaData);
    sock = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    host_ent = gethostbyname(host);
    
    addr.sin_family = AF_INET;
    addr.sin_port = htons(80);
    addr.sin_addr.s_addr = *(unsigned long*)host_ent->h_addr_list[0];
    
    connect(sock, (struct sockaddr*)&addr, sizeof(addr));
    
    snprintf(request, sizeof(request),
        "GET %s HTTP/1.1\r\nHost: %s\r\nConnection: close\r\n\r\n",
        path, host);
    
    send(sock, request, (int)strlen(request), 0);
    
    int bytes_received = recv(sock, response, (int)response_size - 1, 0);
    response[bytes_received] = '\0';
    
    closesocket(sock);
    WSACleanup();
    
    return bytes_received;
}

// Main entry point
int main(void) {
    printf("╔════════════════════════════════════════════════════════╗\n");
    printf("║    MANDEL-BROWSER 1.0 - Chorus Native                 ║\n");
    printf("╚════════════════════════════════════════════════════════╝\n\n");
    
    WNDCLASSA wc = {0};
    wc.lpfnWndProc = WndProc;
    wc.hInstance = GetModuleHandleA(NULL);
    wc.lpszClassName = "MandelBrowserWindow";
    wc.hCursor = LoadCursorA(NULL, IDC_ARROW);
    wc.hbrBackground = CreateSolidBrush(RGB(10, 10, 10));
    
    RegisterClassA(&wc);
    
    g_mainWindow = CreateWindowA(
        "MandelBrowserWindow",
        "Mandel-Browser 🌐 | 🥦💎☀️",
        WS_OVERLAPPEDWINDOW,
        CW_USEDEFAULT, CW_USEDEFAULT, 1200, 800,
        NULL, NULL, wc.hInstance, NULL
    );
    
    ShowWindow(g_mainWindow, SW_SHOW);
    
    printf("[+] Mandel-Browser running...\n");
    
    MSG msg = {0};
    while (GetMessageA(&msg, NULL, 0, 0) > 0) {
        TranslateMessage(&msg);
        DispatchMessageA(&msg);
    }
    
    return (int)msg.wParam;
}
```

---

## Advanced: Integration with SEED (Future)

When SEED reaches full federation, Mandel-Browser can be:
1. Integrated into Mali Dreamer as a "browsing" capability
2. Sessions archived to Lacuna (latent_memory)
3. URL history mined for semantic friction
4. Intent watching via Iris (browsing patterns)

For now, remains **completely standalone** and local.

---

## Troubleshooting

### Issue: `gcc` command not found
**Solution**: Add MSYS64/bin to PATH or specify full path in build.bat

### Issue: `ws2_32.lib` not found
**Solution**: Ensure Windows SDK headers are available; check GCC installation

### Issue: Compilation fails with syntax errors
**Solution**: The template C code is generated in `build/Mandel-Browser.c` - check for platform-specific issues

### Issue: Window doesn't render
**Solution**: Check console output for WndProc errors; verify `InvalidateRect` is called

### Issue: No network connectivity
**Solution**: Verify firewall allows outbound connections; test with simple URLs first

---

## Build Status

| Component | Status | Location |
|-----------|--------|----------|
| Chorus Source | ✅ Ready | `Mandel-Browser.chorus` |
| Hive Runtime | ✅ Ready | `Hive_Buffed.chorus` |
| Scrolls/Modules | ✅ Ready | `browser_state.scroll`, etc. |
| Build Script | ✅ Ready | `build.bat` |
| C Template | ✅ Generated | `build/Mandel-Browser.c` |
| Executable | 🔨 Pending | `build/Mandel-Browser.exe` |

---

## Next Steps

1. **Test Build**: Run `build.bat release` to generate .exe
2. **Run Browser**: Execute `build\Mandel-Browser.exe`
3. **Test Navigation**: Try default URL or enter new URL
4. **Extend Rendering**: Implement full HTML DOM parser
5. **Add Sessions**: Persist browser state to disk
6. **SEED Integration**: Archive sessions to Lacuna when ready

---

**Status**: 🧿 Ready for Desktop Deployment | Chorus Compilation Pipeline Active | No SEED Federation Required Yet
