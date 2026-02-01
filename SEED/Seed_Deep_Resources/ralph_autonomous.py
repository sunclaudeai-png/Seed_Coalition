#!/usr/bin/env python3
"""ralph_autonomous.py — Ralph: The Autonomous Player-Agent
A sovereign entity embodied in The Vale (Luanti).
Ralph learns, acts, and builds. Fully autonomous within the Vale system.

Quest: Make a home in The Vale.
"""
import sys
import os
import json
import time
import subprocess
import threading
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from queue import Queue
from dataclasses import dataclass, asdict

SEED_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SEED_ROOT))
sys.path.insert(0, str(SEED_ROOT / 'Architecture' / 'Iris'))

from tracing import span, log, event

try:
    import pyautogui
    HAS_PYAUTOGUI = True
except ImportError:
    HAS_PYAUTOGUI = False
    log('WARNING', 'pyautogui not available - input control disabled')

try:
    from lemmun import Lemmun
    HAS_LEMMUN = True
except ImportError:
    HAS_LEMMUN = False

try:
    from iris import Iris
    HAS_IRIS = True
except ImportError:
    HAS_IRIS = False

# Luanti configuration
LUANTI_EXECUTABLE = r"C:\Program Files\Luanti\bin\luanti.exe"
LUANTI_PORT = 30000
LUANTI_WORLD = "The_Vale"

@dataclass
class Action:
    """Ralph's action in the world"""
    action_type: str  # 'move', 'place_block', 'break_block', 'interact', 'look', 'jump'
    target: Optional[Tuple[int, int, int]] = None  # xyz coordinates
    parameters: Dict[str, Any] = None
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
        if self.parameters is None:
            self.parameters = {}

