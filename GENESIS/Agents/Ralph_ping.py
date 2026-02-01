#!/usr/bin/env python3
"""Ralph_ping.py — Sovereign entity heartbeat
Minimal Ralph agent. Responds to status checks.
"""
import sys
from pathlib import Path

SEED_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span
from agent_heartbeat import register_agent

def main():
    """Initialize Ralph and signal ready"""
    with span('ralph_init'):
        try:
            log('INFO', 'Ralph initializing...')
            hb = register_agent('ralph', 'sovereign', {'model': 'gemma3:1b'})
            hb.signal_ready()
            log('INFO', 'Ralph ready')
            event('agent', 'ralph', 'ready')
            return 0
        except Exception as e:
            log('ERROR', f'Ralph init failed: {e}')
            event('agent', 'ralph', 'failed', {'error': str(e)})
            return 1

if __name__ == '__main__':
    exit(main())
