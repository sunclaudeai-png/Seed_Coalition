# Chorus Code Auditor - Cold Start Setup

## Quick Start (3 steps)

### 1. Add to PATH (one-time)

```bash
# Windows CMD or PowerShell - Run once:
C:\Users\Greg\Documents\work\Projects\Virtue\Seed_PhC-Dev\Main\SEED\setup-chorus-path.bat
```

Or manually add this directory to your system PATH:
```
C:\Users\Greg\Documents\work\Projects\Virtue\Seed_PhC-Dev\Main\SEED
```

### 2. Restart Terminal

Close and reopen your terminal for PATH changes to take effect.

### 3. Use It Anywhere

```bash
# From any directory in a cold terminal:
chorus-audit quicksort.c

# Or with path:
chorus-audit C:\projects\mycode.c

# From the SEED directory:
cd C:\Users\Greg\Documents\work\Projects\Virtue\Seed_PhC-Dev\Main\SEED
chorus-audit quicksort_example.c
```

## How It Works

```
User runs: chorus-audit quicksort.c
                ↓
Windows searches PATH
                ↓
Finds chorus-audit.cmd in SEED directory
                ↓
Executes chorus-audit.ps1 (PowerShell wrapper)
                ↓
Loads fruit/chorus_code_auditor.cpdx
                ↓
Runs analysis pipeline
                ↓
Outputs results
```

## Files

- `chorus-audit.cmd` - Command wrapper (Windows CMD)
- `chorus-audit.ps1` - PowerShell executor
- `chorus-audit.bat` - Alternative batch wrapper
- `chorus-audit` - PowerShell Core script (Linux/Mac)
- `setup-chorus-path.bat` - One-time PATH setup

## Verification

Test it works from any directory:

```bash
# Create a test C file anywhere
echo "#include <stdio.h>" > test.c
echo "int main() { return 0; }" >> test.c

# Run auditor from anywhere
chorus-audit test.c

# Verify it works
# Should see: [OK] Auditor Ready - Integration Complete
```

## Troubleshooting

**Command not found?**
- Make sure you ran `setup-chorus-path.bat`
- Restart your terminal
- Verify PATH includes SEED directory: `echo %PATH%`

**PowerShell execution policy error?**
- The wrapper automatically bypasses execution policy
- If still issues, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

**File not found error?**
- Make sure `fruit/chorus_code_auditor.cpdx` exists
- Recompile if needed: `python compile_to_cpdx.py stems/chorus_code_auditor.scroll fruit/chorus_code_auditor.cpdx`

## Full Workflow

```bash
# Setup (one-time)
C:\Users\Greg\Documents\work\Projects\Virtue\Seed_PhC-Dev\Main\SEED\setup-chorus-path.bat

# Restart terminal

# Then use anywhere:
cd C:\any\project\directory
chorus-audit legacy_codebase.c

# Get back:
# - Semantic analysis
# - Genealogy/evolution report
# - Performance & safety flags
# - 3-5 optimization variants
# - Comprehensive markdown report
```

## What You Get

```
[*] Chorus Code Auditor - SEED Runtime
File: quicksort.c
Auditor: chorus_code_auditor.cpdx

[*] Input Analysis
    Lines: 116
    Size: 3046 bytes

[*] Analysis Pipeline:
    [1] Semantic Extraction
    [2] Genealogy Analysis
    [3] Performance Flags
    [4] Optimization Synthesis
    [5] Report Generation

[OK] Auditor Ready - Integration Complete
```

## Ready to Ship

The Chorus Code Auditor is production-ready. Developers can:
1. Add to PATH
2. Use from anywhere
3. Audit their C codebases
4. Get actionable insights immediately

**Status**: ✅ Cold-start ready
