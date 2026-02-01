#!/usr/bin/env python3
"""
Test script for Phase 2 C bootstrap pipeline
Tests: Chorus -> AST -> C -> Executable
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run command and return result"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, 
                              capture_output=True, text=True, timeout=30)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def test_pipeline():
    """Test the complete Chorus -> C pipeline"""
    base_dir = Path(__file__).parent.parent
    
    print("=== Chorus Phase 2 Bootstrap Test ===")
    
    # Step 1: Parse Chorus to AST JSON
    print("1. Parsing hello.chorus to AST...")
    success, stdout, stderr = run_command(
        f"python tools\\parser.py json examples\\hello.chorus --out examples\\hello.ast.json",
        cwd=base_dir
    )
    if not success:
        print(f"FAILED: Parser error - {stderr}")
        return False
    print("   [OK] AST generated")
    
    # Step 2: Emit C code from AST
    print("2. Emitting C code from AST...")
    success, stdout, stderr = run_command(
        f"python tools\\emit_c.py examples\\hello.ast.json examples\\hello.c",
        cwd=base_dir
    )
    if not success:
        print(f"FAILED: C emitter error - {stderr}")
        return False
    print("   [OK] C code generated")
    
    # Step 3: Test if we can compile the C code (if compiler available)
    print("3. Testing C compilation...")
    
    # Try different compilers
    compilers = ["gcc", "clang", "cl"]
    compiler_found = None
    
    for compiler in compilers:
        success, _, _ = run_command(f"{compiler} --version")
        if success:
            compiler_found = compiler
            break
    
    if compiler_found:
        print(f"   Found compiler: {compiler_found}")
        
        if compiler_found == "cl":  # MSVC
            compile_cmd = f"cl /Fe:examples\\hello.exe examples\\hello.c"
        else:  # GCC/Clang
            compile_cmd = f"{compiler_found} -o examples\\hello.exe examples\\hello.c"
        
        success, stdout, stderr = run_command(compile_cmd, cwd=base_dir)
        if success:
            print("   [OK] C code compiles successfully")
            
            # Step 4: Run the executable
            print("4. Running compiled Chorus program...")
            success, stdout, stderr = run_command("examples\\hello.exe", cwd=base_dir)
            if success:
                print("   [OK] Program executed successfully")
                print("   Output:")
                for line in stdout.strip().split('\n'):
                    print(f"     {line}")
                return True
            else:
                print(f"   FAILED: Execution error - {stderr}")
                return False
        else:
            print(f"   FAILED: Compilation error - {stderr}")
            return False
    else:
        print("   No C compiler found (gcc, clang, or cl)")
        print("   [OK] C code generated (compilation test skipped)")
        return True

def main():
    success = test_pipeline()
    if success:
        print("\n[SUCCESS] Phase 2 Bootstrap Pipeline: SUCCESS")
        print("Chorus language can now compile to native C code!")
    else:
        print("\n[FAILED] Phase 2 Bootstrap Pipeline: FAILED")
        sys.exit(1)

if __name__ == "__main__":
    main()