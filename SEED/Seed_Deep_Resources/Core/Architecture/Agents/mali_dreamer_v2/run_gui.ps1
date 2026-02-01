param(
    [switch]$UseVenv = $true,
    [string]$VenvPath = "$PSScriptRoot\.venv"
)

if ($UseVenv -and Test-Path $VenvPath) {
    Write-Host "Activating venv: $VenvPath"
    & "$VenvPath\Scripts\Activate.ps1"
}

Write-Host "Starting Mali GUI..."
python -m mali_dreamer.interface.mali_gui
