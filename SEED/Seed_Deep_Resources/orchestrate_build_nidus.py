#!/usr/bin/env python3
"""orchestrate_build_nidus.py — Master orchestration for agents
Coordinates Lemmun, Ralph, Flex, and Generate to build nidus at 0,10,0 in Luanti.
The first real task for the Vale with full sensory integration.
"""
import sys
import json
from pathlib import Path
from typing import Dict, Any, List

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))
sys.path.insert(0, str(SEED_ROOT / 'Architecture' / 'Iris'))
sys.path.insert(0, str(SEED_ROOT / 'Architecture' / 'Agents'))

from tracing import span, log, event

# Import Vale systems
try:
    from lemmun import Lemmun
    HAS_LEMMUN = True
except ImportError:
    HAS_LEMMUN = False
    log('WARNING', 'Lemmun not available')

try:
    from iris import Iris
    HAS_IRIS = True
except ImportError:
    HAS_IRIS = False
    log('WARNING', 'Iris not available')

# Build target
BUILD_TARGET = {
    'name': 'nidus',
    'position': (0, 10, 0),
    'description': 'Vale core nexus - meeting point for all agents',
    'priority': 'critical',
    'materials': ['stone', 'wood', 'glass'],
    'size': '5x5x5 meters'
}

class ValeOrchestrator:
    """Master orchestrator for Vale agent coordination"""
    
    def __init__(self):
        self.agents: Dict[str, Any] = {}
        self.lemmun = None
        self.iris = None
        self.build_plan: List[str] = []
        
    def initialize_systems(self) -> bool:
        """Initialize all Vale systems"""
        with span('orchestrator_init_systems'):
            log('INFO', 'Initializing Vale systems for nidus build...')
            event('orchestrator', 'systems', 'init_start')
            
            # Initialize Lemmun
            if HAS_LEMMUN:
                try:
                    self.lemmun = Lemmun()
                    if self.lemmun._ensure_model_loaded():
                        log('INFO', 'Lemmun ready for coordination')
                        event('orchestrator', 'lemmun', 'ready')
                    else:
                        log('WARNING', 'Lemmun model not loaded')
                except Exception as e:
                    log('WARNING', f'Lemmun init failed: {e}')
            
            # Initialize Iris
            if HAS_IRIS:
                try:
                    self.iris = Iris()
                    log('INFO', 'Iris ready for visualization')
                    event('orchestrator', 'iris', 'ready')
                except Exception as e:
                    log('WARNING', f'Iris init failed: {e}')
            
            log('INFO', 'Vale systems initialized')
            event('orchestrator', 'systems', 'ready')
            return True
    
    def plan_build(self) -> bool:
        """Use Lemmun to plan the build strategy"""
        with span('orchestrator_plan_build'):
            if not self.lemmun:
                log('INFO', 'Using default build plan (Lemmun unavailable)')
                self.build_plan = self._default_build_plan()
                return True
            
            log('INFO', 'Querying Lemmun for optimal build strategy')
            event('orchestrator', 'planning', 'start')
            
            prompt = f"""You are coordinating Vale agents to build a structure in Luanti.
            
Target: {BUILD_TARGET['name']} at position {BUILD_TARGET['position']}
Description: {BUILD_TARGET['description']}
Materials available: {', '.join(BUILD_TARGET['materials'])}
Size: {BUILD_TARGET['size']}

Available agents:
- Ralph (Sovereign): Strategic oversight
- Flex (Knight): Flexible execution
- Generate (Knight): Content/pattern generation

Provide a 5-step plan to build the nidus. Be concise."""
            
            try:
                response = self.lemmun.generate(prompt, max_tokens=500)
                log('INFO', f'Lemmun plan: {response[:200]}...')
                self.build_plan = self._parse_lemmun_plan(response)
                event('orchestrator', 'planning', 'complete', {'steps': len(self.build_plan)})
                return True
            except Exception as e:
                log('WARNING', f'Lemmun planning failed: {e}')
                self.build_plan = self._default_build_plan()
                return True
    
    def _default_build_plan(self) -> List[str]:
        """Default build plan if Lemmun unavailable"""
        return [
            "Foundation: Build stone base at 0,10,0 (5x5m footprint)",
            "Walls: Raise wood walls to 5m height around perimeter",
            "Roof: Install glass roof for visibility",
            "Interior: Create core chamber with observation points",
            "Verification: Check structural integrity and agent spawn points"
        ]
    
    def _parse_lemmun_plan(self, response: str) -> List[str]:
        """Parse Lemmun's response into action steps"""
        # Simple parsing - split by newlines and filter
        lines = response.split('\n')
        steps = [l.strip() for l in lines if l.strip() and (l[0].isdigit() or l.startswith('-'))]
        return steps[:5]  # Max 5 steps
    
    def coordinate_agents(self) -> bool:
        """Coordinate agents for build execution"""
        with span('orchestrator_coordinate_agents'):
            log('INFO', 'Coordinating agents for build execution')
            event('orchestrator', 'coordination', 'start', {
                'target': BUILD_TARGET['name'],
                'position': str(BUILD_TARGET['position']),
                'steps': len(self.build_plan)
            })
            
            # Dispatch each step
            for i, step in enumerate(self.build_plan, 1):
                with span('orchestrator_dispatch_step', {'step': i}):
                    log('INFO', f'Step {i}: {step[:50]}...')
                    event('orchestrator', 'step', 'dispatched', {
                        'number': i,
                        'action': step[:100]
                    })
                    
                    # In a real scenario, this would send commands to Luanti
                    # For now, we're planning and tracking
                    self._execute_step(i, step)
            
            log('INFO', 'Build coordination complete')
            event('orchestrator', 'coordination', 'complete')
            return True
    
    def _execute_step(self, step_num: int, action: str):
        """Execute a single build step"""
        with span('orchestrator_execute_step', {'step': step_num}):
            log('DEBUG', f'Executing step {step_num}: {action}')
            
            # Map action to agent capabilities
            if 'foundation' in action.lower() or 'base' in action.lower():
                agent = 'flex'  # Flex handles foundation
                command = 'place_blocks'
            elif 'walls' in action.lower():
                agent = 'flex'  # Flex builds walls
                command = 'place_walls'
            elif 'roof' in action.lower():
                agent = 'generate'  # Generate creates roof pattern
                command = 'place_roof'
            elif 'interior' in action.lower():
                agent = 'generate'  # Generate interior design
                command = 'place_interior'
            elif 'verification' in action.lower() or 'check' in action.lower():
                agent = 'ralph'  # Ralph verifies
                command = 'verify_structure'
            else:
                agent = 'flex'
                command = 'generic_build'
            
            log('INFO', f'Agent {agent} executing {command}')
            event('orchestrator', 'agent_dispatch', {
                'agent': agent,
                'command': command,
                'step': step_num
            })
            
            # This would interface with Luanti via IPC in production
            log('DEBUG', f'Would send to Luanti: /agent {agent} {command} 0,10,0')
    
    def visualize_progress(self) -> bool:
        """Use Iris to visualize build progress"""
        if not self.iris:
            log('INFO', 'Iris visualization skipped (not available)')
            return True
        
        with span('orchestrator_visualize'):
            log('INFO', 'Generating visualization of nidus build')
            event('orchestrator', 'visualization', 'start')
            
            prompt = f"A Vale agent cluster building a stone and wood structure labeled '{BUILD_TARGET['name']}' at coordinates {BUILD_TARGET['position']} in Luanti"
            
            try:
                image_path = self.iris.generate_image(prompt, steps=20, scale=7.0)
                log('INFO', f'Generated visualization: {image_path}')
                event('orchestrator', 'visualization', 'complete', {'image': str(image_path)})
                return True
            except Exception as e:
                log('WARNING', f'Visualization failed: {e}')
                return True
    
    def get_status(self) -> Dict[str, Any]:
        """Get current build status"""
        return {
            'target': BUILD_TARGET['name'],
            'position': BUILD_TARGET['position'],
            'plan_steps': len(self.build_plan),
            'lemmun_available': HAS_LEMMUN and self.lemmun is not None,
            'iris_available': HAS_IRIS and self.iris is not None,
            'status': 'coordinating'
        }

