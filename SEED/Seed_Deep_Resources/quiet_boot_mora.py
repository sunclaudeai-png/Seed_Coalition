#!/usr/bin/env python3
"""quiet_boot entrypoint — Mora static initialization
Called by quiet_boot.bat during system initialization.
Loads ralph/mora/knights/arbiters embeddings.
Verifies they're ready.
Then exits.
"""
import sys
from pathlib import Path

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span

def main():
    """Initialize Mora with static roles"""
    with span('quiet_boot_mora_init'):
        try:
            from Apps.luanti.vale_tools.mora.mora_enhanced import Mora
            from mora_static_roles import initialize_static_roles, verify_static_roles
            
            log('INFO', 'Initializing Mora static roles')
            
            mora = Mora()
            success = initialize_static_roles(mora)
            
            if not success:
                log('ERROR', 'Failed to load static roles')
                event('system', 'mora', 'failed', {'error': 'load_failed'})
                return 1
            
            # Verify
            verified = verify_static_roles(mora)
            if not verified:
                log('WARNING', 'Mora verification incomplete')
                event('system', 'mora', 'incomplete')
                return 1
            
            log('INFO', 'Mora static initialization complete')
            event('system', 'mora', 'ready')
            return 0
            
        except Exception as e:
            log('ERROR', f'Mora initialization failed: {e}')
            event('system', 'mora', 'error', {'error': str(e)})
            return 1

if __name__ == '__main__':
    sys.exit(main())
