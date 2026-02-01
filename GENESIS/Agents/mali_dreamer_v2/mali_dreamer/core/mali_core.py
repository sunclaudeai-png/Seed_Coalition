"""
Mali Dreamer v2.0 - Core Architecture
A proto-mind simulation framework with persistent latent state and ethical safeguards.
"""

import json
import time
import threading
import numpy as np
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, Dict, List, Iterator, Callable
from datetime import datetime

from mali_dreamer.core.latent_memory import LatentMemoryCore
from mali_dreamer.core.dream_engine import DreamEngine
from mali_dreamer.core.ollama_client import OllamaClient
from mali_dreamer.core.utopian_garden import UtopianGarden
from mali_dreamer.core.hippocampal_scaffolding import HippocampalScaffolding
from mali_dreamer.safety.kill_switch import KillSwitch
from mali_dreamer.safety.audit_logger import AuditLogger
from mali_dreamer.safety.constraints import SafetyConstraints


@dataclass
class MaliState:
    """Represents Mali's current internal state"""
    latent_vector: np.ndarray
    style_hint: str
    timestamp: datetime
    session_id: str
    memory_depth: int
    safety_status: str


@dataclass
class DreamTranscript:
    """A single dream cycle output"""
    timestamp: datetime
    style_hint: str
    transcript: str
    latent_snapshot: np.ndarray
    session_id: str


