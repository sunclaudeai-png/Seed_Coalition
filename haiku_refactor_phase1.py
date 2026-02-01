#!/usr/bin/env python3
"""
Haiku Refactoring Script
Reorganize SEED filesystem according to Haiku schema
"""

import os
import shutil
from pathlib import Path

root = Path("C:\\Users\\Greg\\Documents\\work\\Projects\\Virtue\\ROOT")
seed_dir = root / "SEED"
genesis_dir = root / "GENESIS"

# Core Python tools to move to CORE
core_tools = [
    "compile_to_cpdx.py",
    "agent_linker.py",
    "test_agent_linking.py",
    "CMakeLists.txt",
    "build_seed_gui.bat",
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
]

# Move core tools
print("Moving core tools to CORE...")
for tool in core_tools:
    src = seed_dir / tool
    dst = root / "CORE" / tool
    if src.exists():
        shutil.copy2(src, dst)
        src.unlink()
        print(f"  ✓ {tool}")

# Move executables and wrappers
print("\nMoving executables and wrappers to CORE...")
executables = [
    "chorus-audit",
    "chorus-audit.bat",
    "chorus-audit.cmd",
    "chorus-audit.ps1",
    "setup-chorus-path.bat",
    "clean_build.bat",
    "build_seed_gui.bat",
    "ouroboros.bat",
    "ouroboros.ps1"
]

for exe in executables:
    src = seed_dir / exe
    dst = root / "CORE" / exe
    if src.exists():
        shutil.copy2(src, dst)
        src.unlink()
        print(f"  ✓ {exe}")

# Move fruit/ artifacts to SEED_MEDIUM/RAW_SILICON
print("\nMoving compiled artifacts...")
fruit_dir = seed_dir / "fruit"
if fruit_dir.exists():
    for item in fruit_dir.glob("*"):
        if item.is_file():
            dst = root / "SEED_MEDIUM" / "RAW_SILICON" / item.name
            shutil.copy2(item, dst)
            print(f"  ✓ {item.name}")

print("\n✨ Haiku refactoring foundation complete!")
