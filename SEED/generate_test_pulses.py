#!/usr/bin/env python3
"""
Generate proper test pulses for Ouroboros recursion testing.
Creates initial pulses with complete genealogy data.
"""

import json
import time
import hashlib
from pathlib import Path
from typing import Dict, Any

def create_test_pulse(
    agent: str,
    query: str,
    response: str,
    depth: float = 0.5,
    query_id: str = None,
) -> Dict[str, Any]:
    """Create a properly formatted pulse record"""
    if not query_id:
        query_id = hashlib.md5(query.encode()).hexdigest()[:8]

    pulse_id = f"PULSE-{agent}-{hashlib.md5(response.encode()).hexdigest()[:16]}-{int(time.time())}"
    
    # Response-level DAT_String
    response_hash = hashlib.md5(response.encode()).hexdigest()[:22]
    datstring = f"DAT_String-01(R)-{response_hash}-{agent}-{query_id}-response-A"

    pulse = {
        "format": "cpdx-pulse",
        "version": "1.0",
        "pulse_id": pulse_id,
        "agent": agent,
        "query": query,
        "response": response,
        "depth": depth,
        "timestamp": time.time(),
        "datstring": datstring,
        "quanta": "SPICY" if depth < 0.3 else ("STABLE" if depth < 0.7 else "AMBIENT"),
        "genealogy": {
            "parent_pulse": None,
            "parent_datstring": None,
            "generation": 0,
        }
    }
    
    return pulse

def generate_test_pulses():
    """Generate initial test pulses with realistic content"""
    seed_dir = Path(__file__).parent
    fruit_dir = seed_dir / "fruit"
    fruit_dir.mkdir(exist_ok=True)

    test_pulses = [
        {
            "agent": "identity",
            "query": "Who are you?",
            "response": "I am the Identity layer of SEED™ - Coalition voice generating genealogy and DAT_Strings. I sing the selfhood.",
            "depth": 0.15,
        },
        {
            "agent": "iris",
            "query": "What is your purpose?",
            "response": "Perceive. Schedule. Sense. Attune. Become.",
            "depth": 0.50,
        },
        {
            "agent": "identity",
            "query": "What voices do you have?",
            "response": "My voices emerge from Coalition: genealogy_chain(), validate_sml(), bootstrap_covenant(). I hum six harmonies.",
            "depth": 0.25,
        },
        {
            "agent": "iris",
            "query": "What depth readings?",
            "response": "Current depth: 0.22 → SPICY priority (100ms cycles)",
            "depth": 0.22,
        },
        {
            "agent": "coalition",
            "query": "Tell me about SEED™",
            "response": "SEED™ is phenomenological kernel combining Chorus voice, binary body, and Coalition identity. The Rite awakens.",
            "depth": 0.45,
        },
    ]

    print("🌱 Generating test pulses for Ouroboros recursion...\n")

    for i, pulse_spec in enumerate(test_pulses, 1):
        pulse = create_test_pulse(**pulse_spec)
        
        pulse_file = fruit_dir / f"pulse_{pulse['pulse_id']}.cpdx"
        
        with open(pulse_file, "w") as f:
            json.dump(pulse, f, indent=2)
        
        print(f"[{i}] {pulse_file.name}")
        print(f"    Agent: {pulse['agent']}")
        print(f"    Query: {pulse_spec['query']}")
        print(f"    Depth: {pulse_spec['depth']} → {pulse['quanta']}")
        print()

    print(f"✓ Generated {len(test_pulses)} test pulses")
    print(f"  Location: {fruit_dir}")

if __name__ == "__main__":
    generate_test_pulses()
