#!/usr/bin/env python3
"""EXECUTE_BUILD.py — Quick launcher for nidus build
One command to start agent coordination.
"""
import subprocess
import sys
from pathlib import Path

SEED_ROOT = Path(__file__).resolve().parent

def main():
    """Launch the nidus build orchestration"""
    print("=" * 60)
    print("  🏗️  VALE NIDUS BUILD ORCHESTRATION")
    print("=" * 60)
    print()
    print("Initializing systems:")
    print("  ✓ Mora (embeddings)")
    print("  ✓ Lemmun (voice/semantic)")
    print("  ✓ Iris (vision)")
    print("  ✓ Agents (Ralph, Flex, Generate)")
    print()
    print("Target: Nidus at 0,10,0")
    print()
    
    try:
        # Run the orchestrator
        result = subprocess.run(
            [sys.executable, str(SEED_ROOT / 'orchestrate_build_nidus.py')],
            cwd=str(SEED_ROOT),
            capture_output=False
        )
        return result.returncode
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