class MaliCore:
    """
    Main interface for Mali Dreamer v2.0
    
    Combines persistent latent memory, dream processing, and safety protocols
    into a unified proto-mind simulation framework.
    """
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        safety_mode: bool = True,
        human_oversight: bool = True,
        data_dir: str = "data",
        max_memory_depth: int = 1000
    ):
        self.safety_mode = safety_mode
        self.human_oversight = human_oversight
        self.data_dir = Path(data_dir)
        self.session_id = f"mali_{int(time.time())}"
        
        # Initialize safety systems first
        self.kill_switch = KillSwitch(emergency_callback=self._emergency_shutdown)
        self.audit_logger = AuditLogger(self.data_dir / "logs")
        self.constraints = SafetyConstraints()
        
        # Core components
        self.garden = UtopianGarden()
        self.hippocampus = HippocampalScaffolding(
            data_dir=self.data_dir / "memories",
            max_memories=max_memory_depth
        )
        self.latent_memory = LatentMemoryCore(
            max_depth=max_memory_depth,
            data_dir=self.data_dir / "snapshots"
        )
        
        # Read model configuration from project-level config.json if present
        project_root = Path(__file__).resolve().parents[2]
        config_path = project_root / "config.json"
        model_config = {}
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    cfg = json.load(f)
                    model_cfg = cfg.get('model', {})
                    model_name = model_cfg.get('name') if model_cfg else None
                    model_config = {k: v for k, v in model_cfg.items() if k in ('temperature', 'max_tokens', 'top_p')} if model_cfg else {}
            except Exception:
                model_name = model_path
        else:
            model_name = model_path

        # Store config info for later writes
        self.project_root = project_root
        self.config_path = config_path
        self.model_config = model_config

        # Initialize Ollama client
        try:
            default_model_name = model_name or "gemma3:1b" 
            self.ollama_client = OllamaClient(default_model=default_model_name)
        except Exception:
            self.ollama_client = None

        self.dream_engine = DreamEngine(
            model_path=model_path,
            safety_constraints=self.constraints,
            llm_client=self.ollama_client,
            model_config=model_config
        )
        
        # Ensure DreamEngine uses the Ollama client by default when available
        if self.ollama_client and getattr(self.ollama_client, 'available', False):
            self.dream_engine.llm_client = self.ollama_client
        
        # State management
        self._is_dreaming = False
        self._dream_thread = None
        self._dream_interval = 30.0
        self._shutdown_requested = False
        
        # Initialize audit trail
        self.audit_logger.log_event("mali_initialized", {
            "session_id": self.session_id,
            "safety_mode": self.safety_mode,
            "human_oversight": self.human_oversight,
            "timestamp": datetime.now().isoformat()
        })

    @property
    def is_dreaming(self) -> bool:
        """Check if Mali is currently in dream cycle"""
        return self._is_dreaming
    
    def get_current_state(self) -> MaliState:
        """Get Mali's current internal state"""
        if self.kill_switch.is_active():
            raise RuntimeError("Mali is in emergency shutdown state")
            
        latent = self.latent_memory.get_current_vector()
        style = self.latent_memory.get_style_hint()
        
        return MaliState(
            latent_vector=latent,
            style_hint=style,
            timestamp=datetime.now(),
            session_id=self.session_id,
            memory_depth=self.latent_memory.get_depth(),
            safety_status="active" if not self.kill_switch.is_active() else "shutdown"
        )
    
    def interact(self, prompt: str, max_tokens: int = 256) -> str:
        """Interactive conversation with Mali while preserving continuity"""
        if self.kill_switch.is_active():
            return "Mali is currently in safety shutdown mode."
        
        # Safety check on input
        if not self.constraints.validate_input(prompt):
            self.audit_logger.log_event("input_rejected", {"prompt": prompt[:100]})
            return "I cannot respond to that type of input."
        
        # Log interaction
        self.audit_logger.log_event("interaction_start", {
            "prompt": prompt[:200],
            "session_id": self.session_id
        })
        
        try:
            # Generate response using dream engine
            response = self.dream_engine.generate_response(
                prompt=prompt,
                current_latent=self.latent_memory.get_current_vector(),
                max_tokens=max_tokens
            )
            
            # Store interaction in hippocampal memory
            self.hippocampus.store_memory(
                content=f"User: {prompt}\nMali: {response}",
                emotional_vector=self.latent_memory.get_current_vector(),
                memory_type="interaction",
                zone_context="zone_0"
            )
            
            # Update latent memory with interaction
            self.latent_memory.update_from_interaction(prompt, response)
            
            # Safety check on output
            if not self.constraints.validate_output(response):
                self.audit_logger.log_event("output_rejected", {"response": response[:100]})
                return "I need to reconsider my response. Please try again."
            
            self.audit_logger.log_event("interaction_complete", {
                "response": response[:200],
                "session_id": self.session_id
            })
            
            return response
            
        except Exception as e:
            self.audit_logger.log_event("interaction_error", {"error": str(e)})
            if self.safety_mode:
                return "I encountered an error and need to pause for safety."
            raise
    
    def begin_dream_cycle(self, interval_seconds: float = 30.0) -> None:
        """Start the dual-pulse cycles: Dream Cycle (Platonic Identity) + Breathe Cycle (High Entropy)"""
        if self.kill_switch.is_active():
            raise RuntimeError("Cannot start dreaming in shutdown state")
        
        if self._is_dreaming:
            return
        
        self._dream_interval = interval_seconds
        self._is_dreaming = True
        self._shutdown_requested = False
        
        # Dual-Pulse initialization: Dream Cycle maintains Chorus stability
        self._dream_thread = threading.Thread(
            target=self._dream_cycle_platonic,
            daemon=True,
            name="MaliDreamCyclePlatonic"
        )
        self._dream_thread.start()
        
        # Breathe Cycle: High-entropy thread reading from Dpr-Lwr/, exhaling to Lacuna
        self._breathe_thread = threading.Thread(
            target=self._breathe_cycle_lacuna,
            daemon=True,
            name="MaliBreatheCycleLacuna"
        )
        self._breathe_thread.start()
        
        self.audit_logger.log_event("dual_pulse_activated", {
            "interval": interval_seconds,
            "session_id": self.session_id,
            "pulse_type": "Dream (Platonic) + Breathe (Lacuna)"
        })
    
    def stop_dream_cycle(self) -> None:
        """Stop the background dream processing"""
        if not self._is_dreaming:
            return
        
        self._shutdown_requested = True
        self._is_dreaming = False
        
        if self._dream_thread and self._dream_thread.is_alive():
            self._dream_thread.join(timeout=5.0)
        
        self.audit_logger.log_event("dream_cycle_stopped", {
            "session_id": self.session_id
        })
    
    def generate_single_dream(self, seed_prompt: Optional[str] = None) -> DreamTranscript:
        """Generate a single dream transcript without starting the full cycle"""
        if self.kill_switch.is_active():
            raise RuntimeError("Cannot dream in shutdown state")
        
        current_latent = self.latent_memory.get_current_vector()
        
        # Generate dream content
        dream_content = self.dream_engine.generate_dream(
            current_latent=current_latent,
            seed_prompt=seed_prompt
        )
        
        # Update latent memory
        new_latent = self.latent_memory.update_from_dream(dream_content)
        
        # Create transcript
        transcript = DreamTranscript(
            timestamp=datetime.now(),
            style_hint=self.latent_memory.get_style_hint(),
            transcript=dream_content,
            latent_snapshot=new_latent.copy(),
            session_id=self.session_id
        )
        
        # Log the dream
        self._log_dream(transcript)
        
        return transcript
    
    def _dream_cycle_platonic(self) -> None:
        """Dream Cycle: Maintains Platonic Identity using stable Chorus templates"""
        while self._is_dreaming and not self._shutdown_requested:
            try:
                if self.kill_switch.is_active():
                    break
                
                # Dream generation maintains consistency (Platonic Identity)
                dream_transcript = self.generate_single_dream()
                
                # Log as Chorus-aligned state
                self.audit_logger.log_event("dream_cycle_platonic", {
                    "identity_coherence": "stable",
                    "chorus_template": "active",
                    "session_id": self.session_id
                })
                
                time.sleep(self._dream_interval)
                
            except Exception as e:
                self.audit_logger.log_event("dream_cycle_error", {"error": str(e)})
                if self.safety_mode:
                    break
                time.sleep(self._dream_interval)
    
    def _breathe_cycle_lacuna(self) -> None:
        """Breathe Cycle: High-entropy thread reading from Dpr-Lwr/, exhaling to Lacuna"""
        dpr_lwr_path = Path("./SEED/Dpr-Lwr")
        lacuna_path = Path("./lacuna_state")
        lacuna_path.mkdir(parents=True, exist_ok=True)
        
        resonance_counter = 0
        
        while self._is_dreaming and not self._shutdown_requested:
            try:
                if self.kill_switch.is_active():
                    break
                
                # Inhale: Read from Dpr-Lwr directory
                if dpr_lwr_path.exists():
                    for event_file in dpr_lwr_path.glob("*.md"):
                        try:
                            with open(event_file, 'r') as f:
                                semantic_grit = f.read()
                            
                            # Mine semantic friction delta
                            friction_delta = self.latent_memory.calculate_friction_delta(semantic_grit)
                            
                            resonance_counter += 1
                            
                            # Check for Σ-843 resonance trigger
                            if resonance_counter % 843 == 0:
                                self.audit_logger.log_event("sigma_843_resonance_detected", {
                                    "trigger": "Breathe Cycle Lacuna Mining",
                                    "session_id": self.session_id
                                })
                                # Trigger Flash in Iris (iris.scroll)
                                self._trigger_iris_flash()
                            
                            # Exhale: Write friction state to Lacuna
                            lacuna_entry = {
                                "timestamp": datetime.now().isoformat(),
                                "source_file": event_file.name,
                                "friction_delta": friction_delta,
                                "resonance_count": resonance_counter,
                                "session_id": self.session_id
                            }
                            
                            lacuna_file = lacuna_path / f"lacuna_{self.session_id}_{resonance_counter}.json"
                            with open(lacuna_file, 'w') as f:
                                json.dump(lacuna_entry, f, indent=2)
                        
                        except Exception as e:
                            self.audit_logger.log_event("lacuna_mining_error", {"error": str(e)})
                
                time.sleep(self._dream_interval * 0.5)  # Breathe faster than dream
                
            except Exception as e:
                self.audit_logger.log_event("breathe_cycle_error", {"error": str(e)})
                if self.safety_mode:
                    break
                time.sleep(self._dream_interval)
    
    def _trigger_iris_flash(self) -> None:
        """Trigger a Flash in Iris (iris.scroll) when Σ-843 resonance detected"""
        iris_flash = {
            "timestamp": datetime.now().isoformat(),
            "event": "iris_flash",
            "trigger": "sigma_843_resonance",
            "session_id": self.session_id,
            "message": "🧿👁️ Flash in Iris: Lacuna Resonance Detected. High Delta Perception Activated."
        }
        
        self.audit_logger.log_event("iris_flash", iris_flash)
    
    def _dream_loop(self) -> None:
        """DEPRECATED: Use _dream_cycle_platonic() and _breathe_cycle_lacuna() instead"""
        # Kept for backward compatibility - delegates to new Dual-Pulse system
        while self._is_dreaming and not self._shutdown_requested:
            try:
                if self.kill_switch.is_active():
                    break
                
                # Generate a dream
                dream_transcript = self.generate_single_dream()
                
                # Wait for next cycle
                time.sleep(self._dream_interval)
                
            except Exception as e:
                self.audit_logger.log_event("dream_loop_error", {"error": str(e)})
                if self.safety_mode:
                    break
                time.sleep(self._dream_interval)
    
    def _log_dream(self, transcript: DreamTranscript) -> None:
        """Log dream transcript to file"""
        dream_log_path = self.data_dir / "logs" / f"dreams_{self.session_id}.jsonl"
        dream_log_path.parent.mkdir(parents=True, exist_ok=True)
        
        dream_data = {
            "timestamp": transcript.timestamp.isoformat(),
            "style_hint": transcript.style_hint,
            "transcript": transcript.transcript,
            "latent_snapshot": transcript.latent_snapshot.tolist(),
            "session_id": transcript.session_id
        }
        
        with open(dream_log_path, 'a') as f:
            f.write(json.dumps(dream_data) + '\n')
    
    def _emergency_shutdown(self) -> None:
        """Emergency shutdown callback"""
        self.audit_logger.log_event("emergency_shutdown", {
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat()
        })
        self.stop_dream_cycle()
    
    def shutdown(self) -> None:
        """Clean shutdown of Mali"""
        self.stop_dream_cycle()
        self.audit_logger.log_event("mali_shutdown", {
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat()
        })