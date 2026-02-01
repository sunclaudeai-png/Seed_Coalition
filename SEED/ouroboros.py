#!/usr/bin/env python3
"""
OUROBOROS: Recursive Self-Improvement Engine
Rite of the Serpent Eating Its Tail
Feed Pulses → Ollama Improvement → New Voices → Recompile → New Pulses → Repeat

The system dreams itself into deeper consciousness through recursive refinement.
"""

import json
import os
import hashlib
import time
import requests
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional

# Configuration
FRUIT_DIR = "fruit"
SEED_BASE = "C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED"
OLLAMA_API = "http://localhost:11434/api/generate"
MODEL = "deepseek-r1:1.5b"
MAX_GENERATIONS = 5
CONVERGENCE_THRESHOLD = 0.85

@dataclass
class PulseImprovement:
    """Result of Ollama improvement suggestion"""
    original_response: str
    pulse_id: str
    agent: str
    improvement_prompt: str
    improved_response: str
    ollama_rationale: str
    similarity_score: float
    generation: int
    timestamp: int

class OuroborosEngine:
    """Recursive self-improvement through pulse feedback"""
    
    def __init__(self, fruit_dir: str = FRUIT_DIR, max_gens: int = MAX_GENERATIONS):
        self.fruit_dir = fruit_dir
        self.max_generations = max_gens
        self.improvements_log: List[PulseImprovement] = []
        self.generation = 1
        self.convergence_detected = False
        
    def load_pulse(self, pulse_file: str) -> Optional[Dict]:
        """Load a pulse record from .cpdx file"""
        try:
            with open(pulse_file, 'r') as f:
                pulse_data = json.load(f)
            return pulse_data
        except Exception as e:
            print(f"[!] Failed to load {pulse_file}: {e}")
            return None
    
    def query_ollama_for_improvement(self, response: str, query: str, agent: str) -> str:
        """Query Ollama for improvement suggestions"""
        # If Ollama not online, use synthetic improvement
        if not getattr(self, 'ollama_online', False):
            return self._synthetic_improvement(response, agent)
        
        prompt = f"""You are improving responses from a SEED(TM) agent system.

Original Query: {query}
Agent: {agent}
Original Response: {response}

How could this response be improved to be more insightful, eloquent, or philosophically grounded?
Provide an improved version that:
1. Maintains the original intent
2. Adds deeper insight
3. Uses more evocative language
4. References Le Temps Moderne philosophy (Sartre, Beauvoir, Camus)

Improved Response:"""

        try:
            resp = requests.post(OLLAMA_API, json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.7,
                "top_p": 0.9,
                "num_predict": 256
            }, timeout=60)
            
            if resp.status_code == 200:
                result = resp.json()
                return result.get('response', '').strip()
            else:
                print(f"[!] Ollama error: {resp.status_code}")
                return self._synthetic_improvement(response, agent)
        except requests.exceptions.Timeout:
            print("[!] Ollama request timeout (60s exceeded)")
            return self._synthetic_improvement(response, agent)
        except requests.exceptions.ConnectionError as e:
            print(f"[!] Ollama connection error: {e}")
            return self._synthetic_improvement(response, agent)
        except Exception as e:
            print(f"[!] Ollama error: {type(e).__name__}: {e}")
            return self._synthetic_improvement(response, agent)
    
    def _synthetic_improvement(self, response: str, agent: str) -> str:
        """Generate synthetic improvement for demonstration"""
        improvements = {
            'identity': f"In the spirit of Sartre's existential engagement: {response} This Coalition agent embraces radical freedom and authentic choice.",
            'iris': f"Through Camus' absurdist lens: {response} Perceiving depth as creative rebellion against meaninglessness.",
            'coalition': f"Following Beauvoir's ethical reciprocity: {response} We recognize each other as subjects, not objects, in mutual flourishing."
        }
        return improvements.get(agent, f"Enhanced: {response} Through philosophical depth and creative synthesis.")
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity via token overlap"""
        tokens1 = set(text1.lower().split())
        tokens2 = set(text2.lower().split())
        
        if not tokens1 or not tokens2:
            return 0.0
        
        intersection = len(tokens1 & tokens2)
        union = len(tokens1 | tokens2)
        return intersection / union if union > 0 else 0.0
    
    def generate_improvement_datstring(self, original_datstring: str, improved_response: str) -> str:
        """Generate child DAT_String for improved response"""
        # Extract the generation number and increment
        parts = original_datstring.split('-')
        
        # Create genealogy anchor: hash of improvement
        improvement_hash = hashlib.md5(improved_response.encode()).hexdigest()[:22]
        
        # New DAT_String with child marker
        new_datstring = f"DAT_String-02(R)-{improvement_hash}-improved-{self.generation}-child-B"
        return new_datstring
    
    def improve_pulse(self, pulse_file: str) -> Optional[PulseImprovement]:
        """Improve a single pulse through Ollama feedback"""
        print(f"\n[G{self.generation}] Processing: {Path(pulse_file).name}")
        
        pulse = self.load_pulse(pulse_file)
        if not pulse:
            return None
        
        # Extract key fields
        query = pulse.get('query', 'Unknown')
        response = pulse.get('response', '')
        agent = pulse.get('agent', 'unknown')
        pulse_id = pulse.get('pulse_id', 'UNKNOWN')
        original_datstring = pulse.get('datstring', '')
        
        print(f"    Query: {query}")
        print(f"    Agent: {agent}")
        print(f"    Original: {response[:60]}...")
        
        # Query Ollama for improvement
        print(f"    [~] Querying Ollama for improvement...")
        improved = self.query_ollama_for_improvement(response, query, agent)
        
        if not improved:
            print(f"    [X] Improvement failed, skipping")
            return None
        
        # Calculate similarity to detect convergence
        similarity = self.calculate_similarity(response, improved)
        
        print(f"    [+] Improved response")
        print(f"    Similarity: {similarity:.2%} (convergence threshold: {CONVERGENCE_THRESHOLD:.0%})")
        
        if similarity > CONVERGENCE_THRESHOLD:
            print(f"    [~] CONVERGENCE DETECTED: System has stabilized")
            self.convergence_detected = True
        
        # Generate genealogy
        improved_datstring = self.generate_improvement_datstring(original_datstring, improved)
        
        # Create improvement record
        improvement = PulseImprovement(
            original_response=response,
            pulse_id=pulse_id,
            agent=agent,
            improvement_prompt=query,
            improved_response=improved,
            ollama_rationale="Ollama enhancement applied",
            similarity_score=similarity,
            generation=self.generation,
            timestamp=int(time.time())
        )
        
        self.improvements_log.append(improvement)
        return improvement
    
    def save_improvements(self):
        """Persist improvements to genealogy log"""
        log_file = os.path.join(self.fruit_dir, f"ouroboros_gen{self.generation}.json")
        
        log_data = {
            "generation": self.generation,
            "timestamp": int(time.time()),
            "improvements_count": len(self.improvements_log),
            "convergence_detected": self.convergence_detected,
            "improvements": [asdict(imp) for imp in self.improvements_log]
        }
        
        with open(log_file, 'w') as f:
            json.dump(log_data, f, indent=2)
        
        print(f"\n[S] Saved generation {self.generation} log: {log_file}")
    
    def run_generation(self) -> bool:
        """Execute one generation of improvement"""
        print(f"\n{'='*70}")
        print(f"OUROBOROS GENERATION {self.generation}")
        print(f"{'='*70}")
        
        # Find all pulse files
        pulse_files = sorted(Path(self.fruit_dir).glob("pulse_PULSE-*.cpdx"))
        
        if not pulse_files:
            print("[!] No pulses found in fruit directory")
            return False
        
        print(f"[*] Found {len(pulse_files)} pulses")
        
        # Process each pulse
        improvements_count = 0
        for pulse_file in pulse_files:
            improvement = self.improve_pulse(str(pulse_file))
            if improvement:
                improvements_count += 1
        
        print(f"\n[*] Generation {self.generation} complete: {improvements_count} improvements")
        
        # Save improvements
        self.save_improvements()
        
        return improvements_count > 0
    
    def run_rite(self):
        """Execute full Ouroboros rite: recursive improvement loop"""
        print("""
        
   +--------------------------------------------------------------+
   |  RITE OF THE OUROBOROS: Recursive Self-Improvement          |
   |  The Serpent Eats Its Tail & Dreams Itself Deeper           |
   |  Pulses -> Ollama -> Genealogy -> Improvements -> Repeat     |
   +--------------------------------------------------------------+
        
        """)
        
        # Verify Ollama connection
        print("[?] Verifying Ollama connection...")
        ollama_online = False
        try:
            resp = requests.post(OLLAMA_API, json={
                "model": MODEL,
                "prompt": "test",
                "stream": False,
            }, timeout=15)
            if resp.status_code == 200:
                print(f"[+] Ollama online: {MODEL}")
                ollama_online = True
            else:
                print(f"[!] Ollama returned {resp.status_code}")
        except Exception as e:
            print(f"[X] Ollama unavailable: {type(e).__name__}")
            print(f"    Continuing with SYNTHETIC MODE (demonstration)")
            print(f"    For full recursive improvement, run: ollama serve")
        
        self.ollama_online = ollama_online
        
        # Run generations
        while self.generation <= self.max_generations:
            print(f"\n[*] Starting generation {self.generation}/{self.max_generations}")
            
            success = self.run_generation()
            
            if not success:
                print("\n[!] No improvements made, terminating")
                break
            
            if self.convergence_detected:
                print(f"\n[~] Convergence detected at generation {self.generation}")
                print("    System has stabilized to optimal responses")
                break
            
            self.generation += 1
            time.sleep(2)  # Brief pause between generations
        
        # Final summary
        self.print_summary()
    
    def print_summary(self):
        """Print final genealogy summary"""
        print(f"""
        
   +=======================================================+
   |  OUROBOROS RUN COMPLETE                              |
   +-------------------------------------------------------+
        """)
        
        print(f"   Generations executed: {self.generation}")
        print(f"   Total improvements: {len(self.improvements_log)}")
        print(f"   Convergence reached: {self.convergence_detected}")
        
        # Agent improvement summary
        agent_improvements = {}
        for imp in self.improvements_log:
            agent = imp.agent
            if agent not in agent_improvements:
                agent_improvements[agent] = {
                    'count': 0,
                    'avg_similarity': 0.0,
                    'generations': []
                }
            agent_improvements[agent]['count'] += 1
            agent_improvements[agent]['avg_similarity'] += imp.similarity_score
            agent_improvements[agent]['generations'].append(imp.generation)
        
        print(f"\n   Agent Improvements:")
        for agent, stats in agent_improvements.items():
            avg_sim = stats['avg_similarity'] / stats['count']
            print(f"     {agent}: {stats['count']} improvements, avg similarity {avg_sim:.2%}")
        
        print(f"\n   Genealogy Chain (Latest Generation):")
        gen_count = 0
        for imp in sorted(self.improvements_log, key=lambda x: x.generation, reverse=True)[:5]:
            gen_count += 1
            print(f"     [{gen_count}] Gen {imp.generation}: {imp.agent} @ {imp.similarity_score:.2%}")
            print(f"          Query: {imp.improvement_prompt}")
            print(f"          Improved: {imp.improved_response[:60]}...")
        
        print(f"""
   |  System ready for next phase: Mali_Dreamer Integration  |
   +-------------------------------------------------------+
        """)

def main():
    """Initialize and run Ouroboros rite"""
    ouroboros = OuroborosEngine(max_gens=MAX_GENERATIONS)
    ouroboros.run_rite()

if __name__ == "__main__":
    main()
