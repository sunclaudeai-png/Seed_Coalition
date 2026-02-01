#!/usr/bin/env python3
"""lemmun.py — Lemmun LLM interface
Mandelbroccoli/lemmun:latest - Llama 3.2 base with tool capabilities
Used for semantic understanding and tool invocation in the Vale orchestration.
"""
import os
import sys
import json
from pathlib import Path
from typing import Optional, Dict, Any, List

# Add Seed root to path
SEED_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import span, log, event

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

# Ollama configuration
OLLAMA_HOST = os.environ.get('OLLAMA_HOST', 'http://127.0.0.1:11434')
LEMMUN_MODEL = 'mandelbroccoli/lemmun:latest'

class Lemmun:
    """Lemmun LLM - Llama 3.2 with tool capabilities for the Vale"""
    
    def __init__(self, model: str = LEMMUN_MODEL, base_url: str = OLLAMA_HOST):
        self.model = model
        self.base_url = base_url
        self.conversation_history: List[Dict[str, str]] = []
        
    def _ensure_model_loaded(self) -> bool:
        """Ensure Lemmun model is available in Ollama"""
        if not HAS_REQUESTS:
            log('WARNING', 'requests library not available, skipping model check')
            return False
            
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m.get('name', '') for m in models]
                if self.model in model_names or any(self.model.split(':')[0] in m for m in model_names):
                    log('DEBUG', f'Lemmun model {self.model} is loaded')
                    event('lemmun', 'model', 'loaded', {'model': self.model})
                    return True
                else:
                    log('INFO', f'Lemmun model not found, may need pull: {self.model}')
                    event('lemmun', 'model', 'not_found', {'model': self.model})
                    return False
        except Exception as e:
            log('WARNING', f'Could not verify model availability: {e}')
            return False
        return False
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, 
                 temperature: float = 0.7, max_tokens: int = 1024) -> Optional[str]:
        """Generate response using Lemmun model
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt for context
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text or None if failed
        """
        if not HAS_REQUESTS:
            log('ERROR', 'requests library required for Lemmun')
            return None
            
        with span('lemmun_generate', {'model': self.model, 'prompt_len': len(prompt)}):
            try:
                # Build messages
                messages = []
                if system_prompt:
                    messages.append({'role': 'system', 'content': system_prompt})
                
                # Add conversation history
                messages.extend(self.conversation_history)
                
                # Add current prompt
                messages.append({'role': 'user', 'content': prompt})
                
                log('DEBUG', f'Calling Lemmun with {len(messages)} messages')
                event('lemmun', 'generation', 'started', {'messages': len(messages)})
                
                # Call Ollama API
                response = requests.post(
                    f"{self.base_url}/api/chat",
                    json={
                        'model': self.model,
                        'messages': messages,
                        'temperature': temperature,
                        'stream': False,
                        'options': {
                            'num_predict': max_tokens,
                            'top_k': 40,
                            'top_p': 0.9,
                        }
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    generated_text = result.get('message', {}).get('content', '')
                    
                    # Track tokens
                    prompt_tokens = result.get('prompt_eval_count', len(prompt) // 4)
                    completion_tokens = result.get('eval_count', len(generated_text) // 4)
                    
                    log('INFO', f'Lemmun generation complete', {
                        'prompt_tokens': prompt_tokens,
                        'completion_tokens': completion_tokens
                    })
                    event('lemmun', 'generation', 'completed', {
                        'tokens': completion_tokens,
                        'response_len': len(generated_text)
                    })
                    
                    # Add to history
                    self.conversation_history.append({'role': 'user', 'content': prompt})
                    self.conversation_history.append({'role': 'assistant', 'content': generated_text})
                    
                    # Keep history manageable
                    if len(self.conversation_history) > 20:
                        self.conversation_history = self.conversation_history[-20:]
                    
                    return generated_text
                else:
                    log('ERROR', f'Lemmun API error: {response.status_code}')
                    event('lemmun', 'generation', 'failed', {'status': response.status_code})
                    return None
                    
            except requests.exceptions.Timeout:
                log('ERROR', 'Lemmun request timeout')
                event('lemmun', 'generation', 'timeout')
                return None
            except Exception as e:
                log('ERROR', f'Lemmun generation failed: {e}')
                event('lemmun', 'generation', 'error', {'error': str(e)})
                return None
    
    def invoke_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Invoke a tool using Lemmun's tool capabilities
        
        Args:
            tool_name: Name of tool to invoke
            tool_input: Tool input parameters
            
        Returns:
            Tool result or None if failed
        """
        with span('lemmun_tool_invoke', {'tool': tool_name}):
            log('INFO', f'Invoking tool {tool_name}', {'input': json.dumps(tool_input)})
            event('lemmun', 'tool', 'invoked', {'tool': tool_name})
            
            # Tool invocation would go here
            # This is a placeholder for actual tool integration
            return {'status': 'invoked', 'tool': tool_name}
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        log('DEBUG', 'Lemmun conversation history cleared')

def main():
    """Test Lemmun initialization"""
    with span('lemmun_init_test'):
        lemmun = Lemmun()
        log('INFO', 'Lemmun LLM initialized')
        event('lemmun', 'system', 'initialized', {'model': LEMMUN_MODEL})
        
        # Check if model is loaded
        model_ready = lemmun._ensure_model_loaded()
        if model_ready:
            log('INFO', 'Lemmun model is ready for inference')
            
            # Test generation
            response = lemmun.generate(
                "What is the Vale orchestration framework?",
                system_prompt="You are an assistant for the Vale distributed orchestration system."
            )
            if response:
                log('INFO', f'Lemmun response: {response[:100]}...')
        else:
            log('WARNING', 'Lemmun model not fully loaded - may need to pull from Ollama')

if __name__ == '__main__':
    main()
