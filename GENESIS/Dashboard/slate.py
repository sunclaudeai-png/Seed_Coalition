#!/usr/bin/env python3
"""slate.py — Dashboard launcher for The Vale
Bridges the bootstrap script with Workbench and provides:
- Ollama health checks
- Module initialization  
- Ralph autonomous player agent
- Lemmun semantic coordination
- Iris visual fidelity
- Full tracing support
"""
import sys
import os
import importlib.util
import time
import requests
import json
from pathlib import Path

# Add Seed directory to path for tracing module
SEED_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import span, event, log

# Try to import Ralph
try:
    from ralph_autonomous import RalphCore, RalphCommandInterface
    HAS_RALPH = True
except ImportError:
    HAS_RALPH = False
    log('WARNING', 'Ralph system not available')

# Ollama configuration
OLLAMA_HOST = "http://127.0.0.1:11434"
OLLAMA_HEALTH_CHECK_RETRIES = 5
OLLAMA_HEALTH_CHECK_DELAY = 2

def check_ollama_health():
    """Check if Ollama server is healthy (ring the bell)"""
    # Traces merged into parent span
    for attempt in range(OLLAMA_HEALTH_CHECK_RETRIES):
        try:
            response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=2)
            if response.status_code == 200:
                log('INFO', f'Ollama health check passed (attempt {attempt + 1})')
                event('system', 'ollama', 'healthy', {'attempt': attempt + 1})
                return True
        except requests.exceptions.RequestException as e:
            log('DEBUG', f'Ollama health check attempt {attempt + 1} failed: {e}')
            if attempt < OLLAMA_HEALTH_CHECK_RETRIES - 1:
                time.sleep(OLLAMA_HEALTH_CHECK_DELAY)
    
    log('WARNING', f'Ollama not responding after {OLLAMA_HEALTH_CHECK_RETRIES} attempts')
    event('system', 'ollama', 'unhealthy', {'retries': OLLAMA_HEALTH_CHECK_RETRIES})
    return False

def init_modules():
    """Initialize architecture modules (Agents, Beans, etc.)"""
    # Traces merged into parent span
    modules_initialized = []
    modules_failed = []
    
    # Define module paths
    agents_dir = SEED_ROOT / 'Architecture' / 'Agents'
    
    # Try to load and initialize agents
    if agents_dir.exists():
        try:
            log('INFO', f'Initializing Agents from {agents_dir}')
            event('module', 'agents', 'init_start')
            sys.path.insert(0, str(agents_dir))
            
            # Discover and initialize agent modules
            for py_file in agents_dir.glob('*.py'):
                if py_file.name.startswith('_'):
                    continue
                try:
                    log('DEBUG', f'Loading agent module: {py_file.name}')
                    spec = importlib.util.spec_from_file_location(py_file.stem, py_file)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    modules_initialized.append(py_file.name)
                    event('module', 'agent', 'initialized', {'name': py_file.name})
                except Exception as e:
                    modules_failed.append((py_file.name, str(e)))
                    log('WARNING', f'Failed to load agent {py_file.name}: {e}')
                    event('module', 'agent', 'failed', {'name': py_file.name, 'error': str(e)})
            
            if modules_initialized:
                log('INFO', f'Initialized {len(modules_initialized)} agent modules')
                event('module', 'agents', 'ready', {'count': len(modules_initialized)})
        except Exception as e:
            log('WARNING', f'Failed to initialize Agents: {e}')
            event('module', 'agents', 'init_failed', {'error': str(e)})
    
    return {
        'initialized': modules_initialized,
        'failed': modules_failed
    }

