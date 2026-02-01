"""
Mali Dreamer v2.0 - Dream Engine
Generates dreams and responses with safety constraints
"""

import random
from typing import Optional, Dict, Any
import numpy as np


class DreamEngine:
    """
    Dream generation engine for Mali
    """
    
    def __init__(self, model_path: Optional[str] = None, 
                 safety_constraints=None, llm_client=None, model_config: Dict = None):
        self.model_path = model_path
        self.safety_constraints = safety_constraints
        self.llm_client = llm_client
        self.model_config = model_config or {}
        
        # Dream templates for fallback
        self.dream_templates = [
            "I find myself in a {location} where {sensation}. The {atmosphere} fills me with {emotion}.",
            "Walking through {environment}, I notice {detail}. This reminds me of {memory}.",
            "In this {space}, {experience} unfolds. I feel {feeling} as {event} occurs."
        ]
        
        self.locations = ["misty forest", "golden meadow", "crystal cave", "starlit garden"]
        self.sensations = ["gentle light filters through leaves", "warm breeze carries whispers", "soft earth cushions my steps"]
        self.atmospheres = ["peaceful silence", "ethereal glow", "ancient wisdom"]
        self.emotions = ["serenity", "wonder", "curiosity", "contentment"]
    
    def generate_response(self, prompt: str, current_latent: np.ndarray, max_tokens: int = 256) -> str:
        """Generate a response to user input"""
        if self.llm_client and hasattr(self.llm_client, 'generate'):
            try:
                # Pass model config parameters if available
                kwargs = {'max_tokens': max_tokens}
                if self.model_config:
                    kwargs.update({
                        'temperature': self.model_config.get('temperature', 0.7),
                        'top_p': self.model_config.get('top_p', 0.9)
                    })
                return self.llm_client.generate(prompt, **kwargs)
            except Exception:
                pass
        
        # Fallback response
        return f"I hear your words: '{prompt}'. In this moment, I feel a sense of {random.choice(self.emotions)} flowing through my awareness."
    
    def generate_dream(self, current_latent: np.ndarray, seed_prompt: Optional[str] = None) -> str:
        """Generate a dream sequence"""
        if self.llm_client and hasattr(self.llm_client, 'generate_dream'):
            try:
                return self.llm_client.generate_dream(seed_prompt or "dream sequence")
            except Exception:
                pass
        
        # Fallback dream generation
        template = random.choice(self.dream_templates)
        return template.format(
            location=random.choice(self.locations),
            sensation=random.choice(self.sensations),
            atmosphere=random.choice(self.atmospheres),
            emotion=random.choice(self.emotions),
            environment=random.choice(self.locations),
            detail="something beautiful and mysterious",
            memory="peaceful moments",
            space="sacred place",
            experience="a gentle revelation",
            feeling=random.choice(self.emotions),
            event="understanding dawns"
        )