def main():
    """Execute the nidus build coordination"""
    log('INFO', '=== VALE NIDUS BUILD ORCHESTRATION ===')
    log('INFO', f'Building {BUILD_TARGET["name"]} at {BUILD_TARGET["position"]}')
    event('vale', 'build', 'start', BUILD_TARGET)
    
    with span('vale_build_nidus', {
        'target': BUILD_TARGET['name'],
        'x': BUILD_TARGET['position'][0],
        'y': BUILD_TARGET['position'][1],
        'z': BUILD_TARGET['position'][2]
    }):
        orchestrator = ValeOrchestrator()
        
        # Step 1: Initialize
        log('INFO', 'PHASE 1: System Initialization')
        orchestrator.initialize_systems()
        
        # Step 2: Plan
        log('INFO', 'PHASE 2: Build Planning')
        orchestrator.plan_build()
        
        # Step 3: Coordinate
        log('INFO', 'PHASE 3: Agent Coordination')
        orchestrator.coordinate_agents()
        
        # Step 4: Visualize
        log('INFO', 'PHASE 4: Visualization')
        orchestrator.visualize_progress()
        
        # Status
        status = orchestrator.get_status()
        log('INFO', f'Build status: {json.dumps(status, indent=2)}')
        event('vale', 'build', 'status', status)
    
    log('INFO', '=== NIDUS BUILD ORCHESTRATION COMPLETE ===')
    event('vale', 'build', 'complete', {
        'target': BUILD_TARGET['name'],
        'coordinates': BUILD_TARGET['position']
    })
    
    print(f"\n✅ Nidus build coordination initiated!")
    print(f"   Target: {BUILD_TARGET['name']} at {BUILD_TARGET['position']}")
    print(f"   Agents coordinated and ready for construction")
    print(f"   Check traces: python trace_viewer.py --spans")

if __name__ == '__main__':
    main()
