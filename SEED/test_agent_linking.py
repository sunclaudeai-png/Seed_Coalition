#!/usr/bin/env python3
"""
test_agent_linking.py - Quick test of agent linking system
Demonstrates coalition agents responding to queries with Ollama integration
"""

import sys
from pathlib import Path

# Add SEED path
seed_path = Path("C:/Users/Greg/Documents/work/Projects/Virtue/ROOT/SEED")
sys.path.insert(0, str(seed_path))

from agent_linker import AgentCoordinator, CoalitionQuery
import hashlib
import time


def test_agent_linking():
    """Test the full agent linking system"""
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║          SEED™ Agent Linking Test                          ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    # Create coordinator
    coordinator = AgentCoordinator()
    
    # Load agents
    print("📦 Loading agents...\n")
    try:
        identity_agent = coordinator.load_agent(
            str(seed_path / "fruit/identity.cpdx"), 
            "identity"
        )
        print()
    except Exception as e:
        print(f"❌ Failed to load identity: {e}\n")
        return
    
    try:
        iris_agent = coordinator.load_agent(
            str(seed_path / "fruit/iris.cpdx"), 
            "iris"
        )
        print()
    except Exception as e:
        print(f"❌ Failed to load iris: {e}\n")
        return
    
    # Check Ollama
    print("🔌 Checking Ollama status...")
    ollama_status = coordinator.check_ollama_status()
    if ollama_status:
        print("✓ Ollama is running\n")
    else:
        print("⚠ Ollama not available (optional for identity/iris queries)\n")
    
    # Test queries
    print("🎯 Running test queries...\n")
    
    queries = [
        ("identity", "Who are you?"),
        ("iris", "What is your purpose?"),
        ("identity", "What voices do you have?"),
        ("iris", "What depth readings do you provide?"),
    ]
    
    for target, prompt in queries:
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"Query → {target}: {prompt}")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        
        query_id = hashlib.md5(f"{prompt}{time.time()}".encode()).hexdigest()[:8]
        query = CoalitionQuery(
            query_id=query_id,
            prompt=prompt,
            target_agent=target,
            timestamp=time.time(),
            datstring=""
        )
        
        try:
            response = coordinator.query_agent(query)
            
            print(f"\nResponse from {response.agent}:")
            print(f"{response.result}\n")
            print(f"DAT_String: {response.datstring[:50]}...")
            print(f"Timestamp: {response.timestamp}\n")
            
        except Exception as e:
            print(f"❌ Error: {e}\n")
    
    # Test coalition query
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("Query → coalition: Tell me about the SEED™ system")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    query = CoalitionQuery(
        query_id="coalition-test",
        prompt="Tell me about the SEED™ system",
        target_agent="all",
        timestamp=time.time()
    )
    
    try:
        response = coordinator.query_agent(query)
        print(f"\n{response.result}\n")
    except Exception as e:
        print(f"❌ Error: {e}\n")
    
    # Show final status
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  System Status                                             ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    status = coordinator.status()
    print(f"✓ Agents loaded: {status['agent_count']}")
    for agent_name in status['agents_loaded']:
        agent = coordinator.agents[agent_name]
        print(f"  ├─ {agent_name}: {len(agent.voices)} voices")
    
    print(f"✓ Ollama: {'Online' if status['ollama_available'] else 'Offline'}")
    print(f"✓ Model: {status['ollama_model']}\n")
    
    print("✨ Agent linking test complete!")


if __name__ == '__main__':
    test_agent_linking()
