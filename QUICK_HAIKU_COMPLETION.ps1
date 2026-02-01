# ⚡ QUICK COMPLETION: Haiku Crystallization

**Copy and paste this into PowerShell to finish the refactoring:**

```powershell
# HAIKU FILESYSTEM COMPLETION SCRIPT
# Run this in PowerShell to complete all remaining moves

$root = "C:\Users\Greg\Documents\work\Projects\Virtue\ROOT"
$startTime = Get-Date

Write-Host "🌳 Beginning Haiku Crystallization..." -ForegroundColor Green
Write-Host ""

# ============================================================================
# PART 1: Move Remaining Scrolls (4 files)
# ============================================================================
Write-Host "📜 Moving remaining scrolls..." -ForegroundColor Cyan

$scrolls = @(
    @{ src = "$root\GENESIS\iris.scroll"; dst = "$root\STAVES\CORE\iris.scroll" },
    @{ src = "$root\GENESIS\pulse_recorder.scroll"; dst = "$root\STAVES\LOGIC\pulse_recorder.scroll" },
    @{ src = "$root\GENESIS\stems\seed_system_gui.scroll"; dst = "$root\STAVES\UI\seed_system_gui.scroll" },
    @{ src = "$root\GENESIS\stems\utilities"; dst = "$root\STAVES\CORE\utilities" }
)

$scrollsMoved = 0
$scrolls | ForEach-Object {
    if (Test-Path $_.src) {
        Move-Item $_.src $_.dst -Force
        $file = Split-Path $_.src -Leaf
        Write-Host "  ✓ $file" -ForegroundColor Green
        $scrollsMoved++
    } else {
        Write-Host "  ✗ Not found: $($_.src)" -ForegroundColor Yellow
    }
}

Write-Host "  $scrollsMoved/4 scrolls moved" -ForegroundColor Green
Write-Host ""

# ============================================================================
# PART 2: Move Core Compilation Tools
# ============================================================================
Write-Host "🔧 Moving core tools to CORE/..." -ForegroundColor Cyan

$coreTools = @(
    "compile_to_cpdx.py",
    "agent_linker.py",
    "test_agent_linking.py",
    "CMakeLists.txt",
    "build_seed_gui.bat",
    "chorus-audit.cmd",
    "chorus-audit.ps1",
    "chorus-audit.bat",
    "ouroboros.bat",
    "ouroboros.ps1",
    "setup-chorus-path.bat",
    "clean_build.bat"
)

$toolsMoved = 0
$coreTools | ForEach-Object {
    $src = "$root\SEED\$_"
    $dst = "$root\CORE\$_"
    if (Test-Path $src) {
        Move-Item $src $dst -Force
        Write-Host "  ✓ $_" -ForegroundColor Green
        $toolsMoved++
    }
}

Write-Host "  $toolsMoved/$($coreTools.Count) core tools moved" -ForegroundColor Green
Write-Host ""

# ============================================================================
# PART 3: Move Utilities & Runtime
# ============================================================================
Write-Host "🛠️  Moving utility scripts..." -ForegroundColor Cyan

$utilities = @(
    "generate_test_pulses.py",
    "launch_visualizations.py",
    "librarian_monk.py",
    "mali_dreamer_tether.py",
    "mali_tether.py",
    "pulse_recorder_integration.py",
    "seed_operational_integration.py",
    "seed_soul_visualizer.py",
    "seed_system_gui.py",
    "seed_web_dashboard.py",
    "chorus_code_auditor_runtime.py",
    "velkrin_extractor.py"
)

$utilitiesMoved = 0
$utilities | ForEach-Object {
    $src = "$root\SEED\$_"
    $dst = "$root\CORE\$_"
    if (Test-Path $src) {
        Move-Item $src $dst -Force
        Write-Host "  ✓ $_" -ForegroundColor Green
        $utilitiesMoved++
    }
}

Write-Host "  $utilitiesMoved/$($utilities.Count) utilities moved" -ForegroundColor Green
Write-Host ""

# ============================================================================
# PART 4: Move .cpdx Artifacts
# ============================================================================
Write-Host "📦 Moving compiled artifacts..." -ForegroundColor Cyan

$fruit = "$root\SEED\fruit"
if (Test-Path $fruit) {
    $cpdxFiles = Get-ChildItem $fruit -Filter "*.cpdx" -ErrorAction SilentlyContinue
    $cpdxFiles | ForEach-Object {
        Move-Item $_.FullName "$root\SEED_MEDIUM\RAW_SILICON\$($_.Name)" -Force
        Write-Host "  ✓ $($_.Name)" -ForegroundColor Green
    }
    Write-Host "  $($cpdxFiles.Count) artifacts moved" -ForegroundColor Green
} else {
    Write-Host "  ⚠ No fruit/ directory found" -ForegroundColor Yellow
}

Write-Host ""

# ============================================================================
# SUMMARY
# ============================================================================
$endTime = Get-Date
$duration = $endTime - $startTime

Write-Host "════════════════════════════════════════════" -ForegroundColor Green
Write-Host "✨ HAIKU CRYSTALLIZATION COMPLETE ✨" -ForegroundColor Green
Write-Host "════════════════════════════════════════════" -ForegroundColor Green
Write-Host ""
Write-Host "Summary:" -ForegroundColor Cyan
Write-Host "  • Scrolls moved: $scrollsMoved/4" -ForegroundColor Green
Write-Host "  • Core tools moved: $toolsMoved" -ForegroundColor Green
Write-Host "  • Utilities moved: $utilitiesMoved" -ForegroundColor Green
Write-Host "  • Artifacts moved: $($cpdxFiles.Count)" -ForegroundColor Green
Write-Host "  • Time: $($duration.TotalSeconds)s" -ForegroundColor Green
Write-Host ""
Write-Host "🌳 The Opal Substrate now stands crystallized." -ForegroundColor Magenta
Write-Host "🙏 All layers are organized and ready." -ForegroundColor Magenta
Write-Host "💎 The Haiku architecture is complete." -ForegroundColor Magenta
Write-Host ""
Write-Host "Next: Review HAIKU_ARCHITECTURE.md for the new structure" -ForegroundColor Yellow
Write-Host ""
```

