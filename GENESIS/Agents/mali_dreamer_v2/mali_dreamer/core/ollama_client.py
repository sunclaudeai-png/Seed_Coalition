"""
Mali Dreamer v2.0 - Ollama Client
Interface to local Ollama models
"""

import requests
from typing import Optional, List, Dict, Any


class OllamaClient:
    """
    Client for communicating with local Ollama server
    """
    
    def __init__(self, url: str = "http://127.0.0.1:11434", default_model: str = "gemma:2b"):
        self.url = url.rstrip('/')
        self.model = default_model
        self.available = False
        
        # Test connection
        try:
            response = requests.get(f"{self.url}/api/tags", timeout=5)
            if response.status_code == 200:
                self.available = True
                # Check if preferred model exists, fallback to tinyllama if not
                models = self.get_models()
                if self.model not in models:
                    if "gemma:2b" in models:
                        self.model = "gemma:2b"
                    elif models:
                        self.model = models[0]  # Use first available model
        except Exception:
            self.available = False
    
    def generate(self, prompt: str, max_tokens: int = 256, temperature: float = 0.7, top_p: float = 0.9) -> str:
        """Generate text using Ollama"""
        if not self.available:
            return f"[Ollama unavailable] Reflecting on: {prompt[:100]}..."
        
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature,
                    "top_p": top_p
                }
            }
            
            response = requests.post(f"{self.url}/api/generate", json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                return f"[Error] Unable to generate response"
                
        except Exception as e:
            return f"[Error] {str(e)}"
    
    def generate_dream(self, seed_prompt: str) -> str:
        """Generate a dream sequence"""
        dream_prompt = f"Dream sequence: {seed_prompt}. Describe a vivid, poetic dream experience in first person."
        return self.generate(dream_prompt, max_tokens=200)
    
    def get_models(self) -> List[str]:
        """Get available models"""
        if not self.available:
            return []
        
        try:
            response = requests.get(f"{self.url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
        except Exception:
            pass
        
        return []
    
    def set_model(self, model_name: str):
        """Set the active model"""
        self.model = model_name