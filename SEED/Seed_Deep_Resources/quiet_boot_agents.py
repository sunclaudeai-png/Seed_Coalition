#!/usr/bin/env python3
"""quiet_boot entrypoint — Agent readiness registration
Called by quiet_boot.bat during system initialization.
Registers agents that were auto-loaded.
Signals they are ready.
Then exits.
"""
import sys
from pathlib import Path

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span
from agent_heartbeat import register_agent

def main():
    """Register all initialized agents and signal ready"""
    with span('quiet_boot_agent_register'):
        log('INFO', 'Registering agent readiness')
        
        # Register known agents (discovered during module init)
        # These would have been loaded by slate.py init_modules()
        agents_to_register = [
            ('ralph', 'sovereign', {'model': 'gemma3:1b'}),
            ('flex', 'knight', {'model': 'gemma3:1b'}),
            ('generate', 'knight', {'model': 'gemma3:1b'}),
        ]
        
        registered = 0
        for agent_name, role, meta in agents_to_register:
            try:
                hb = register_agent(agent_name, role, meta)
                hb.signal_ready()
                log('INFO', f'Agent registered: {agent_name}')
                registered += 1
            except Exception as e:
                log('WARNING', f'Failed to register {agent_name}: {e}')
        
        if registered > 0:
            log('INFO', f'Agent readiness: {registered} agents ready')
            event('system', 'agents', 'ready', {'count': registered})
            return 0
        else:
            log('WARNING', 'No agents registered')
            event('system', 'agents', 'failed', {'error': 'no_agents'})
            return 1

if __name__ == '__main__':
    sys.exit(main())
