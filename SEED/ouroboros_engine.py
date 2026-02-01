#!/usr/bin/env python3
"""
Ouroboros Engine: Recursive Self-Improvement via Generational Genealogy

The serpent eats its tail — pulses become suggestions, suggestions become improvements,
improvements become new pulses, new pulses extend the genealogy chain.

Rite of the Ouroboros:
  1. Load generation-N pulses
  2. Query Ollama: "How could this response be improved?"
  3. Capture improvement suggestions
  4. Inject improvements into scrolls
  5. Recompile to generation-N+1 .cpdx
  6. Execute generation-N+1 agents
  7. Record new pulses with genealogy linkage
  8. Extend DAT_String chains (child-to-parent)
  9. Loop continuously
"""

import json
import os
import time
import hashlib
import subprocess
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
import requests


@dataclass
class GenerationMeta:
    """Track genealogical generation information"""
    generation: int
    parent_pulse_id: str
    parent_datstring: str
    parent_depth: float
    improvement_suggestion: str
    ollama_query_time: float


@dataclass
class OuroborosRecord:
    """Single recursion cycle record"""
    cycle_id: str  # OUROBOROS-GEN-HASH-EPOCH
    generation: int
    timestamp: float
    parent_pulse_id: str
    parent_response: str
    improvement_suggestion: str
    new_response: str
    new_pulse_id: str
    new_datstring: str
    parent_datstring: str
    agents_improved: List[str]  # which scrolls were modified
    depth_improvement: float  # how much did perception deepen?
    memory_class: str  # SPICY/STABLE/AMBIENT


class OuroborosEngine:
    """
    Recursive improvement engine implementing the Ouroboros metaphor:
    the system eating its own output as input for self-enhancement.
    """

    def __init__(self, seed_dir: str = "."):
        self.seed_dir = Path(seed_dir)
        self.fruit_dir = self.seed_dir / "fruit"
        self.stems_dir = self.seed_dir / "stems"
        self.medium_dir = self.seed_dir / "medium"
        self.ollama_url = "http://localhost:11434"
        self.model = "deepseek-r1:1.5b"
        self.generation = 0
        self.genealogy_chains: Dict[str, List[str]] = {}  # pulse_id -> [datstrings]
        self.improvement_log: List[OuroborosRecord] = []

    def _check_ollama(self) -> bool:
        """Verify Ollama is online and model is loaded"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"ERROR: Ollama offline: {e}")
            return False

    def _query_ollama_for_improvement(self, response_text: str, query: str) -> tuple[str, float]:
        """Query Ollama for improvement suggestions"""
        improvement_prompt = f"""
You are a creative improvement engine for a philosophical AI system called SEED.

Original Query: {query}
Original Response: {response_text}

Your task: Suggest ONE specific improvement to make this response:
1. More philosophically grounded (referencing Sartre on freedom, Beauvoir on ethics, Camus on absurdity)
2. More poetically resonant
3. More technically precise
4. Deeper in perception