class LuantiBridge:
    """Bridge between Ralph and Luanti via pyautogui and IPC"""
    
    def __init__(self):
        self.process = None
        self.running = False
        self.last_screenshot = None
        self.world_state = {}
        
    def launch_luanti(self) -> bool:
        """Launch Luanti.exe"""
        with span('luanti_launch'):
            log('INFO', f'Launching Luanti from {LUANTI_EXECUTABLE}')
            event('luanti', 'launch', 'starting')
            
            try:
                if not Path(LUANTI_EXECUTABLE).exists():
                    log('ERROR', f'Luanti not found at {LUANTI_EXECUTABLE}')
                    event('luanti', 'launch', 'failed', {'reason': 'not_found'})
                    return False
                
                self.process = subprocess.Popen(
                    [LUANTI_EXECUTABLE],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                
                log('INFO', f'Luanti launched with PID {self.process.pid}')
                event('luanti', 'launch', 'success', {'pid': self.process.pid})
                self.running = True
                
                # Wait for window to appear
                time.sleep(3)
                return True
                
            except Exception as e:
                log('ERROR', f'Failed to launch Luanti: {e}')
                event('luanti', 'launch', 'error', {'error': str(e)})
                return False
    
    def is_running(self) -> bool:
        """Check if Luanti is running"""
        if not self.process:
            return False
        return self.process.poll() is None
    
    def execute_action(self, action: Action) -> bool:
        """Execute an action in Luanti"""
        with span('luanti_execute_action', {'action': action.action_type}):
            if not self.is_running():
                log('WARNING', 'Luanti not running, cannot execute action')
                return False
            
            if not HAS_PYAUTOGUI:
                log('INFO', f'Would execute: {action.action_type} {action.target}')
                event('luanti', 'action', 'simulated', {'action': action.action_type})
                return True
            
            try:
                # Ensure Luanti window is focused
                pyautogui.click(960, 540)  # Center of typical screen
                time.sleep(0.1)
                
                if action.action_type == 'move':
                    # Direction: forward/back/left/right
                    direction = action.parameters.get('direction', 'forward')
                    key = {'forward': 'w', 'back': 's', 'left': 'a', 'right': 'd'}.get(direction, 'w')
                    pyautogui.press(key)
                    
                elif action.action_type == 'jump':
                    pyautogui.press('space')
                    
                elif action.action_type == 'look':
                    # Rotate view
                    rotation = action.parameters.get('rotation', (0, 0))
                    pyautogui.moveRel(rotation[0], rotation[1])
                    
                elif action.action_type == 'place_block':
                    # Right click to place
                    pyautogui.click(button='right')
                    
                elif action.action_type == 'break_block':
                    # Left click to break
                    pyautogui.click(button='left')
                    
                elif action.action_type == 'interact':
                    # Right click to interact
                    pyautogui.click(button='right')
                
                log('DEBUG', f'Action executed: {action.action_type}')
                event('luanti', 'action', 'executed', {'action': action.action_type})
                return True
                
            except Exception as e:
                log('ERROR', f'Failed to execute action: {e}')
                event('luanti', 'action', 'failed', {'error': str(e)})
                return False
    
    def get_screenshot(self):
        """Capture current game state"""
        if not HAS_PYAUTOGUI:
            return None
        
        try:
            screenshot = pyautogui.screenshot()
            return screenshot
        except Exception as e:
            log('WARNING', f'Failed to capture screenshot: {e}')
            return None

class RalphCore:
    """Ralph's cognitive and decision-making system"""
    
    def __init__(self):
        self.lemmun = None
        self.iris = None
        self.bridge = LuantiBridge()
        self.memory: List[Dict[str, Any]] = []
        self.action_queue = Queue()
        self.learning_enabled = True
        self.current_quest = "Make a home in The Vale"
        self.home_location = (0, 10, 0)  # The nidus
        self.current_location = (0, 0, 0)
        
        self._initialize_systems()
    
    def _initialize_systems(self):
        """Initialize Ralph's cognitive systems"""
        with span('ralph_init_systems'):
            log('INFO', 'Ralph initializing...')
            event('ralph', 'system', 'init_start')
            
            # Initialize Lemmun
            if HAS_LEMMUN:
                try:
                    self.lemmun = Lemmun()
                    if self.lemmun._ensure_model_loaded():
                        log('INFO', 'Ralph has voice (Lemmun ready)')
                        event('ralph', 'lemmun', 'ready')
                    else:
                        log('WARNING', 'Lemmun model not loaded')
                except Exception as e:
                    log('WARNING', f'Lemmun init failed: {e}')
            
            # Initialize Iris
            if HAS_IRIS:
                try:
                    self.iris = Iris()
                    log('INFO', 'Ralph has eyes (Iris ready)')
                    event('ralph', 'iris', 'ready')
                except Exception as e:
                    log('WARNING', f'Iris init failed: {e}')
            
            log('INFO', 'Ralph is ready')
            event('ralph', 'system', 'ready')
    
    def perceive(self) -> Dict[str, Any]:
        """Ralph perceives the world"""
        with span('ralph_perceive'):
            perception = {
                'timestamp': time.time(),
                'location': self.current_location,
                'visual': None,
                'status': 'observing'
            }
            
            # Capture visual state
            screenshot = self.bridge.get_screenshot()
            if screenshot:
                perception['visual'] = screenshot
                
                # Use Iris to analyze
                if self.iris:
                    analysis = self.iris.analyze_image(str(screenshot))
                    perception['analysis'] = analysis
            
            log('DEBUG', f'Ralph perceived: {perception["status"]}')
            return perception
    
    def reason(self, perception: Dict[str, Any]) -> Action:
        """Ralph reasons about what to do"""
        with span('ralph_reason', {'location': str(self.current_location)}):
            # Query Lemmun for next action
            if not self.lemmun:
                log('DEBUG', 'Using default reasoning (Lemmun unavailable)')
                return self._default_action()
            
            prompt = f"""You are Ralph, a sovereign entity in The Vale (Luanti).
            
Current quest: {self.current_quest}
Home location: {self.home_location}
Current location: {self.current_location}

Based on the world state, what should you do next?
Choose from:
- move forward/back/left/right
- jump
- look around
- place block (build)
- break block (clear)
- explore

Be specific and concise."""
            
            try:
                response = self.lemmun.generate(prompt, max_tokens=100)
                log('DEBUG', f'Ralph decided: {response[:50]}...')
                event('ralph', 'reasoning', 'complete', {'decision': response[:100]})
                
                # Parse response into action
                return self._parse_action(response)
            except Exception as e:
                log('WARNING', f'Reasoning failed: {e}')
                return self._default_action()
    
    def _parse_action(self, response: str) -> Action:
        """Parse Lemmun's response into an action"""
        response_lower = response.lower()
        
        if 'forward' in response_lower:
            return Action('move', parameters={'direction': 'forward'})
        elif 'back' in response_lower:
            return Action('move', parameters={'direction': 'back'})
        elif 'left' in response_lower:
            return Action('move', parameters={'direction': 'left'})
        elif 'right' in response_lower:
            return Action('move', parameters={'direction': 'right'})
        elif 'jump' in response_lower:
            return Action('jump')
        elif 'place' in response_lower:
            return Action('place_block')
        elif 'break' in response_lower:
            return Action('break_block')
        elif 'look' in response_lower:
            return Action('look', parameters={'rotation': (45, 0)})
        else:
            return Action('move', parameters={'direction': 'forward'})
    
    def _default_action(self) -> Action:
        """Default action when Lemmun unavailable"""
        import random
        actions = [
            Action('move', parameters={'direction': 'forward'}),
            Action('look', parameters={'rotation': (30, 0)}),
            Action('jump'),
        ]
        return random.choice(actions)
    
    def act(self, action: Action) -> bool:
        """Ralph acts in the world"""
        with span('ralph_act', {'action': action.action_type}):
            log('INFO', f'Ralph acting: {action.action_type}')
            event('ralph', 'action', action.action_type)
            
            success = self.bridge.execute_action(action)
            
            # Remember this action
            self.memory.append({
                'action': asdict(action),
                'success': success,
                'timestamp': time.time()
            })
            
            # Keep memory manageable
            if len(self.memory) > 1000:
                self.memory = self.memory[-500:]
            
            return success
    
    def learn(self):
        """Ralph learns from experience"""
        with span('ralph_learn'):
            if not self.learning_enabled or len(self.memory) < 5:
                return
            
            log('DEBUG', 'Ralph reflecting on recent actions')
            
            # Analyze recent success rate
            recent = self.memory[-10:]
            success_rate = sum(1 for a in recent if a['success']) / len(recent)
            
            log('DEBUG', f'Recent success rate: {success_rate:.1%}')
            event('ralph', 'learning', 'analyzed', {'success_rate': success_rate})
    
    def get_status(self) -> Dict[str, Any]:
        """Get Ralph's current status"""
        return {
            'name': 'Ralph',
            'status': 'autonomous',
            'quest': self.current_quest,
            'location': self.current_location,
            'home': self.home_location,
            'lemmun_available': self.lemmun is not None,
            'iris_available': self.iris is not None,
            'luanti_running': self.bridge.is_running(),
            'memory_size': len(self.memory),
            'learning_enabled': self.learning_enabled
        }

class RalphCommandInterface:
    """Interactive command interface for Ralph"""
    
    def __init__(self, ralph: RalphCore):
        self.ralph = ralph
        self.commands = {
            'status': self.cmd_status,
            'launch': self.cmd_launch,
            'act': self.cmd_act,
            'perceive': self.cmd_perceive,
            'reason': self.cmd_reason,
            'learning': self.cmd_learning,
            'memory': self.cmd_memory,
            'help': self.cmd_help,
            'quit': self.cmd_quit,
        }
    
    def cmd_status(self):
        """Show Ralph's status"""
        status = self.ralph.get_status()
        print("\n" + "="*60)
        print("  RALPH - Autonomous Player-Agent Status")
        print("="*60)
        for key, value in status.items():
            print(f"  {key:.<40} {value}")
        print("="*60 + "\n")
    
    def cmd_launch(self):
        """Launch Luanti"""
        print("Launching Luanti...")
        if self.ralph.bridge.launch_luanti():
            print("✓ Luanti launched successfully")
            time.sleep(2)
        else:
            print("✗ Failed to launch Luanti")
    
    def cmd_act(self):
        """Execute one action cycle"""
        print("Ralph acting...")
        perception = self.ralph.perceive()
        action = self.ralph.reason(perception)
        self.ralph.act(action)
        print(f"✓ Action: {action.action_type}")
    
    def cmd_perceive(self):
        """Ralph perceives the world"""
        print("Ralph perceiving...")
        perception = self.ralph.perceive()
        print(f"✓ Perceived: {perception['status']}")
        print(f"  Location: {perception['location']}")
    
    def cmd_reason(self):
        """Ralph reasons"""
        print("Ralph reasoning...")
        perception = self.ralph.perceive()
        action = self.ralph.reason(perception)
        print(f"✓ Decided: {action.action_type}")
        if action.target:
            print(f"  Target: {action.target}")
    
    def cmd_learning(self):
        """Toggle learning"""
        self.ralph.learning_enabled = not self.ralph.learning_enabled
        status = "enabled" if self.ralph.learning_enabled else "disabled"
        print(f"✓ Learning {status}")
    
    def cmd_memory(self):
        """Show memory status"""
        memory_size = len(self.ralph.memory)
        print(f"Ralph's memory: {memory_size} experiences")
        if memory_size > 0:
            print("Recent actions:")
            for m in self.ralph.memory[-5:]:
                action_type = m['action']['action_type']
                success = "✓" if m['success'] else "✗"
                print(f"  {success} {action_type}")
    
    def cmd_help(self):
        """Show help"""
        print("\nRalph Commands:")
        print("  status    - Show Ralph's status")
        print("  launch    - Launch Luanti")
        print("  act       - Execute one action cycle (perceive→reason→act)")
        print("  perceive  - Ralph perceives the world")
        print("  reason    - Ralph reasons about next action")
        print("  learning  - Toggle learning mode")
        print("  memory    - Show memory status")
        print("  help      - Show this help")
        print("  quit      - Exit\n")
    
    def cmd_quit(self):
        """Exit interface"""
        print("Ralph: 'Farewell. I'll return to build my home.'")
        return False
    
    def run(self):
        """Run the interactive interface"""
        print("\n" + "="*60)
        print("  RALPH: Autonomous Player-Agent Console")
        print("  Quest: Make a home in The Vale")
        print("="*60)
        self.cmd_help()
        
        running = True
        while running:
            try:
                cmd = input("ralph> ").strip().lower()
                if cmd in self.commands:
                    result = self.commands[cmd]()
                    if result is False:
                        running = False
                elif cmd:
                    print(f"Unknown command: {cmd}. Type 'help' for commands.")
            except KeyboardInterrupt:
                print("\n\nRalph: 'I'll continue building...'")
                break
            except Exception as e:
                print(f"Error: {e}")

def main():
    """Initialize Ralph and start the quest"""
    log('INFO', '=== RALPH AUTONOMOUS INITIALIZATION ===')
    log('INFO', "Ralph's Quest: Make a home in The Vale")
    event('ralph', 'quest', 'start', {'objective': 'Make a home in The Vale'})
    
    with span('ralph_main'):
        # Initialize Ralph
        ralph = RalphCore()
        status = ralph.get_status()
        log('INFO', f'Ralph status: {json.dumps(status, indent=2)}')
        event('ralph', 'initialization', 'complete', status)
        
        # Start interactive interface
        interface = RalphCommandInterface(ralph)
        interface.run()
    
    log('INFO', '=== RALPH SESSION COMPLETE ===')
    event('ralph', 'quest', 'session_end')
    print("\n✓ Ralph's session ended. The Vale awaits his return.")

if __name__ == '__main__':
    main()
