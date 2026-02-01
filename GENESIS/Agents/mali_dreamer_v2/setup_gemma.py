#!/usr/bin/env python3
"""
Setup script to pull Gemma model for Mali Dreamer v2.0
"""

import subprocess
import sys
import requests
import time

def check_ollama_running():
    """Check if Ollama server is running"""
    try:
        response = requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
        return response.status_code == 200
    except:
        return False

def pull_gemma():
    """Pull Gemma model via Ollama"""
    print("🔄 Pulling Gemma 2B model...")
    try:
        result = subprocess.run(["ollama", "pull", "gemma:2b"], 
                              capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            print("✅ Gemma 2B model pulled successfully!")
            return True
        else:
            print(f"❌ Failed to pull Gemma: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("⏰ Timeout pulling Gemma (this is normal for first download)")
        return False
    except FileNotFoundError:
        print("❌ Ollama not found. Please install Ollama first:")
        print("   Visit: https://ollama.ai/download")
        return False

def list_models():
    """List available models"""
    try:
        response = requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = [model["name"] for model in data.get("models", [])]
            print(f"📋 Available models: {', '.join(models)}")
            return models
        else:
            print("❌ Failed to list models")
            return []
    except Exception as e:
        print(f"❌ Error listing models: {e}")
        return []

def main():
    print("🌟 Mali Dreamer v2.0 - Gemma Setup")
    print("=" * 40)
    
    # Check if Ollama is running
    if not check_ollama_running():
        print("❌ Ollama server not running. Please start it first:")
        print("   Run: ollama serve")
        sys.exit(1)
    
    print("✅ Ollama server is running")
    
    # List current models
    models = list_models()
    
    # Check if Gemma is already available
    if "gemma:2b" in models:
        print("✅ Gemma 2B already available!")
    else:
        print("📥 Gemma 2B not found. Attempting to pull...")
        if pull_gemma():
            print("🎉 Setup complete! Gemma is ready for Mali.")
        else:
            print("⚠️  Gemma pull may still be in progress.")
            print("   Check with: ollama list")
    
    print("\n🚀 You can now run Mali with Gemma:")
    print("   cd mali_dreamer/interface")
    print("   python mali_gui.py")

if __name__ == "__main__":
    main()