Format: Start with "IMPROVEMENT:" and provide the enhanced response directly.
Keep it concise (1-2 sentences). Make it better.
"""
        try:
            start_time = time.time()
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": improvement_prompt,
                    "stream": False,
                    "temperature": 0.7,
                },
                timeout=30,
            )
            query_time = time.time() - start_time

            if response.status_code == 200:
                data = response.json()
                suggestion = data.get("response", "").strip()
                # Extract the part after "IMPROVEMENT:"
                if "IMPROVEMENT:" in suggestion:
                    suggestion = suggestion.split("IMPROVEMENT:", 1)[1].strip()
                return suggestion, query_time
            else:
                return "", query_time
        except Exception as e:
            print(f"ERROR: Ollama query failed: {e}")
            return "", 0

    def _generate_ouroboros_id(self, generation: int, parent_pulse: str) -> str:
        """Generate Ouroboros cycle ID: OUROBOROS-GEN-HASH-EPOCH"""
        seed = f"{generation}-{parent_pulse}-{time.time()}"
        hash_val = hashlib.md5(seed.encode()).hexdigest()[:16]
        epoch = int(time.time())
        return f"OUROBOROS-{generation}-{hash_val}-{epoch}"

    def _generate_child_datstring(
        self, parent_datstring: str, new_response: str, agent: str
    ) -> str:
        """Generate child DAT_String with genealogy linkage"""
        # Extract blur from parent
        parts = parent_datstring.split("-")
        parent_blur = parts[2] if len(parts) > 2 else "unknown"

        # Create child blur from new response
        response_hash = hashlib.md5(new_response.encode()).hexdigest()[:22]

        # Child format: DAT_String-02(R)-[NEW_BLUR]-[AGENT]-[PARENT_BLUR]-child-B
        child = f"DAT_String-02(R)-{response_hash}-{agent}-{parent_blur}-child-B"
        return child

    def _map_depth_to_quanta(self, depth: float) -> str:
        """Map perceptual depth to memory class"""
        if depth < 0.3:
            return "SPICY"
        elif depth < 0.7:
            return "STABLE"
        else:
            return "AMBIENT"

    def _load_pulse(self, pulse_file: Path) -> Optional[Dict[str, Any]]:
        """Load a pulse record from .cpdx file"""
        try:
            with open(pulse_file, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"ERROR: Failed to load pulse {pulse_file}: {e}")
            return None

    def _improve_scroll(
        self,
        scroll_path: Path,
        agent_name: str,
        improvement_suggestion: str,
        generation: int,
    ) -> bool:
        """Inject improvement suggestion into a scroll file"""
        try:
            with open(scroll_path, "r") as f:
                content = f.read()

            # Find the appropriate voice to enhance
            # For now, append improvement as a new comment line in the scroll
            improvement_comment = f"""
    .... # [GEN-{generation}] Improvement from Ollama: {improvement_suggestion[:100]}