def main():
    """Launch the dashboard with tracing"""
    log('INFO', 'Slate Dashboard starting')
    event('system', 'slate', 'initialized')
    
    with span('slate_startup'):
        # 1. Check Ollama health (ring the bell)
        log('INFO', 'Checking Ollama server health...')
        ollama_ok = check_ollama_health()
        if not ollama_ok:
            log('WARNING', 'Ollama not responding - continuing anyway')
        
        # 2. Initialize modules
        log('INFO', 'Initializing modules...')
        module_status = init_modules()
        log('INFO', f'Module initialization complete: {len(module_status["initialized"])} initialized, {len(module_status["failed"])} failed')
        
        # 3. Display main menu
        show_main_menu()

def show_main_menu():
    """Display the Vale main menu"""
    print("\n" + "="*70)
    print("  THE VALE - Orchestration Dashboard")
    print("="*70)
    print()
    print("  Systems:")
    print("    [1] Ralph - Autonomous Player-Agent (Quest: Make a home in The Vale)")
    print("    [2] Lemmun - Voice & Semantic Reasoning")
    print("    [3] Iris - Visual Generation & Analysis")
    print("    [4] Mora - Semantic Embeddings")
    print("    [5] Orchestrator - Agent Coordination")
    print()
    print("  Utilities:")
    print("    [6] Launch Luanti")
    print("    [7] View Traces")
    print("    [8] System Status")
    print("    [9] Workbench")
    print()
    print("="*70)
    print()
    
    while True:
        choice = input("Select option (1-9) or 'q' to quit: ").strip().lower()
        
        if choice == 'q':
            print("Vale closing. Farewell.")
            break
        elif choice == '1':
            launch_ralph()
        elif choice == '2':
            launch_lemmun()
        elif choice == '3':
            launch_iris()
        elif choice == '4':
            launch_mora()
        elif choice == '5':
            launch_orchestrator()
        elif choice == '6':
            launch_luanti()
        elif choice == '7':
            view_traces()
        elif choice == '8':
            show_system_status()
        elif choice == '9':
            launch_workbench()
        else:
            print("Invalid choice. Try again.")

def launch_ralph():
    """Launch Ralph's autonomous system"""
    print("\n" + "="*70)
    print("  Initiating Ralph - Autonomous Player-Agent")
    print("="*70)
    
    if not HAS_RALPH:
        print("✗ Ralph system not available")
        return
    
    with span('slate_launch_ralph'):
        log('INFO', 'Launching Ralph autonomous system')
        event('slate', 'ralph', 'launch')
        
        try:
            ralph = RalphCore()
            interface = RalphCommandInterface(ralph)
            interface.run()
        except Exception as e:
            print(f"✗ Error: {e}")
            log('ERROR', f'Ralph launch failed: {e}')

def launch_lemmun():
    """Launch Lemmun interface"""
    print("\n" + "="*70)
    print("  Lemmun - Voice & Semantic Reasoning")
    print("="*70)
    
    try:
        from lemmun import Lemmun
        lemmun = Lemmun()
        
        if not lemmun._ensure_model_loaded():
            print("✗ Lemmun model not loaded. Run: ollama pull mandelbroccoli/lemmun:latest")
            return
        
        print("✓ Lemmun ready. Enter prompts (type 'quit' to exit):\n")
        
        while True:
            prompt = input("you> ").strip()
            if prompt.lower() == 'quit':
                break
            if not prompt:
                continue
            
            with span('lemmun_query'):
                response = lemmun.generate(prompt)
                print(f"lemmun> {response}\n")
                
    except Exception as e:
        print(f"✗ Error: {e}")

def launch_iris():
    """Launch Iris visualization"""
    print("\n" + "="*70)
    print("  Iris - Visual Generation & Analysis")
    print("="*70)
    
    try:
        from Architecture.Iris.iris import Iris
        iris = Iris()
        
        prompt = input("\nDescribe what you want to see: ").strip()
        if not prompt:
            print("Cancelled.")
            return
        
        with span('iris_generate_from_slate'):
            print("Generating image...")
            image_path = iris.generate_image(prompt, steps=20)
            print(f"✓ Image generated: {image_path}")
            
    except Exception as e:
        print(f"✗ Error: {e}")

