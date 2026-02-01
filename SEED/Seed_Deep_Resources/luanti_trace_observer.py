#!/usr/bin/env python3
"""luanti_trace_observer.py — Passive Luanti observational bridge
Log Luanti events to tracing.
Never command. Never control. Only observe.
"""
import sys
from pathlib import Path
from typing import Dict, Any, Optional

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import span, event, log

class LuantiObserver:
    """Passive observer of Luanti events
    
    Logs Luanti lifecycle and world events to tracing.
    Never sends commands. Never controls behavior.
    Observes only.
    """
    
    def __init__(self):
        self.is_running = False
        self.world_loaded = False
        self.npc_count = 0
        self.event_log = []
    
    def signal_started(self):
        """Luanti has started"""
        with span('luanti_start'):
            log('INFO', 'Luanti started')
            event('luanti', 'system', 'started')
            self.is_running = True
    
    def signal_world_loaded(self, world_name: str, seed: Optional[int] = None):
        """World has loaded"""
        with span('luanti_world_load'):
            log('INFO', f'Luanti world loaded: {world_name}')
            event('luanti', 'world', 'loaded', {
                'world_name': world_name,
                'seed': seed
            })
            self.world_loaded = True
            self.event_log.append(('world_loaded', world_name))
    
    def signal_npc_spawned(self, npc_id: str, npc_type: str, position: Optional[Dict[str, float]] = None):
        """NPC spawned in world"""
        with span(f'luanti_npc_spawn_{npc_id}'):
            log('INFO', f'NPC spawned: {npc_id} ({npc_type})')
            event('luanti', 'npc', 'spawned', {
                'npc_id': npc_id,
                'npc_type': npc_type,
                'position': position or {}
            })
            self.npc_count += 1
            self.event_log.append(('npc_spawned', npc_id, npc_type))
    
    def signal_npc_despawned(self, npc_id: str):
        """NPC despawned from world"""
        with span(f'luanti_npc_despawn_{npc_id}'):
            log('INFO', f'NPC despawned: {npc_id}')
            event('luanti', 'npc', 'despawned', {'npc_id': npc_id})
            self.npc_count = max(0, self.npc_count - 1)
            self.event_log.append(('npc_despawned', npc_id))
    
    def signal_command_received(self, command: str, actor: str, meta: Optional[Dict[str, Any]] = None):
        """Command received from external source (Slate, etc.)
        
        This is OBSERVATIONAL only. Luanti executes the command on its own.
        """
        with span(f'luanti_command_{command}'):
            log('INFO', f'Command received: {command} from {actor}')
            event('luanti', 'command', 'received', {
                'command': command,
                'actor': actor,
                'meta': meta or {}
            })
            self.event_log.append(('command_received', command, actor))
    
    def signal_command_executed(self, command: str, success: bool, result: Optional[str] = None):
        """Command executed (result reported back)
        
        Purely observational.
        """
        status = 'success' if success else 'failed'
        with span(f'luanti_command_exec_{command}'):
            log('INFO' if success else 'WARNING', f'Command executed: {command} -> {status}')
            event('luanti', 'command', 'executed', {
                'command': command,
                'status': status,
                'result': result or ''
            })
            self.event_log.append(('command_executed', command, status))
    
    def signal_shutdown(self, reason: str = 'normal'):
        """Luanti shutting down"""
        with span('luanti_shutdown'):
            log('INFO', f'Luanti shutdown: {reason}')
            event('luanti', 'system', 'shutdown', {
                'reason': reason,
                'npcs_spawned': self.npc_count,
                'events_logged': len(self.event_log)
            })
            self.is_running = False
    
    def get_status(self) -> Dict[str, Any]:
        """Get current Luanti status (read-only)"""
        return {
            'running': self.is_running,
            'world_loaded': self.world_loaded,
            'npc_count': self.npc_count,
            'event_count': len(self.event_log)
        }
    
    def __repr__(self) -> str:
        status = "running" if self.is_running else "stopped"
        return f"<LuantiObserver [{status}] npcs={self.npc_count}>"


# Singleton observer
_observer: Optional[LuantiObserver] = None

def get_observer() -> LuantiObserver:
    """Get or create the Luanti observer"""
    global _observer
    if _observer is None:
        _observer = LuantiObserver()
    return _observer

def reset_observer():
    """Reset the observer (for testing)"""
    global _observer
    _observer = None
