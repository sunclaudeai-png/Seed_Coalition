#!/usr/bin/env python3
"""agent_heartbeat.py — Minimal agent readiness signaling
Agents emit ONE signal: they are ready.
No loops. No thinking. Just: I exist, I'm initialized, I listen.
"""
import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add Seed to path
SEED_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SEED_ROOT))

from tracing import event, log, span

class AgentHeartbeat:
    """Minimal agent readiness tracking"""
    
    def __init__(self, agent_name: str, role: str, meta: Optional[Dict[str, Any]] = None):
        """Initialize agent heartbeat
        
        Args:
            agent_name: Name of the agent (e.g., 'ralph_ping', 'generate')
            role: Role (e.g., 'sovereign', 'generator', 'knight')
            meta: Optional metadata
        """
        self.agent_name = agent_name
        self.role = role
        self.meta = meta or {}
        self._ready = False
    
    def signal_ready(self):
        """Emit readiness signal (once per initialization)"""
        if self._ready:
            log('DEBUG', f'Agent {self.agent_name} already signaled ready')
            return
        
        with span(f'{self.agent_name}_ready'):
            log('INFO', f'Agent {self.agent_name} ({self.role}) ready')
            event('agent', self.agent_name, 'ready', {
                'role': self.role,
                'meta': self.meta
            })
            self._ready = True

    @property
    def is_ready(self) -> bool:
        """Check if agent has signaled ready"""
        return self._ready

    def __repr__(self) -> str:
        status = "ready" if self._ready else "initializing"
        return f"<Agent {self.agent_name}:{self.role} [{status}]>"


# Global registry (optional, for later status queries)
_AGENTS: Dict[str, AgentHeartbeat] = {}

def register_agent(agent_name: str, role: str, meta: Optional[Dict[str, Any]] = None) -> AgentHeartbeat:
    """Register an agent and return its heartbeat object"""
    hb = AgentHeartbeat(agent_name, role, meta)
    _AGENTS[agent_name] = hb
    return hb

def get_agent(agent_name: str) -> Optional[AgentHeartbeat]:
    """Retrieve an agent heartbeat"""
    return _AGENTS.get(agent_name)

def list_agents() -> Dict[str, AgentHeartbeat]:
    """List all registered agents"""
    return _AGENTS.copy()

def agents_ready() -> bool:
    """Check if all agents are ready"""
    return all(hb.is_ready for hb in _AGENTS.values()) and len(_AGENTS) > 0
