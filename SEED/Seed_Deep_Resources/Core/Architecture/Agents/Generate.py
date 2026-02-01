#!/usr/bin/env python3
"""Generate.py — Text generation agent
Uses gemma3:1b for content generation.
"""
import sys
from pathlib import Path
import requests

SEED_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span
from agent_heartbeat import register_agent

OLLAMA_URL = "http://127.0.0.1:11434/api/completions"
OLLAMA_MODEL = "gemma3:1b"

def main():
    """Initialize Generate and signal ready"""
    with span('generate_init'):
        try:
            log('INFO', 'Generate initializing...')
            hb = register_agent('generate', 'knight', {'model': OLLAMA_MODEL})
            hb.signal_ready()
            log('INFO', 'Generate ready')
            event('agent', 'generate', 'ready')
            return 0
        except Exception as e:
            log('ERROR', f'Generate init failed: {e}')
            event('agent', 'generate', 'failed', {'error': str(e)})
            return 1

if __name__ == '__main__':
    exit(main())
