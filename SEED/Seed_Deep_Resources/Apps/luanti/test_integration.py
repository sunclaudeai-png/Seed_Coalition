#!/usr/bin/env python3
"""
Ollama-Ralph Test Hook
Tests gemma3:1b reactivity with Vale Go system
"""

import json
import subprocess
import time
from pathlib import Path

def test_ollama():
    """Test Ollama gemma3:1b response"""
    try:
        result = subprocess.run([
            "ollama", "run", "gemma3:1b", "--format", "json"
        ], input='{"prompt": "Ralph status check", "max_tokens": 50}', 
        capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            return {"status": "active", "response": result.stdout.strip()}
        else:
            return {"status": "error", "error": result.stderr}
    except Exception as e:
        return {"status": "failed", "error": str(e)}

def test_go_hook():
    """Test Vale Go system hook"""
    vale_dir = Path("C:/Users/Greg/Documents/work/Projects/Seed™/The_Vale/The_Vale_Main")
    
    try:
        result = subprocess.run([
            str(vale_dir / "gt"), "status", "--format=json"
        ], capture_output=True, text=True, cwd=vale_dir, timeout=5)
        
        if result.returncode == 0:
            return {"status": "active", "data": result.stdout.strip()}
        else:
            return {"status": "error", "error": result.stderr}
    except Exception as e:
        return {"status": "failed", "error": str(e)}

def main():
    print("⟦Δ: Testing | τ: Ollama+Go | !: Hook⟧")
    
    # Test Ollama
    ollama_result = test_ollama()
    print(f"Ollama: {ollama_result['status']}")
    
    # Test Go hook
    go_result = test_go_hook()
    print(f"Go Hook: {go_result['status']}")
    
    # Combined status
    if ollama_result['status'] == 'active' and go_result['status'] == 'active':
        print("⟦Σ: Ready | Δ: Reactive | !: Integrated⟧")
        return True
    else:
        print("⟦Σ: Partial | Δ: Check | !: Debug⟧")
        return False

if __name__ == "__main__":
    main()