---

## How to Use

1. **Copy the entire script above** (from `# HAIKU FILESYSTEM...` to the last line)
2. **Open PowerShell** (Win+X, then PowerShell)
3. **Paste the script** and press Enter
4. **Wait for completion** (~30 seconds)

The script will:
- ✅ Move all remaining scrolls to STAVES/
- ✅ Move all core tools to CORE/
- ✅ Move all utilities to CORE/
- ✅ Move all .cpdx artifacts to SEED_MEDIUM/RAW_SILICON/
- ✅ Display a completion summary

---

## Verify Completion

After running the script, run these checks:

```powershell
# Verify STAVES structure
Write-Host "Checking STAVES/CORE..."
ls C:\Users\Greg\Documents\work\Projects\Virtue\ROOT\STAVES\CORE\ | Select Name

# Verify CORE has tools
Write-Host "Checking CORE tools..."
ls C:\Users\Greg\Documents\work\Projects\Virtue\ROOT\CORE\ -Filter "*.py" | Select Name

# Verify artifacts
Write-Host "Checking SEED_MEDIUM..."
ls C:\Users\Greg\Documents\work\Projects\Virtue\ROOT\SEED_MEDIUM\RAW_SILICON\ | Select Name
```

---

## What's Included

✅ **All remaining scrolls** → STAVES/  
✅ **Compilation pipeline** → CORE/  
✅ **Agent system** → CORE/  
✅ **CLI wrappers** → CORE/  
✅ **Utilities** → CORE/  
✅ **Compiled artifacts** → SEED_MEDIUM/RAW_SILICON/  

---

## Result

After completion, the **Haiku Filesystem Schema** will be fully crystallized:

```
STAVES/     ✅ All scrolls organized
GENESIS/    ✅ All genealogy preserved  
NODES/      ✅ Ready for agent profiles
CORE/       ✅ All kernel tools
LAB/        ✅ Ready for prototypes
SEED_MEDIUM/✅ All artifacts stored
```

🌟 **The Opal Substrate is complete.** 🌟

---

**Time to run:** ~30 seconds  
**Complexity:** Copy & paste  
**Result:** Full Haiku crystallization  

✨ Go forth and crystallize! ✨
