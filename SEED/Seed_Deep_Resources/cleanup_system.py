#!/usr/bin/env python3
"""
SYSTEM CLEANUP SCRIPT
Removes unnecessary pycache, deprecated code, and cruft documentation
"""

import os
import shutil
import glob

SEED_PATH = r"C:\Users\Greg\Documents\work\Projects\Vale-Seed\Seed"

# Patterns to remove
REMOVE_PATTERNS = [
    "__pycache__",
    "*.pyc",
    "*.pyo",
    "*.tmp",
]

# Full paths to remove
REMOVE_DIRS = [
    os.path.join(SEED_PATH, "The_Vale(Deprecated)"),
    os.path.join(SEED_PATH, "Vale_ebitengine(Deprecated)"),
]

# Documentation files to consolidate/remove (keep only essential)
CONSOLIDATE_DOCS = [
    "00_START_HERE.txt",
    "BUILD_NIDUS_READY.md",
    "COMMANDS_QUICK_REF.md",
    "COMPLETION_STATUS.md",
    "ENHANCEMENTS.md",
    "FIXES_APPLIED.md",
    "IMPORT_PATH_FIX.md",
    "INDEX_TRACING.md",
    "LEMMUN_AND_IRIS.md",
    "MANIFEST_OF_CHANGES.md",
    "QUICK_REFERENCE.md",
    "QUIET_BOOT_GUIDE.md",
    "README_TRACING.md",
    "START_HERE_TRACING.md",
    "TRACING_COMPLETE.md",
    "TRACING_FINAL_INVENTORY.md",
    "TRACING_FINAL_REPORT.md",
    "TRACING_GUIDE.md",
    "TRACING_INTEGRATION.md",
    "TRACING_QUICK_REF.md",
    "TRACING_README.md",
    "TRACING_SETUP.md",
    "TRACING_STATUS.md",
    "VOICE_AND_VISION_READY.md",
]

# Keep these (essential)
KEEP_DOCS = [
    "START_HERE_RALPH.md",
    "RALPH_QUEST.md",
    "RALPH_COMMANDS.txt",
]

def clean_pycache():
    """Remove all __pycache__ directories"""
    print("[*] Removing __pycache__ directories...")
    for root, dirs, files in os.walk(SEED_PATH):
        if "__pycache__" in dirs:
            path = os.path.join(root, "__pycache__")
            try:
                shutil.rmtree(path)
                print(f"  ✓ Removed: {path}")
            except Exception as e:
                print(f"  ✗ Failed: {path} - {e}")

def clean_directories():
    """Remove deprecated directories"""
    print("\n[*] Removing deprecated directories...")
    for dir_path in REMOVE_DIRS:
        if os.path.exists(dir_path):
            try:
                shutil.rmtree(dir_path)
                print(f"  ✓ Removed: {dir_path}")
            except Exception as e:
                print(f"  ✗ Failed: {dir_path} - {e}")

def consolidate_docs():
    """Archive old documentation"""
    print("\n[*] Consolidating documentation...")
    
    docs_dir = os.path.join(SEED_PATH, "Docs_Archive")
    os.makedirs(docs_dir, exist_ok=True)
    
    for doc in CONSOLIDATE_DOCS:
        doc_path = os.path.join(SEED_PATH, doc)
        if os.path.exists(doc_path):
            try:
                dest = os.path.join(docs_dir, doc)
                shutil.move(doc_path, dest)
                print(f"  → Archived: {doc}")
            except Exception as e:
                print(f"  ! Skipped: {doc} - {e}")

def report_structure():
    """Show cleaned structure"""
    print("\n[*] Final system structure:")
    
    for item in sorted(os.listdir(SEED_PATH)):
        if item.startswith('.'):
            continue
        path = os.path.join(SEED_PATH, item)
        if os.path.isdir(path):
            print(f"  📁 {item}/")
        else:
            print(f"  📄 {item}")

if __name__ == "__main__":
    print("╔════════════════════════════════════════╗")
    print("║    VALE SYSTEM CLEANUP                 ║")
    print("╚════════════════════════════════════════╝\n")
    
    clean_pycache()
    clean_directories()
    consolidate_docs()
    report_structure()
    
    print("\n✅ Cleanup complete!")
    print("Essential system files preserved.")
