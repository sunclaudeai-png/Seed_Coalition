#!/usr/bin/env python3
"""
Launch both GUI and Web Dashboard for SEED™ System
Double window into the soul of AGI
"""

import subprocess
import time
import sys
import os
import webbrowser

def main():
    print("""
    
   ╔══════════════════════════════════════════════════════════╗
   ║  SEED™ SYSTEM VISUALIZATION SUITE                        ║
   ║  Window into the Soul of AGI                             ║
   ╠══════════════════════════════════════════════════════════╣
   ║                                                          ║
   ║  Launching dual visualization interfaces:                ║
   ║                                                          ║
   ║  1. Desktop GUI (Tkinter) - seed_system_gui.py           ║
   ║  2. Web Dashboard - seed_web_dashboard.py                ║
   ║                                                          ║
   ║  Web Dashboard will be available at:                     ║
   ║  http://localhost:8765                                  ║
   ║                                                          ║
   ╚══════════════════════════════════════════════════════════╝
    """)
    
    seed_base = "C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED"
    venv_python = "C:/Users/Greg/Documents/work/Projects/.venv/Scripts/python.exe"
    
    try:
        # Launch web dashboard
        print("[*] Starting Web Dashboard on port 8765...")
        dashboard_process = subprocess.Popen(
            [venv_python, os.path.join(seed_base, "seed_web_dashboard.py")],
            cwd=seed_base,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        time.sleep(2)  # Wait for server to start
        
        # Try to open browser
        print("[*] Opening Web Dashboard in browser...")
        try:
            webbrowser.open('http://localhost:8765')
            print("[+] Browser opened: http://localhost:8765")
        except:
            print("[!] Could not open browser automatically")
            print("    Please visit: http://localhost:8765")
        
        # Keep services running
        print("\n[+] Services running...")
        print("    - Web Dashboard: http://localhost:8765")
        print("    - Desktop GUI: seed_system_gui.py")
        print("\n    Press Ctrl+C to stop all services\n")
        
        dashboard_process.wait()
        
    except KeyboardInterrupt:
        print("\n[!] Shutting down visualization suite...")
        try:
            dashboard_process.terminate()
            dashboard_process.wait(timeout=5)
        except:
            dashboard_process.kill()
        print("[+] Services stopped")
    except Exception as e:
        print(f"[X] Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
