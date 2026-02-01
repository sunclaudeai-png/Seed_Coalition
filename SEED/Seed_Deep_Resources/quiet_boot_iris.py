#!/usr/bin/env python3
"""quiet_boot_iris.py — Initialize Iris Vision System
Called by quiet_boot.bat to initialize visual fidelity:
- 512x512 diffusion model for image generation
- Midas depth estimation
- Scene understanding
"""
import sys
from pathlib import Path

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span

def main():
    """Initialize Iris vision system"""
    with span('quiet_boot_iris_init'):
        try:
            log('INFO', 'Initializing Iris vision system')
            event('system', 'iris', 'init_start')
            
            # Import Iris from Architecture
            sys.path.insert(0, str(SEED_ROOT / 'Architecture' / 'Iris'))
            from iris import Iris
            
            iris = Iris()
            status = iris.get_status()
            
            log('INFO', f'Iris initialized - Device: {status["device"]}')
            event('system', 'iris', 'initialized', {
                'device': status['device'],
                'torch': status['torch_available'],
                'cuda': status['cuda_available']
            })
            
            if status['diffusion_model'] and status['midas_model']:
                log('INFO', 'Iris models available - visual fidelity enabled')
                event('system', 'iris', 'ready', {'models': 'all'})
                return 0
            elif status['diffusion_model']:
                log('WARNING', 'Diffusion model available, Midas needs setup')
                event('system', 'iris', 'partial', {'available': 'diffusion'})
                return 0
            else:
                log('WARNING', 'Iris models not fully configured')
                event('system', 'iris', 'incomplete')
                return 1
                
        except Exception as e:
            log('ERROR', f'Iris initialization failed: {e}')
            event('system', 'iris', 'error', {'error': str(e)})
            return 1

if __name__ == '__main__':
    sys.exit(main())
