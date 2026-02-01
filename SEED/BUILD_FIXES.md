╔═══════════════════════════════════════════════════════════════════════════════╗
║                  SEED™ GUI - BUILD FIXES APPLIED                              ║
║                                                                                 ║
║                    GXX/Compiler Issue Resolution                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝


═══════════════════════════════════════════════════════════════════════════════════
PROBLEM IDENTIFIED
═══════════════════════════════════════════════════════════════════════════════════

SYMPTOMS:
  • Application crashes with "GXX" symbols on splash screen
  • Linker error or missing symbols
  • CMake was allowing wrong compiler (g++, MSVC) instead of clang++

ROOT CAUSE:
  CMake was not explicitly forcing clang++ 21. It defaulted to whatever
  C++ compiler it found first (often g++ or MSVC), which doesn't link
  properly with Qt6 libraries compiled for clang++.


═══════════════════════════════════════════════════════════════════════════════════
FIXES APPLIED
═══════════════════════════════════════════════════════════════════════════════════

1. ✓ CMakeLists.txt - CLANG++ ENFORCEMENT
   
   Added: Explicit clang++ detection and forcing
   
   find_program(CLANGXX NAMES clang++ clang++-21)
   if(NOT CLANGXX)
       message(FATAL_ERROR "clang++ not found!")
   endif()
   set(CMAKE_CXX_COMPILER ${CLANGXX} CACHE STRING "..." FORCE)
   
   Effect: CMake now REQUIRES clang++ and fails early if not found


2. ✓ CMakeLists.txt - COMPILER FLAG IMPROVEMENTS
   
   Changed: Removed compiler ID conditionals that allowed fallback
   
   Before: if(CMAKE_CXX_COMPILER_ID MATCHES "Clang") { flags... }
   After:  (always apply flags, assume clang++)
   
   Added: Explicit linker flag for LLVM linker
   
   target_link_options(Seed_GUI PRIVATE -fuse-ld=lld)
   
   Effect: Ensures correct linker is used, prevents symbol conflicts


3. ✓ build_seed_gui.bat - COMPILER VERIFICATION
   
   Added: Early check for clang++ availability
   
   where clang++ >nul 2>&1
   if errorlevel 1 (
       [show helpful error message]
   )
   
   Effect: Fails immediately with clear message if clang++ missing


4. ✓ src/main.cpp - EXCEPTION HANDLING
   
   Added: Try/catch with error messages
   
   catch (const std::exception& e) {
       QCritical() << "Exception caught:" << e.what();
       QMessageBox::critical(...);
   }
   
   Effect: Shows what went wrong if there's a crash


5. ✓ verify_prerequisites.bat - NEW SCRIPT
   
   Purpose: Check all build prerequisites before compiling
   
   Checks:
   • CMake installed
   • Ninja installed
   • Clang++ installed (and version)
   • Qt6 installed (CMAKE_PREFIX_PATH set)
   
   Effect: Prevents builds with missing tools


6. ✓ clean_build.bat - NEW SCRIPT
   
   Purpose: Clean rebuild from scratch
   
   Does:
   • Remove old build directory
   • Verify all tools present
   • Run CMake with explicit clang++
   • Compile with Ninja
   
   Effect: Ensures fresh, correct build


═══════════════════════════════════════════════════════════════════════════════════
HOW TO BUILD NOW (CORRECT PROCESS)
═══════════════════════════════════════════════════════════════════════════════════

STEP 1: Verify Prerequisites
────────────────────────────────────────────────────────────────────────────
cd C:\Users\Greg\Documents\work\Projects\Virtue\Seed_PhC-Dev\Main\SEED
.\verify_prerequisites.bat

(If any failures, install missing tools)


STEP 2: Set Environment (If Qt6 not in PATH)
────────────────────────────────────────────────────────────────────────────
set CMAKE_PREFIX_PATH=C:\path\to\Qt6.6.0


STEP 3: Clean Build
────────────────────────────────────────────────────────────────────────────
.\clean_build.bat

(Watch for any error messages)


STEP 4: Run Executable
────────────────────────────────────────────────────────────────────────────
.\build\bin\Seed_GUI.exe


═══════════════════════════════════════════════════════════════════════════════════
WHAT IF IT STILL FAILS?
═══════════════════════════════════════════════════════════════════════════════════

Error: "clang++ not found"
Solution: Install LLVM 21
  Download from: https://releases.llvm.org/
  Ensure clang++ is in PATH
  Verify: clang++ --version

Error: "Qt6 not found"
Solution: Set CMAKE_PREFIX_PATH
  set CMAKE_PREFIX_PATH=C:\Qt\6.6.0\msvc2019_64
  (Adjust path to your Qt6 installation)

Error: "ninja not found"
Solution: Install Ninja
  Download from: https://github.com/ninja-build/ninja/releases
  Add to PATH
  Verify: ninja --version

Error: Build succeeds but executable crashes
  Check: clang++ --version (should show version 21+)
  Check: Qt6 was compiled with same compiler as your build
  Try: Run with: .\build\bin\Seed_GUI.exe (from build directory)

Linker errors about symbols:
  Problem: Compiler mismatch (Qt6 compiled with different compiler)
  Solution: Ensure clang++ 21 is being used
             Verify: clean_build.bat shows "clang++" in CMake output
             Try: Delete build directory and rebuild


═══════════════════════════════════════════════════════════════════════════════════
FILES MODIFIED
═══════════════════════════════════════════════════════════════════════════════════

MODIFIED:
  ✓ CMakeLists.txt              - Enforce clang++, improved flags
  ✓ build_seed_gui.bat          - Add compiler verification
  ✓ src/main.cpp                - Add exception handling & debug output

NEW:
  ✓ clean_build.bat             - Clean rebuild script
  ✓ verify_prerequisites.bat    - Prerequisite checker
  ✓ BUILD_FIXES.md              - This file


═══════════════════════════════════════════════════════════════════════════════════
SUCCESS INDICATORS
═══════════════════════════════════════════════════════════════════════════════════

When building correctly, you should see:

[OK] clang++ found
[OK] cmake found
[OK] ninja found
...
[*] Running CMake configuration...
[*] Configuring compiler flags for: Clang
...
[OK] Build complete!
[*] Executable: .\bin\Seed_GUI.exe

When running:
  • Splash screen appears briefly
  • Main window with 6 tabs appears
  • No crash or error dialogs
  • System health score displays in status bar
  • Time updates every 1 second


═══════════════════════════════════════════════════════════════════════════════════
NEXT STEPS
═══════════════════════════════════════════════════════════════════════════════════

1. Run: .\verify_prerequisites.bat
2. Fix any missing prerequisites
3. Run: .\clean_build.bat
4. Test: .\build\bin\Seed_GUI.exe

Once working, we can discuss the next phase!


═══════════════════════════════════════════════════════════════════════════════════