def launch_mora():
    """Launch Mora semantic search"""
    print("\n" + "="*70)
    print("  Mora - Semantic Embeddings")
    print("="*70)
    
    try:
        from Apps.luanti.vale_tools.mora.mora_enhanced import Mora
        mora = Mora()
        
        print("✓ Mora ready. Enter queries (type 'quit' to exit):\n")
        
        while True:
            query = input("search> ").strip()
            if query.lower() == 'quit':
                break
            if not query:
                continue
            
            with span('mora_query'):
                # Placeholder - Mora would search embeddings
                print(f"mora> [Would search embeddings for: {query}]\n")
                
    except Exception as e:
        print(f"✗ Error: {e}")

def launch_orchestrator():
    """Launch agent orchestration"""
    print("\n" + "="*70)
    print("  Orchestrator - Agent Coordination")
    print("="*70)
    
    print("Running nidus build orchestration...")
    try:
        orchestrate_build_path = SEED_ROOT / 'orchestrate_build_nidus.py'
        import subprocess
        subprocess.run([sys.executable, str(orchestrate_build_path)])
    except Exception as e:
        print(f"✗ Error: {e}")

def launch_luanti():
    """Launch Luanti directly"""
    print("\nLaunching Luanti...")
    try:
        if HAS_RALPH:
            ralph = RalphCore()
            if ralph.bridge.launch_luanti():
                print("✓ Luanti launched")
                time.sleep(2)
                return
        
        # Fallback
        luanti_exe = r"C:\Program Files\Luanti\bin\luanti.exe"
        if Path(luanti_exe).exists():
            os.startfile(luanti_exe)
            print("✓ Luanti launching...")
        else:
            print("✗ Luanti not found")
    except Exception as e:
        print(f"✗ Error: {e}")

def view_traces():
    """View system traces"""
    print("\nViewing traces...")
    try:
        trace_viewer_path = SEED_ROOT / 'trace_viewer.py'
        import subprocess
        subprocess.run([sys.executable, str(trace_viewer_path)])
    except Exception as e:
        print(f"✗ Error: {e}")

def show_system_status():
    """Show system status"""
    print("\n" + "="*70)
    print("  System Status")
    print("="*70)
    
    print("\nChecking systems...")
    
    # Check Ollama
    try:
        response = requests.get("http://127.0.0.1:11434/api/tags", timeout=2)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"✓ Ollama online ({len(models)} models loaded)")
        else:
            print("✗ Ollama offline")
    except:
        print("✗ Ollama offline")
    
    # Check Lemmun
    try:
        from lemmun import Lemmun
        lemmun = Lemmun()
        if lemmun._ensure_model_loaded():
            print("✓ Lemmun ready")
        else:
            print("⚠ Lemmun model not loaded")
    except:
        print("✗ Lemmun not available")
    
    # Check Iris
    try:
        from Architecture.Iris.iris import Iris
        iris = Iris()
        status = iris.get_status()
        print(f"✓ Iris ready (device: {status['device']})")
    except:
        print("✗ Iris not available")
    
    # Check Ralph
    if HAS_RALPH:
        try:
            ralph = RalphCore()
            ralph_status = ralph.get_status()
            print(f"✓ Ralph ready (location: {ralph_status['location']})")
        except:
            print("✗ Ralph not available")
    else:
        print("⚠ Ralph system not loaded")
    
    print("\n" + "="*70 + "\n")

def launch_workbench():
    """Launch Workbench"""
    print("\nLaunching Workbench...")
    try:
        import Workbench01_V1
        if hasattr(Workbench01_V1, 'main'):
            Workbench01_V1.main()
        else:
            print("✗ Workbench has no main() function")
    except Exception as e:
        print(f"✗ Error: {e}")
                    event('dashboard', 'workbench', 'loaded')
            except Exception as e:
                log('ERROR', f'Failed to launch Workbench: {e}')
                event('dashboard', 'workbench', 'failed', {'error': str(e)})

if __name__ == '__main__':
    main()
