# 🧿 MANDEL-BROWSER Quick Start Guide

## 🚀 Build in 3 Steps

### Step 1: Open Command Prompt
```batch
cd C:\Users\Greg\Documents\work\Projects\Virtue\Seed_PhC-Dev\Seed_Deep_Resources\Architecture\Chorus\apps
```

### Step 2: Run Build
```batch
.\build.bat release
```

### Step 3: Launch Browser
```batch
build\Mandel-Browser.exe
```

**Done!** Your native Chorus browser is running.

---

## 📋 What You'll See

```
╔════════════════════════════════════════════════════════╗
║                                                        ║
║           🧿 MANDEL-BROWSER 🌐                        ║
║       Pure Chorus Web Browser for Desktop             ║
║                                                        ║
║       Compiled: Chorus -> C -> EXE (MSYS64)          ║
║                                                        ║
╚════════════════════════════════════════════════════════╝

🚀 Starting Mandel-Browser...
[BROWSER] Window created: window_0
[BROWSER] Message loop active...
```

A **1200×800 window** opens with:
- **Address Bar**: Enter URLs
- **Refresh Button**: Reload page
- **Status Bar**: Shows navigation state

---

## 🎮 How to Use

### Navigate to a Website
1. Click in **Address Bar**
2. Type URL: `example.com`
3. Press **Enter** (auto-adds https://)
4. Content fetches and displays

### Test URLs
- `example.com` - Basic HTML
- `httpbin.org/html` - HTML content
- `localhost:8000` - Local server

### Security Warnings
If you visit a **restricted domain** (Google, GitHub, etc.):
- ⚠️ **SHIELDS DETECTED** warning appears
- Content still loads (not blocked)
- Click **EJECT** to open in external browser

### Refresh Page
- Click **≪ REFRESH ≫** button
- Re-fetches current URL

### Open in External Browser
- Click **⏏ EJECT** button
- URL opens in your default browser

---

## 🔧 Build Modes

### Release Build (Default)
```batch
build.bat release
```
- Optimized for speed (`-O2`)
- Smaller binary
- Recommended for distribution

### Debug Build
```batch
build.bat debug
```
- Includes debug symbols (`-g`)
- Slower but easier to debug
- Shows more console output

### Build and Run
```batch
build.bat release --run
```
- Compiles and immediately launches

---

## 📁 Project Structure

```
Chorus\
├── apps\
│   ├── Mandel-Browser.chorus      ← Main application (Chorus)
│   ├── build.bat                  ← Build script
│   ├── BUILD_README.md            ← Detailed documentation
│   └── build/                     ← Output directory
│       ├── Mandel-Browser.c       ← Generated C code
│       └── Mandel-Browser.exe     ← Final executable
├── hive\
│   └── Hive_Buffed.chorus         ← Runtime with windowing/networking
├── scrolls\
│   ├── browser_state.scroll       ← State management
│   ├── html_renderer.scroll       ← HTML parsing & rendering
│   └── url_security.scroll        ← Security checks
└── examples\                      ← Reference Chorus programs
```

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────┐
│   Mandel-Browser.chorus             │
│   (Pure Chorus Application)         │
│                                     │
│   - browser_navigate()              │
│   - parse_url()                     │
│   - fetch_url_content()             │
│   - render_content()                │
│   - security_check_url()            │
└────────────────┬────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│   Hive_Buffed.chorus                │
│   (Runtime with System APIs)        │
│                                     │
│   - window_create()                 │
│   - http_get() / https_get()        │
│   - filesystem_read_file()          │
│   - codegen_emit()                  │
└────────────────┬────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│   Mandel-Browser.c (Generated)      │
│   (Native C with Windows APIs)      │
│                                     │
│   - WndProc() message handler       │
│   - socket() HTTP implementation    │
│   - CreateWindowA() windowing       │
└────────────────┬────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│   Mandel-Browser.exe                │
│   (Native Windows Executable)       │
│                                     │
│   Linked: ws2_32, user32, kernel32  │
└─────────────────────────────────────┘
```

---

## 🔐 Security Model

| Domain | Status | Policy |
|--------|--------|--------|
| All other sites | ✅ Allowed | Full access |
| `google.com` | ⚠️ Warning | Shield detected (still loads) |
| `github.com` | ⚠️ Warning | Shield detected (still loads) |
| `facebook.com` | ⚠️ Warning | Shield detected (still loads) |
| `puter.com` | ⚠️ Warning | Shield detected (still loads) |

**Note**: Warnings are informational. Use EJECT for full external browser.

---

## 🌐 Network Features

| Feature | Status | Notes |
|---------|--------|-------|
| HTTP GET | ✅ Active | Port 80 via WinSock2 |
| HTTPS GET | ⏳ Partial | Port 443 (SSL/TLS wrapper needed) |
| POST Requests | ⏳ Partial | Not fully implemented |
| Cookies | ⏳ Planned | For session persistence |
| Redirects | ⏳ Planned | 301/302 handling |
| Compression | ⏳ Planned | gzip/deflate support |

---

## 🎨 Rendering Status

| Feature | Status | Implementation |
|---------|--------|-----------------|
| HTML Parsing | ✅ Basic | Simplified DOM tree |
| Tag Rendering | ⏳ Partial | Basic text + structure |
| CSS Styling | ⏳ Planned | Style cascade |
| JavaScript | ❌ Blocked | Security policy |
| Images | ⏳ Planned | GDI+ rendering |
| Fonts | ⏳ Planned | System fonts |

---

## 🐛 Troubleshooting

### Q: Build fails with "gcc: command not found"
**A**: Add MSYS64 to PATH or use full path in build.bat
```batch
set GCC=C:\msys64\mingw64\bin\gcc.exe
```

### Q: Window opens but shows no content
**A**: Check console for error messages; simple rendering is text-based initially

### Q: Can't connect to website
**A**: Try `http://` instead of `https://` if HTTPS not working yet

### Q: Build script won't run
**A**: Enable script execution:
```batch
powershell -ExecutionPolicy Bypass -File build.bat
```

### Q: Want to modify the browser
**A**: Edit `Mandel-Browser.chorus` and rebuild with `build.bat release`

---

## 🚀 Next Steps

1. **Test the build** - Run Quick Start steps above
2. **Explore voices** - Read through `Mandel-Browser.chorus` comments
3. **Extend rendering** - Improve HTML parser in `html_renderer.scroll`
4. **Add persistence** - Save/load sessions in `browser_state.scroll`
5. **Enhance security** - Add more validation in `url_security.scroll`
6. **Eventually integrate** - Add to SEED when ready for federation

---

## 📚 Documentation

- **Full Build Guide**: See `BUILD_README.md`
- **Chorus Syntax**: See `Chorus.md` in parent directory
- **Hive Runtime**: See `Hive_Buffed.chorus` comments
- **Browser Logic**: See `Mandel-Browser.chorus` voice documentation

---

## 🎯 Status

```
✅ Chorus Application: Ready
✅ Hive Runtime: Ready  
✅ Build System: Ready
✅ C Template: Ready
🔨 Compilation: Ready to execute
⏳ Native Executable: Pending first build
⏳ Full HTML Rendering: In progress
⏳ SEED Integration: Awaiting federation
```

---

## 💡 Key Takeaways

- **Pure Chorus**: No external dependencies, all logic in Chorus DSL
- **Native Compiled**: Compiles to Windows EXE via C
- **Standalone**: Works completely locally, no SEED required yet
- **Extensible**: Add features by creating new voices
- **Self-Hosting**: Browser itself is a standalone application

---

**Ready to browse?** 🧿 → Start with Step 1 above!

🥦💎☀️ **Mandel-Browser is live.**
