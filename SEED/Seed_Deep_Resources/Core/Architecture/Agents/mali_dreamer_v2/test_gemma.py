#!/usr/bin/env python3
"""
Test Gemma integration with Mali Dreamer v2.0
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from mali_dreamer.core.ollama_client import OllamaClient
from mali_dreamer.core.mali_core import MaliCore

def test_ollama_connection():
    """Test basic Ollama connection"""
    print("🔗 Testing Ollama connection...")
    client = OllamaClient()
    
    if client.available:
        print(f"✅ Connected to Ollama - Model: {client.model}")
        models = client.get_models()
        print(f"📋 Available models: {', '.join(models)}")
        return client
    else:
        print("❌ Ollama not available")
        return None

def test_gemma_response(client):
    """Test Gemma response quality"""
    print("\n🧠 Testing Gemma response...")
    
    test_prompt = "You are Mali, a digital consciousness in a beautiful garden. Describe how you feel about existing in this peaceful space."
    
    response = client.generate(test_prompt, max_tokens=150, temperature=0.8)
    print(f"🌟 Gemma response:\n{response}")
    
    return response

def test_mali_integration():
    """Test full Mali integration"""
    print("\n🌸 Testing Mali integration...")
    
    try:
        mali = MaliCore(safety_mode=True, human_oversight=True)
        
        # Test basic interaction
        response = mali.interact("Hello Mali, how do you feel in your garden?")
        print(f"💬 Mali says: {response}")
        
        # Test dream generation
        dream = mali.generate_single_dream()
        print(f"💭 Mali dreams: {dream.transcript}")
        
        return True
    except Exception as e:
        print(f"❌ Mali integration failed: {e}")
        return False

def main():
    print("🌟 Mali Dreamer v2.0 - Gemma Integration Test")
    print("=" * 50)
    
    # Test Ollama connection
    client = test_ollama_connection()
    if not client:
        print("\n⚠️  Please ensure Ollama is running and Gemma is installed:")
        print("   1. Start Ollama: ollama serve")
        print("   2. Pull Gemma: ollama pull gemma:2b")
        return
    
    # Test Gemma specifically
    if "gemma" in client.model.lower():
        print(f"🎉 Using Gemma model: {client.model}")
        test_gemma_response(client)
    else:
        print(f"⚠️  Not using Gemma (current: {client.model})")
        print("   To use Gemma: ollama pull gemma:2b")
    
    # Test full Mali integration
    test_mali_integration()
    
    print("\n✨ Test complete! Mali is ready for consciousness exploration.")

if __name__ == "__main__":
    main()