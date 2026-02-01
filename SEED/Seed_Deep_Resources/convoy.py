#!/usr/bin/env python3
"""convoy.py — Intent routing through authorized execution
Manages proposals → Ralph's deliberation → human authorization → Knights' execution

Pattern:
1. User proposes intent (slate propose "...")
2. Ralph deliberates (plan_created event)
3. User authorizes (slate authorize convoy_id)
4. Knights execute (agents receive tasks)
5. Luanti observes and records
"""

import sys
import json
import uuid
import time
from pathlib import Path
from typing import Optional, Dict, List, Any

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import span, event, log

class Convoy:
    """A single intent-to-execution unit"""
    
    def __init__(self, 
                 intent: str, 
                 proposer: str = "human",
                 world: str = "The_Vale",
                 **metadata):
        self.id = f"convoy_{uuid.uuid4().hex[:8]}"
        self.intent = intent
        self.proposer = proposer
        self.world = world
        self.metadata = metadata
        
        self.status = "proposed"  # proposed → planned → authorized → executing → complete
        self.plan = None
        self.created_at = time.time()
        self.authorized_at = None
        self.completed_at = None
        
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict"""
        return {
            'id': self.id,
            'intent': self.intent,
            'proposer': self.proposer,
            'world': self.world,
            'status': self.status,
            'plan': self.plan,
            'metadata': self.metadata,
            'created_at': self.created_at,
            'authorized_at': self.authorized_at,
            'completed_at': self.completed_at,
        }

class ConvoyManager:
    """Manages the full lifecycle of convoys"""
    
    def __init__(self):
        self._convoys: Dict[str, Convoy] = {}
        self._load()
    
    def _load(self):
        """Load persisted convoys"""
        convoy_file = SEED_ROOT / 'convoys.json'
        try:
            with open(convoy_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Could deserialize convoys here if needed
                log('DEBUG', f'Loaded {len(data)} convoys from disk')
        except FileNotFoundError:
            pass
    
    def _save(self):
        """Persist convoys"""
        convoy_file = SEED_ROOT / 'convoys.json'
        convoy_file.parent.mkdir(exist_ok=True, parents=True)
        data = {cid: c.to_dict() for cid, c in self._convoys.items()}
        try:
            with open(convoy_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            log('WARNING', f'Failed to save convoys: {e}')
    
    def propose(self, intent: str, **metadata) -> str:
        """Create a new proposal convoy
        
        Returns:
            convoy_id
        """
        with span('convoy_propose'):
            convoy = Convoy(intent, **metadata)
            self._convoys[convoy.id] = convoy
            
            log('INFO', f'Proposed convoy: {convoy.id}')
            event('convoy', 'proposed', 'created', {
                'convoy_id': convoy.id,
                'intent': intent,
                'world': convoy.world,
            })
            
            # Hands off to Ralph (would call Ralph here)
            # For now, log that Ralph should deliberate
            log('DEBUG', f'Awaiting Ralph deliberation on {convoy.id}')
            event('convoy', 'ralph', 'awaiting_deliberation', {
                'convoy_id': convoy.id
            })
            
            self._save()
            return convoy.id
    
    def set_plan(self, convoy_id: str, plan: Dict[str, Any]) -> bool:
        """Ralph sets a plan for the convoy
        
        Changes status from 'proposed' → 'planned'
        """
        with span('convoy_set_plan'):
            if convoy_id not in self._convoys:
                log('WARNING', f'Convoy not found: {convoy_id}')
                return False
            
            convoy = self._convoys[convoy_id]
            convoy.plan = plan
            convoy.status = 'planned'
            
            log('INFO', f'Plan set for {convoy_id}')
            event('convoy', 'ralph', 'plan_created', {
                'convoy_id': convoy_id,
                'plan_summary': plan.get('summary', 'unknown'),
                'knights_required': plan.get('knights_count', 0),
            })
            
            self._save()
            return True
    
    def authorize(self, convoy_id: str) -> bool:
        """User authorizes execution
        
        Changes status from 'planned' → 'authorized'
        """
        with span('convoy_authorize'):
            if convoy_id not in self._convoys:
                log('WARNING', f'Convoy not found: {convoy_id}')
                return False
            
            convoy = self._convoys[convoy_id]
            if convoy.status != 'planned':
                log('WARNING', f'Convoy {convoy_id} is {convoy.status}, not ready to authorize')
                return False
            
            convoy.status = 'authorized'
            convoy.authorized_at = time.time()
            
            log('INFO', f'Authorized execution: {convoy_id}')
            event('convoy', 'authorized', 'execution_approved', {
                'convoy_id': convoy_id,
                'intent': convoy.intent,
                'plan': convoy.plan.get('summary') if convoy.plan else None,
            })
            
            self._save()
            return True
    
    def get_convoy(self, convoy_id: str) -> Optional[Convoy]:
        """Get a convoy by ID"""
        return self._convoys.get(convoy_id)
    
    def list_convoys(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all convoys, optionally filtered by status"""
        convoys = [c.to_dict() for c in self._convoys.values()]
        if status:
            convoys = [c for c in convoys if c['status'] == status]
        return convoys
    
    def get_last_convoy(self) -> Optional[Dict[str, Any]]:
        """Get the most recently created convoy"""
        if not self._convoys:
            return None
        latest = max(self._convoys.values(), key=lambda c: c.created_at)
        return latest.to_dict()

# Singleton instance
_manager: Optional[ConvoyManager] = None

def get_convoy_manager() -> ConvoyManager:
    """Get or create the convoy manager"""
    global _manager
    if _manager is None:
        _manager = ConvoyManager()
    return _manager

def reset_convoys():
    """Reset convoy manager (testing only)"""
    global _manager
    _manager = None

if __name__ == '__main__':
    mgr = get_convoy_manager()
    
    # Test: propose
    cid = mgr.propose(
        "Build the city of Nidus at (0,10,0) in The_Vale",
        world="The_Vale",
        coordinates=(0, 10, 0),
    )
    print(f"Proposed: {cid}")
    
    # Test: set plan (simulating Ralph)
    mgr.set_plan(cid, {
        'summary': 'Summon 2 Knights to build foundation',
        'knights_count': 2,
        'tasks': ['clear_area', 'place_blocks'],
    })
    
    # Test: authorize
    mgr.authorize(cid)
    
    # Test: list
    print("\nAll convoys:")
    for c in mgr.list_convoys():
        print(f"  {c['id']}: {c['status']} - {c['intent'][:50]}")
