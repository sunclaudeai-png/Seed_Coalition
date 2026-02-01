#!/usr/bin/env python3
"""Flex_base.py — Flexible execution agent
Uses gemma3:1b for lightweight, fast inference.
"""
import sys
from pathlib import Path
import requests
import json

SEED_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span
from agent_heartbeat import register_agent

OLLAMA_URL = "http://127.0.0.1:11434/api/completions"
OLLAMA_MODEL = "gemma3:1b"

def query_ollama(prompt: str, max_tokens: int = 150) -> str:
    """Query Ollama with gemma3:1b"""
    try:
        payload = {
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "temperature": 0.7,
            "max_tokens": max_tokens,
            "stream": False
        }
        response = requests.post(OLLAMA_URL, json=payload, timeout=10)
        if response.status_code == 200:
            return response.json().get('response', '').strip()
        else:
            return f"Error: {response.status_code}"
    except Exception as e:
        return f"Query failed: {e}"

def main():
    """Initialize Flex and signal ready"""
    with span('flex_init'):
        try:
            log('INFO', 'Flex initializing...')
            hb = register_agent('flex', 'knight', {'model': OLLAMA_MODEL})
            hb.signal_ready()
            log('INFO', 'Flex ready')
            event('agent', 'flex', 'ready')
            return 0
        except Exception as e:
            log('ERROR', f'Flex init failed: {e}')
            event('agent', 'flex', 'failed', {'error': str(e)})
            return 1

if __name__ == '__main__':
    exit(main())
