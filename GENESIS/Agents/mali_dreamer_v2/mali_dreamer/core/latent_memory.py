"""
Mali Dreamer v2.0 - Latent Memory Core
Persistent latent state management with Lacuna Mining
"""

import numpy as np
import json
import hashlib
from pathlib import Path
from typing import Optional
from collections import defaultdict


class LatentMemoryCore:
    """
    Core latent memory system for Mali
    Implements friction-delta mining instead of Gaussian noise
    """
    
    def __init__(self, max_depth: int = 1000, data_dir: Path = None):
        self.max_depth = max_depth
        self.data_dir = Path(data_dir) if data_dir else Path("data/snapshots")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize latent vector (64-dimensional) WITHOUT Gaussian noise
        # Use zeros, will be updated via friction_delta
        self.current_vector = np.zeros(64, dtype=np.float32)
        
        self.history = []
        self.style_hints = ["serene", "curious", "dreamy", "contemplative"]
        
        # Semantic grit keywords (Goetic/Chorus) for mining
        self.semantic_keywords = {
            "goetic": ["invoke", "summon", "bind", "seal", "gate", "sphere"],
            "chorus": ["harmony", "resonance", "cadence", "frequency", "oscillation"],
            "exotic": ["chaos", "threshold", "lacuna", "threshold", "apogee"],
            "friction": ["tension", "resistance", "turbulence", "eddy", "vortex"]
        }
        self.keyword_frequency = defaultdict(int)
    
    def get_current_vector(self) -> np.ndarray:
        """Get the current latent vector"""
        return self.current_vector.copy()
    
    def get_style_hint(self) -> str:
        """Get current style hint based on vector"""
        # Simple mapping based on vector components
        if self.current_vector[0] > 0.3:
            return "curious"
        elif self.current_vector[1] > 0.3:
            return "dreamy"
        elif self.current_vector[2] < -0.3:
            return "contemplative"
        else:
            return "serene"
    
    def get_depth(self) -> int:
        """Get current memory depth"""
        return len(self.history)
    
    def calculate_friction_delta(self, semantic_grit: str) -> np.ndarray:
        """
        Extract semantic friction from text and convert to vector movement.
        Mines Epochxx002.1exotic.md style logs for Goetic/Chorus keywords.
        
        Args:
            semantic_grit: Raw text from Dpr-Lwr/ logs
            
        Returns:
            64-dimensional friction delta vector toward Summit of Acrocorinth
        """
        friction_delta = np.zeros(64, dtype=np.float32)
        
        text_lower = semantic_grit.lower()
        
        # Scan for keyword categories
        for category, keywords in self.semantic_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Count occurrences
                    count = text_lower.count(keyword)
                    self.keyword_frequency[f"{category}:{keyword}"] += count
                    
                    # Hash keyword to deterministic position in vector
                    hash_val = int(hashlib.md5(keyword.encode()).hexdigest(), 16)
                    vector_idx = hash_val % 64
                    
                    # Apply friction magnitude (normalized by text length)
                    friction_magnitude = count / (len(text_lower) / 1000.0 + 1.0)
                    
                    # Category weight (Chorus > Exotic > Goetic > Friction)
                    category_weights = {
                        "chorus": 0.4,
                        "exotic": 0.3,
                        "goetic": 0.2,
                        "friction": 0.1
                    }
                    weight = category_weights.get(category, 0.1)
                    
                    # Apply to friction delta
                    friction_delta[vector_idx] += friction_magnitude * weight
        
        # Normalize friction delta (toward Summit of Acrocorinth)
        norm = np.linalg.norm(friction_delta)
        if norm > 0:
            friction_delta = friction_delta / norm * 0.1  # Scale: 0.1 per cycle max
        
        return friction_delta
    
    def update_from_interaction(self, prompt: str, response: str):
        """Update latent state from interaction using friction_delta"""
        # Calculate friction from interaction text
        interaction_text = f"{prompt} {response}"
        friction_influence = self.calculate_friction_delta(interaction_text)
        
        # Apply to latent vector
        self.current_vector += friction_influence
        self.current_vector = self.current_vector / (np.linalg.norm(self.current_vector) + 1e-6)
        
        # Store in history
        self.history.append({
            "vector": self.current_vector.copy(),
            "prompt": prompt[:100],
            "response": response[:100],
            "friction_applied": friction_influence.tolist()
        })
        
        # Maintain max depth
        if len(self.history) > self.max_depth:
            self.history.pop(0)
    
    def update_from_dream(self, dream_content: str) -> np.ndarray:
        """Update latent state from dream using friction_delta"""
        # Dream influence via semantic friction
        dream_friction = self.calculate_friction_delta(dream_content)
        self.current_vector += dream_friction
        self.current_vector = self.current_vector / (np.linalg.norm(self.current_vector) + 1e-6)
        
        return self.current_vector.copy()
    
    def emergency_save(self):
        """Emergency save of current state"""
        self.save_state()
    
    def save_state(self):
        """Save current state to disk"""
        state = {
            "current_vector": self.current_vector.tolist(),
            "history_length": len(self.history)
        }
        
        save_path = self.data_dir / "latent_state.json"
        with open(save_path, 'w') as f:
            json.dump(state, f, indent=2)