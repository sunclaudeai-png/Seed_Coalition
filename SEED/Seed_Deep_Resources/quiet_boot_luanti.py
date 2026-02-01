#!/usr/bin/env python3
"""quiet_boot entrypoint — Luanti observational attachment
Called by quiet_boot.bat during system initialization.
Attaches observer to Luanti.
Reports ready.
Then exits (never runs Luanti itself).
"""
import sys
from pathlib import Path

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span

def main():
    """Attach observer to Luanti (passive observation only)"""
    with span('quiet_boot_luanti_observer'):
        try:
            from luanti_trace_observer import get_observer
            
            log('INFO', 'Attaching Luanti observer')
            
            observer = get_observer()
            # Signal that observer is attached and waiting
            # (Don't signal "started" — Luanti hasn't started yet)
            log('INFO', 'Luanti observer attached (passive mode)')
            event('system', 'luanti', 'observer_ready')
            
            # Report observer status
            status = observer.get_status()
            log('DEBUG', f'Observer status: {status}')
            
            return 0
            
        except Exception as e:
            log('ERROR', f'Luanti observer attachment failed: {e}')
            event('system', 'luanti', 'observer_failed', {'error': str(e)})
            return 1

if __name__ == '__main__':
    sys.exit(main())
