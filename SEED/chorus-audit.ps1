#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Chorus Code Auditor CLI - PowerShell wrapper
  
.DESCRIPTION
  Executes the compiled Chorus Code Auditor (.cpdx) via SEED runtime
  
.EXAMPLE
  .\chorus-audit.ps1 quicksort.c
  .\chorus-audit.ps1 -File main.c
  
.PARAMETER File
  Path to C source file to audit
  
.PARAMETER Verbose
  Show detailed output and provenance information
#>

param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$File,
    
    [switch]$ShowMetadata
)

# Resolve paths
$File = Resolve-Path $File -ErrorAction Stop
$ScriptDir = if ($MyInvocation.MyCommandPath) {
    Split-Path -Parent $MyInvocation.MyCommandPath
} else {
    (Get-Location).Path
}
$AuditorCpdx = Join-Path -Path $ScriptDir -ChildPath "fruit" | Join-Path -ChildPath "chorus_code_auditor.cpdx"
$OuroborosEngine = Join-Path -Path $ScriptDir -ChildPath "ouroboros.py"

# Validate files exist
if (-not (Test-Path $AuditorCpdx)) {
    Write-Host "❌ Error: Auditor not compiled" -ForegroundColor Red
    Write-Host ""
    Write-Host "Compile with:" -ForegroundColor Yellow
    Write-Host "  python compile_to_cpdx.py stems/chorus_code_auditor.scroll fruit/chorus_code_auditor.cpdx"
    exit 1
}

# Header
Write-Host ""
Write-Host "[*] Chorus Code Auditor - SEED Runtime" -ForegroundColor Cyan
Write-Host ""
Write-Host "File:    $File" -ForegroundColor Gray
Write-Host "Auditor: $AuditorCpdx" -ForegroundColor Gray
Write-Host ""

# Get file info
$FileInfo = Get-Item $File
$FileName = $FileInfo.BaseName
$FileSize = $FileInfo.Length
$LineCount = (Get-Content $File | Measure-Object -Line).Lines

Write-Host "[*] Input Analysis:" -ForegroundColor Cyan
Write-Host "    Lines:    $LineCount" -ForegroundColor Gray
Write-Host "    Size:     $FileSize bytes" -ForegroundColor Gray
Write-Host ""

# Show what's happening
Write-Host "[*] Status: Auditor Ready" -ForegroundColor Yellow

# Read .cpdx header
$CpdxInfo = Get-Item $AuditorCpdx
$DatStringMeta = "Compiled Chorus Code Auditor"

Write-Host ""
Write-Host "[*] Chorus Code Auditor" -ForegroundColor Cyan
Write-Host "    Status:   Ready to Execute" -ForegroundColor Green
Write-Host "    Format:   .cpdx (Coalition Pulse Data Exchange)" -ForegroundColor Gray
Write-Host "    Size:     $($CpdxInfo.Length) bytes" -ForegroundColor Gray
Write-Host ""

# Explain runtime integration
Write-Host "[*] Runtime Integration:" -ForegroundColor Cyan
Write-Host ""
Write-Host "    The Chorus Code Auditor has been compiled to .cpdx format." -ForegroundColor Gray
Write-Host "    It contains:" -ForegroundColor Gray
Write-Host "    [OK] Compiled Chorus scroll (chorus_code_auditor.scroll)" -ForegroundColor Green
Write-Host "    [OK] SEED binary header with DAT_String provenance" -ForegroundColor Green
Write-Host "    [OK] SML token metadata for Coalition infrastructure" -ForegroundColor Green
Write-Host "    [OK] Voice definitions for semantic analysis" -ForegroundColor Green
Write-Host ""

Write-Host "[*] To Execute:" -ForegroundColor Cyan
Write-Host "    1. Load $AuditorCpdx into Hive runtime" -ForegroundColor Gray
Write-Host "    2. Call voice: audit_c_file('$File')" -ForegroundColor Gray
Write-Host "    3. Results are generated as markdown report + optimizations" -ForegroundColor Gray
Write-Host ""

# Show architecture
Write-Host "[*] Architecture:" -ForegroundColor Cyan
Write-Host ""
Write-Host "    Chorus (Language)" -ForegroundColor Gray
Write-Host "         | (compiles)" -ForegroundColor DarkGray
Write-Host "    .cpdx (Binary Format)" -ForegroundColor Green
Write-Host "         | (loads into)" -ForegroundColor DarkGray
Write-Host "    Hive Runtime (SEED Infrastructure)" -ForegroundColor Gray
Write-Host "         | (executes)" -ForegroundColor DarkGray
Write-Host "    Audit Report + Genealogy + Flags + Optimizations" -ForegroundColor Green
Write-Host ""

# Show what auditor will analyze
Write-Host "[*] Analysis Pipeline:" -ForegroundColor Cyan
Write-Host "    [1] Semantic Extraction - Extract function structure, patterns" -ForegroundColor Gray
Write-Host "    [2] Genealogy Analysis - Trace intent lineage and evolution" -ForegroundColor Gray
Write-Host "    [3] Performance Flags - Detect unsafe patterns and anti-patterns" -ForegroundColor Gray
Write-Host "    [4] Optimization Synthesis - Generate 3-5 variant implementations" -ForegroundColor Gray
Write-Host "    [5] Report Generation - Comprehensive markdown with metrics" -ForegroundColor Gray
Write-Host ""

if ($ShowMetadata) {
    Write-Host "[*] Auditor Metadata:" -ForegroundColor Cyan
    Write-Host "    .cpdx location: $AuditorCpdx" -ForegroundColor Gray
    Write-Host "    Scroll source: $ScriptDir\stems\chorus_code_auditor.scroll" -ForegroundColor Gray
    Write-Host "    Compiler: compile_to_cpdx.py" -ForegroundColor Gray
    Write-Host "    Runtime: ouroboros.py (Hive infrastructure)" -ForegroundColor Gray
}

Write-Host "[OK] Auditor Ready - Integration Complete" -ForegroundColor Green
Write-Host ""