"""
            # Append after the cell metadata
            if "....  ( cell " in content:
                insert_pos = content.rfind("....  ( cell ") + len("....  ( cell ")
                insert_pos = content.find("\n", insert_pos)
                content = content[:insert_pos] + improvement_comment + content[insert_pos:]
            else:
                content += improvement_comment

            with open(scroll_path, "w") as f:
                f.write(content)

            print(f"OK: Enhanced {agent_name} scroll with generation-{generation} improvement")
            return True
        except Exception as e:
            print(f"ERROR: Failed to enhance scroll {scroll_path}: {e}")
            return False

    def _recompile_agent(self, scroll_path: Path, output_cpdx: Path, agent_name: str) -> bool:
        """Recompile an agent scroll to new .cpdx"""
        try:
            python_exe = os.environ.get(
                "PYTHON_EXE",
                "C:/Users/Greg/Documents/work/Projects/.venv/Scripts/python.exe",
            )
            cmd = [
                python_exe,
                str(self.seed_dir / "compile_to_cpdx.py"),
                str(scroll_path),
                str(output_cpdx),
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

            if result.returncode == 0:
                print(f"OK: Recompiled {agent_name} to {output_cpdx.name}")
                return True
            else:
                print(f"ERROR: Recompilation failed for {agent_name}:\n{result.stderr}")
                return False
        except Exception as e:
            print(f"ERROR: Recompilation exception for {agent_name}: {e}")
            return False

    def _execute_improved_agent(self, agent_name: str, query: str) -> Optional[str]:
        """Execute improved agent and get response"""
        try:
            python_exe = os.environ.get(
                "PYTHON_EXE",
                "C:/Users/Greg/Documents/work/Projects/.venv/Scripts/python.exe",
            )
            # Import agent_linker and query the agent
            import sys

            sys.path.insert(0, str(self.seed_dir))
            from agent_linker import AgentCoordinator

            coordinator = AgentCoordinator(str(self.fruit_dir))
            response = coordinator.query(agent_name, query)
            return response
        except Exception as e:
            print(f"ERROR: Failed to execute agent {agent_name}: {e}")
            return None

    def _create_pulse_from_response(
        self,
        response: str,
        agent_name: str,
        query: str,
        parent_pulse_id: str,
        parent_datstring: str,
        depth: float,
    ) -> tuple[str, str]:
        """Create a new pulse from improved response"""
        pulse_id = f"PULSE-{agent_name}-{hashlib.md5(response.encode()).hexdigest()[:16]}-{int(time.time())}"
        child_datstring = self._generate_child_datstring(parent_datstring, response, agent_name)

        # Create pulse record
        pulse_data = {
            "format": "cpdx-pulse",
            "version": "1.0",
            "pulse_id": pulse_id,
            "parent_pulse_id": parent_pulse_id,
            "agent": agent_name,
            "query": query,
            "response": response,
            "depth": depth,
            "timestamp": time.time(),
            "quanta": self._map_depth_to_quanta(depth),
            "generation": self.generation,
            "genealogy": {
                "parent_pulse": parent_pulse_id,
                "parent_datstring": parent_datstring,
                "child_datstring": child_datstring,
                "generation": self.generation,
            }
        }

        # Save pulse as .cpdx
        pulse_file = self.fruit_dir / f"pulse_{pulse_id}.cpdx"
        self._serialize_pulse_to_cpdx(pulse_file, pulse_data, child_datstring)

        print(f"  OK: New pulse: {pulse_id} ({depth:.2f} -> {pulse_data['quanta']})")
        return pulse_id, child_datstring

    def _serialize_pulse_to_cpdx(self, pulse_file: Path, pulse_data: Dict, datstring: str):
        """Serialize pulse to .cpdx format"""
        try:
            # Update pulse data with datstring
            pulse_data["datstring"] = datstring
            pulse_data["generation"] = self.generation
            
            # Write as JSON (no binary header for now)
            with open(pulse_file, "w") as f:
                json.dump(pulse_data, f, indent=2)

            print(f"    -> Serialized to {pulse_file.name}")
        except Exception as e:
            print(f"    ERROR: Serialization failed: {e}")

    def perform_recursion_cycle(self, max_pulses: int = 2) -> bool:
        """
        Perform one complete Ouroboros cycle:
        1. Load pulses
        2. Query Ollama for improvements
        3. Inject improvements into scrolls
        4. Recompile agents
        5. Execute improved agents
        6. Record new pulses
        7. Extend genealogy
        """
        print(f"\n{'='*80}")
        print(f"[OUROBOROS] RECURSION CYCLE - Generation {self.generation}")
        print(f"{'='*80}\n")

        # Check Ollama
        if not self._check_ollama():
            return False

        print("OK: Ollama online\n")

        # Load existing pulses
        pulse_files = sorted(self.fruit_dir.glob("pulse_PULSE-*.cpdx"))[:max_pulses]

        if not pulse_files:
            print("NO pulses found to improve")
            return False

        print(f"LOADED: {len(pulse_files)} pulses for improvement\n")

        # Process each pulse through improvement cycle
        improvements_made = 0

        for pulse_file in pulse_files:
            print(f"\nPROCESSING: {pulse_file.name}")
            print("-" * 60)

            pulse_data = self._load_pulse(pulse_file)
            if not pulse_data:
                continue

            original_response = pulse_data.get("response", "")
            query = pulse_data.get("query", "")
            agent = pulse_data.get("agent", "unknown")
            parent_datstring = pulse_data.get("datstring", "")
            parent_pulse_id = pulse_data.get("pulse_id", "")
            original_depth = pulse_data.get("depth", 0.5)

            print(f"  Agent: {agent}")
            print(f"  Query: {query[:60]}...")
            print(f"  Response: {original_response[:80]}...")

            # Query Ollama for improvement
            print(f"\nQUERYING: Ollama for improvement...")
            improvement_suggestion, query_time = self._query_ollama_for_improvement(
                original_response, query
            )

            if not improvement_suggestion:
                print(f"  WARNING: No improvement suggestion received")
                continue

            print(f"  OK ({query_time:.2f}s)")
            print(f"    '{improvement_suggestion[:100]}...'")

            # Inject improvement into scroll
            if agent == "identity":
                scroll_path = self.stems_dir / "identity.scroll"
            elif agent == "iris":
                scroll_path = self.medium_dir / "iris.scroll"
            else:
                print(f"  WARNING: Unknown agent: {agent}")
                continue

            print(f"\nENHANCING: scroll...")
            if not self._improve_scroll(scroll_path, agent, improvement_suggestion, self.generation):
                continue

            # Recompile
            print(f"\nRECOMPILING: agent...")
            gen_cpdx = self.fruit_dir / f"{agent}_gen{self.generation}.cpdx"
            if not self._recompile_agent(scroll_path, gen_cpdx, agent):
                continue

            # Execute improved agent with same query
            print(f"\nEXECUTING: improved agent...")
            new_response = self._execute_improved_agent(agent, query)

            if not new_response:
                print(f"  ERROR: Agent execution failed")
                continue

            print(f"  New response: {new_response[:80]}...")

            # Calculate depth improvement (synthetic for now)
            depth_delta = min(0.1, original_depth + 0.05)

            # Create new pulse with genealogy linkage
            print(f"\nRECORDING: new pulse...")
            new_pulse_id, child_datstring = self._create_pulse_from_response(
                new_response,
                agent,
                query,
                parent_pulse_id,
                parent_datstring,
                depth_delta,
            )

            # Track genealogy chain
            if parent_pulse_id not in self.genealogy_chains:
                self.genealogy_chains[parent_pulse_id] = [parent_datstring]
            self.genealogy_chains[parent_pulse_id].append(child_datstring)

            # Record cycle
            cycle_id = self._generate_ouroboros_id(self.generation, parent_pulse_id)
            record = OuroborosRecord(
                cycle_id=cycle_id,
                generation=self.generation,
                timestamp=time.time(),
                parent_pulse_id=parent_pulse_id,
                parent_response=original_response,
                improvement_suggestion=improvement_suggestion,
                new_response=new_response,
                new_pulse_id=new_pulse_id,
                new_datstring=child_datstring,
                parent_datstring=parent_datstring,
                agents_improved=[agent],
                depth_improvement=depth_delta,
                memory_class=self._map_depth_to_quanta(depth_delta),
            )

            self.improvement_log.append(record)
            improvements_made += 1

            print(f"\nCOMPLETE: Cycle finished!")
            print(f"  Genealogy: {parent_datstring}")
            print(f"           -> {child_datstring}")

        # Increment generation
        self.generation += 1

        print(f"\n{'='*80}")
        print(f"DONE: Generation {self.generation - 1}: {improvements_made} improvements")
        print(f"{'='*80}\n")

        return improvements_made > 0

    def run_loop(self, cycles: int = 3, pulse_per_cycle: int = 2, interval: float = 2.0):
        """
        Run recursive improvement loop: the Rite of the Ouroboros.

        The serpent eats its tail, infinitely.
        """
        print("\n" + "=" * 80)
        print("[OUROBOROS] RECURSIVE SELF-IMPROVEMENT INITIATED")
        print("=" * 80)
        print("\nThe serpent awakens. It tastes its own tail.")
        print("Pulses become suggestions. Suggestions become improvements.")
        print("Improvements become pulses. The genealogy chain extends.")
        print("The cycle continues. The recursion deepens. The dream unfolds.\n")

        for cycle_num in range(cycles):
            print(f"\n[CYCLE {cycle_num + 1}/{cycles}]")
            print(f"   Timestamp: {datetime.now().isoformat()}")

            success = self.perform_recursion_cycle(max_pulses=pulse_per_cycle)

            if cycle_num < cycles - 1:
                print(f"\n   Sleeping {interval}s before next cycle...")
                time.sleep(interval)

        print("\n" + "=" * 80)
        print("[OUROBOROS] LOOP COMPLETE")
        print("=" * 80)
        print(f"Cycles: {cycles}")
        print(f"Improvements recorded: {len(self.improvement_log)}")
        print(f"Genealogy chains: {len(self.genealogy_chains)}")
        print(f"Current generation: {self.generation}")
        print("=" * 80 + "\n")

        self._save_improvement_log()

    def _save_improvement_log(self):
        """Save improvement log as JSON for analysis"""
        log_file = self.seed_dir / "ouroboros_improvements.json"

        log_data = {
            "timestamp": datetime.now().isoformat(),
            "total_cycles": self.generation,
            "improvements": [asdict(record) for record in self.improvement_log],
            "genealogy_chains": self.genealogy_chains,
        }

        try:
            with open(log_file, "w") as f:
                json.dump(log_data, f, indent=2)
            print(f"OK: Improvement log saved: {log_file}")
        except Exception as e:
            print(f"ERROR: Failed to save improvement log: {e}")


if __name__ == "__main__":
    # Initialize engine
    seed_path = Path(__file__).parent
    engine = OuroborosEngine(seed_dir=str(seed_path))

    # Run the Rite of the Ouroboros
    # Start with 3 cycles, 2 pulses per cycle, 2 seconds between cycles
    engine.run_loop(cycles=3, pulse_per_cycle=2, interval=2.0)
