#!/usr/bin/env python3
"""quiet_boot_lemmun.py — Initialize Lemmun LLM
Called by quiet_boot.bat to load Mandelbroccoli/lemmun:latest
Verifies the tool-capable Llama 3.2 model is ready for semantic operations.
"""
import sys
from pathlib import Path

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span
from lemmun import Lemmun

def main():
    """Initialize Lemmun LLM"""
    with span('quiet_boot_lemmun_init'):
        try:
            log('INFO', 'Initializing Lemmun LLM (Mandelbroccoli/lemmun:latest)')
            event('system', 'lemmun', 'init_start')
            
            lemmun = Lemmun()
            
            # Check if model is available
            if lemmun._ensure_model_loaded():
                log('INFO', 'Lemmun model loaded and ready')
                event('system', 'lemmun', 'ready', {'model': 'mandelbroccoli/lemmun:latest'})
                return 0
            else:
                log('WARNING', 'Lemmun model not loaded - may need: ollama pull mandelbroccoli/lemmun:latest')
                event('system', 'lemmun', 'not_ready', {'action': 'pull_needed'})
                return 1
                
        except Exception as e:
            log('ERROR', f'Lemmun initialization failed: {e}')
            event('system', 'lemmun', 'error', {'error': str(e)})
            return 1

if __name__ == '__main__':
    sys.exit(main())
