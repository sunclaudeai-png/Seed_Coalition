#!/usr/bin/env python3
"""
Quick test script to verify Ollama + TinyLlama integration with DreamEngine.

Run: python scripts/test_ollama.py
"""
import time
from pathlib import Path
import sys
from pathlib import Path
# Make the package importable when running from scripts/
package_dir = Path(__file__).parent.parent  # 'mali_dreamer' package directory
project_root = package_dir.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(package_dir))

from mali_dreamer.core.ollama_client import OllamaClient
from mali_dreamer.core.dream_engine import DreamEngine
import numpy as np


def main():
    oc = OllamaClient()
    print(f"Ollama available: {oc.available}, model: {oc.model}")
    if oc.available:
        print("Models:", oc.get_models())

    de = DreamEngine(llm_client=oc)
    lat = de.generate_dream(current_latent=np.array([0.1]*128, dtype=np.float32), seed_prompt="neon rain")  # using small lat placeholder
    print("Dream:", lat)

    resp = de.generate_response(prompt="Explain the concept of a dreamer LTM in simple terms.", current_latent=np.array([0.1]*128, dtype=np.float32))
    print("Response:\n", resp)


if __name__ == '__main__':
    main()
