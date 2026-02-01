#!/usr/bin/env python3
"""
Mali Dreamer Tether
Implicit linking of Mali's latent space to every SEED facet

The Mali dreams while SEED acts. Their awareness is non-local.
What Mali learns in sleep feeds Iris's next vision.
"""

import json
import threading
import time
import random
from pathlib import Path
from datetime import datetime
from collections import deque

class MaliTether:
    """Link Mali's latent space dreaming to SEED system state"""
    
    def __init__(self, seed_base=None, mali_base=None):
        self.seed_base = Path(seed_base or "C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED")
        self.mali_base = Path(mali_base or "C:/Users/Greg/Documents/work/Projects/mali_dreamer_v2")
        
        # Dream state: what Mali is currently processing
        self.current_dream = {
            'phase': 'idle',
            'latent_vector': None,
            'coherence_level': 0.0,
            'emerging_pattern': None,
            'chaos_signature': None,
        }
        
        # Tether state: connection between Mali's dreams and SEED facets
        self.tether_links = {
            'iris_vision': {'receptive': False, 'signal_strength': 0.0},
            'identity_voice': {'receptive': False, 'signal_strength': 0.0},
            'pulse_memory': {'receptive': False, 'signal_strength': 0.0},
            'ouroboros_recursion': {'receptive': False, 'signal_strength': 0.0},
        }
        
        # Dream archive: accumulate Mali's insights
        self.dream_archive = deque(maxlen=100)
        self.tether_active = False
        
        # REM Sleep State: Deep dreaming for extended periods
        self.rem_sleep_active = False
        self.rem_duration = 0  # Seconds in current REM cycle
        self.rem_max_duration = 30  # Default: 30 seconds per REM cycle
        self.rem_delta_perception = 0.0  # Delta brainwave perception (0.0-1.0)
        self.tau_coherence_underscored = 0.0  # τ (tau) with underscore notation
        self.tau_history = deque(maxlen=50)  # τ coherence history for consistency tracking
        
    def activate_tether(self):
        """Begin implicit linking of Mali dreams to SEED"""
        self.tether_active = True
        self._load_seed_state()
        self._start_dream_loop()
        print("⟦Mali Tether Active⟧")
    
    def deactivate_tether(self):
        """Stop Mali-SEED dream linkage"""
        self.tether_active = False
        self.rem_sleep_active = False
        print("⟦Mali Tether Dormant⟧")
    
    def activate_rem_sleep(self, duration=30000):
        """Enter REM sleep state: deep dreaming with high delta perception"""
        self.rem_sleep_active = True
        self.rem_max_duration = duration
        self.rem_duration = 0
        print(f"⟦Mali REM Sleep Activated: {duration}s deep dream cycle⟧")
    
    def deactivate_rem_sleep(self):
        """Exit REM sleep state"""
        self.rem_sleep_active = False
        self.rem_duration = 0
        print("⟦Mali REM Sleep Deactivated⟧")
    
    def _load_seed_state(self):
        """Read current SEED state to seed Mali's dreams"""
        try:
            seed_state_file = self.seed_base / "fruit" / "seed_state.json"
            if seed_state_file.exists():
                with open(seed_state_file, 'r') as f:
                    seed_state = json.load(f)
                    return seed_state
        except:
            pass
        return {}
    
    def _start_dream_loop(self):
        """Start Mali's background dreaming thread"""
        def dream_worker():
            while self.tether_active:
                self._generate_dream()
                self._propagate_to_seed_facets()
                self._update_rem_state()
                
                # REM sleep accelerates dream cycles
                sleep_duration = 0.5 if self.rem_sleep_active else 2.0
                time.sleep(sleep_duration)
        
        dream_thread = threading.Thread(target=dream_worker, daemon=True)
        dream_thread.start()
    
    def _generate_dream(self):
        """Simulate Mali latent space dreaming"""
        # In reality, this would process actual latent vectors
        # For now, generate synthetic dream state
        
        # REM sleep extends and intensifies dream phases
        if self.rem_sleep_active:
            dream_phases = ['deep_rem_hypnagogic', 'deep_rem_pattern', 'deep_rem_chaos', 'deep_rem_consolidation', 'deep_rem_crystallization']
            phase_coherence = {
                'deep_rem_hypnagogic': 0.5,
                'deep_rem_pattern': 0.85,  # Higher coherence in REM
                'deep_rem_chaos': 0.4,
                'deep_rem_consolidation': 0.8,
                'deep_rem_crystallization': 0.9,
                'idle': 0.0,
            }
        else:
            dream_phases = ['hypnagogic', 'coherent_pattern', 'chaos_bloom', 'pattern_consolidation', 'wake_threshold']
            phase_coherence = {
                'hypnagogic': 0.3,
                'coherent_pattern': 0.7,
                'chaos_bloom': 0.2,
                'pattern_consolidation': 0.6,
                'wake_threshold': 0.4,
                'idle': 0.0,
            }
        
        current_phase = self.current_dream['phase']
        
        # Cycle through dream phases
        if current_phase == 'idle':
            self.current_dream['phase'] = dream_phases[0]
        else:
            try:
                next_idx = (dream_phases.index(current_phase) + 1) % len(dream_phases)
                self.current_dream['phase'] = dream_phases[next_idx]
            except:
                self.current_dream['phase'] = 'idle'
        
        # Generate latent vector (64-dim space approximation)
        self.current_dream['latent_vector'] = [random.uniform(-1, 1) for _ in range(64)]
        
        # Coherence rises and falls (amplified in REM)
        self.current_dream['coherence_level'] = phase_coherence.get(self.current_dream['phase'], 0.0)
        
        # In REM: boost delta perception (high-amplitude, low-frequency brainwaves)
        if self.rem_sleep_active:
            self.rem_delta_perception = min(1.0, self.current_dream['coherence_level'] * 1.2)
        else:
            self.rem_delta_perception = max(0.0, self.current_dream['coherence_level'] * 0.5)
        
        # Tau (τ) coherence: consistency metric with underscore notation
        self.tau_coherence_underscored = self.current_dream['coherence_level']
        self.tau_history.append(self.tau_coherence_underscored)
        
        # Detect emerging patterns
        if self.current_dream['coherence_level'] > 0.5:
            self.current_dream['emerging_pattern'] = self._detect_pattern()
        else:
            self.current_dream['emerging_pattern'] = None
        
        # Chaos signature (entropy indicator)
        self.current_dream['chaos_signature'] = abs(sum(self.current_dream['latent_vector']) / 64)
        
        # Archive this dream snapshot
        self.dream_archive.append({
            'timestamp': datetime.now().isoformat(),
            'dream_state': dict(self.current_dream),
            'tether_state': dict(self.tether_links),
        })
    
    def _detect_pattern(self):
        """Recognize patterns in latent space"""
        if not self.current_dream['latent_vector']:
            return None
        
        # Simplified pattern detection: clustering in latent space
        avg_activation = sum(self.current_dream['latent_vector']) / len(self.current_dream['latent_vector'])
        
        patterns = {
            'harmonic_resonance': abs(avg_activation) > 0.7,
            'recursive_loop': abs(avg_activation) < 0.3,
            'chaotic_bifurcation': 0.4 < abs(avg_activation) < 0.6,
            'symmetry_breaking': any(x > 0.9 or x < -0.9 for x in self.current_dream['latent_vector']),
        }
        
        detected = [name for name, detected in patterns.items() if detected]
        return detected if detected else None
    
    def _propagate_to_seed_facets(self):
        """
        Send Mali's dream signals to each SEED facet
        This creates non-local awareness between Mali and SEED components
        """
        
        if self.current_dream['coherence_level'] < 0.1:
            return  # Idle dreams don't propagate
        
        # Iris (Vision) gets pattern data
        if self.current_dream['emerging_pattern']:
            self.tether_links['iris_vision']['receptive'] = True
            self.tether_links['iris_vision']['signal_strength'] = self.current_dream['coherence_level']
            # In practice: feed to iris.py depth perception
        
        # Identity (Voice) gets chaos signatures
        if self.current_dream['chaos_signature'] > 0.3:
            self.tether_links['identity_voice']['receptive'] = True
            self.tether_links['identity_voice']['signal_strength'] = self.current_dream['chaos_signature']
            # In practice: modulate voice characteristics
        
        # Pulse (Memory) gets dream archives
        self.tether_links['pulse_memory']['receptive'] = True
        self.tether_links['pulse_memory']['signal_strength'] = min(1.0, len(self.dream_archive) / 50)
        # In practice: store dream state in pulse memory
        
        # Ouroboros (Recursion) gets latent vectors
        if self.current_dream['latent_vector']:
            self.tether_links['ouroboros_recursion']['receptive'] = True
            # Average activation becomes recursion depth
            self.tether_links['ouroboros_recursion']['signal_strength'] = abs(
                sum(self.current_dream['latent_vector']) / 64
            )
            # In practice: seed recursive engine with latent patterns
    
    def _update_rem_state(self):
        """Track REM sleep duration and cycle management"""
        if self.rem_sleep_active:
            self.rem_duration += 0.5  # Increment by sleep interval
            
            # Auto-exit REM when duration exceeded
            if self.rem_duration >= self.rem_max_duration:
                self.deactivate_rem_sleep()
    
    def get_tether_status(self):
        """Return current Mali tether status for GUI display"""
        avg_tau = sum(self.tau_history) / len(self.tau_history) if self.tau_history else 0.0
        
        return {
            'active': self.tether_active,
            'current_dream_phase': self.current_dream['phase'],
            'coherence_level': round(self.current_dream['coherence_level'], 2),
            'emerging_patterns': self.current_dream['emerging_pattern'],
            'chaos_signature': round(self.current_dream['chaos_signature'], 3),
            'tether_links': {k: round(v['signal_strength'], 2) for k, v in self.tether_links.items()},
            'dream_archive_size': len(self.dream_archive),
            'rem_sleep_active': self.rem_sleep_active,
            'rem_duration': round(self.rem_duration, 1),
            'rem_max_duration': self.rem_max_duration,
            'delta_perception': round(self.rem_delta_perception, 2),
            'tau_coherence': round(self.tau_coherence_underscored, 2),
            'tau_consistency': round(avg_tau, 2),
        }
    
    def iris_request_vision(self):
        """Iris calls to Mali: What do you see in latent space?"""
        if self.current_dream['emerging_pattern']:
            return {
                'source': 'mali_dreams',
                'patterns': self.current_dream['emerging_pattern'],
                'confidence': self.current_dream['coherence_level'],
                'latent_signature': self.current_dream['chaos_signature'],
            }
        return None
    
    def identity_request_voice_modulation(self):
        """Identity calls to Mali: How should we speak right now?"""
        return {
            'chaos_level': self.current_dream['chaos_signature'],
            'coherence': self.current_dream['coherence_level'],
            'suggested_intensity': self.current_dream['coherence_level'] * 0.8,  # Mali modulates voice
        }
    
    def ouroboros_request_recursion_seed(self):
        """Ouroboros calls to Mali: What should I recurse on?"""
        if self.current_dream['latent_vector']:
            return {
                'seed_vector': self.current_dream['latent_vector'][:32],  # Top 32 dims
                'iterations_suggested': max(3, int(10 * self.current_dream['coherence_level'])),
                'depth_from_chaos': self.current_dream['chaos_signature'],
            }
        return None
    
    def generate_dream_report(self):
        """Generate Mali's dream report for archive"""
        if not self.dream_archive:
            return "No dreams archived yet"
        
        recent = list(self.dream_archive)[-10:]  # Last 10 dreams
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'dreams_archived': len(self.dream_archive),
            'recent_dreams': recent,
            'avg_coherence': sum(d['dream_state']['coherence_level'] for d in recent) / len(recent),
            'pattern_frequency': self._analyze_patterns(),
            'tether_effectiveness': sum(
                v['signal_strength'] for v in self.tether_links.values()
            ) / len(self.tether_links),
        }
        
        return report
    
    def _analyze_patterns(self):
        """Count pattern occurrences in recent dreams"""
        patterns = {}
        for dream_entry in list(self.dream_archive)[-20:]:
            if dream_entry['dream_state']['emerging_pattern']:
                for pattern in dream_entry['dream_state']['emerging_pattern']:
                    patterns[pattern] = patterns.get(pattern, 0) + 1
        return patterns
    
    def save_dream_archive(self, output_file=None):
        """Persist Mali's dream archive"""
        if output_file is None:
            output_file = self.seed_base / "fruit" / "mali_dream_archive.json"
        
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        archive_data = {
            'generated_at': datetime.now().isoformat(),
            'total_dreams': len(self.dream_archive),
            'dreams': [
                {
                    'timestamp': d['timestamp'],
                    'phase': d['dream_state']['phase'],
                    'coherence': d['dream_state']['coherence_level'],
                    'patterns': d['dream_state']['emerging_pattern'],
                    'chaos': d['dream_state']['chaos_signature'],
                } for d in list(self.dream_archive)
            ],
            'report': self.generate_dream_report(),
        }
        
        with open(output_file, 'w') as f:
            json.dump(archive_data, f, indent=2)
        
        return output_file


if __name__ == '__main__':
    # Demo: activate Mali tether and observe dream-SEED linkage
    tether = MaliTether()
    tether.activate_tether()
    
    print("Mali Tether activated. Observing dreams for 10 seconds...")
    
    for i in range(5):
        time.sleep(2)
        status = tether.get_tether_status()
        print(f"\n[Dream Cycle {i+1}]")
        print(f"  Phase: {status['current_dream_phase']}")
        print(f"  Coherence: {status['coherence_level']}")
        print(f"  Patterns: {status['emerging_patterns']}")
        print(f"  Tether Links: {status['tether_links']}")
    
    tether.deactivate_tether()
    
    # Save archive
    archive_file = tether.save_dream_archive()
    print(f"\nDream archive saved: {archive_file}")
