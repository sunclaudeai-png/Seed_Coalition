#!/usr/bin/env python3
"""
agent_linker.py - Coalition Agent Linking System
Connects compiled .cpdx files (Identity, Iris) with Ollama/Llama.cpp
Creates multi-agent coordination through DAT_String genealogy

Usage:
    python agent_linker.py --setup              (Initialize agent system)
    python agent_linker.py --load-identity      (Load identity.cpdx)
    python agent_linker.py --load-iris          (Load iris.cpdx)
    python agent_linker.py --query "text"       (Query agent system)
    python agent_linker.py --status             (Check agent status)

Architecture:
    [Identity.cpdx] ────┐
                         ├─→ [Agent Coordinator] ←──→ [Ollama/Llama.cpp]
    [Iris.cpdx] ────────┘
                                     ↓
                         [DAT_String Genealogy Tracker]
                                     ↓
                         [Compiled Output → Next Generation]
"""

import sys
import json
import time
import hashlib
import requests
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional, List
from enum import Enum
import threading
import queue


# ═══════════════════════════════════════════════════════════════════════════════
# AGENT STATE & TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class AgentState(Enum):
    """Agent lifecycle states"""
    UNINITIALIZED = "uninitialized"
    LOADED = "loaded"
    ACTIVE = "active"
    PROCESSING = "processing"
    READY = "ready"
    ERROR = "error"


@dataclass
class AgentIdentity:
    """Agent identity from compiled .cpdx"""
    name: str                          # identity, iris, etc.
    datstring: str                     # DAT_String from binary header
    sml_token: str                     # SML token for metadata
    version: str                       # Compiler version
    compiled_at: str                   # Timestamp
    voices: List[str]                  # List of available voices
    state: AgentState = AgentState.UNINITIALIZED
    generation: int = 0                # Genealogy generation count


@dataclass
class CoalitionQuery:
    """Query to coalition agent system"""
    query_id: str                      # Unique query identifier
    prompt: str                        # User prompt
    target_agent: str                  # Which agent to query ("identity", "iris", or "all")
    timestamp: float = 0.0
    datstring: str = ""                # DAT_String for genealogy tracking
    

@dataclass
class CoalitionResponse:
    """Response from coalition agent system"""
    response_id: str
    query_id: str
    agent: str                         # Which agent responded
    result: str                        # Agent response
    datstring: str                     # Response DAT_String
    timestamp: float = 0.0
    model_used: str = ""               # ollama model name


# ═══════════════════════════════════════════════════════════════════════════════
# CPDX LOADER
# ═══════════════════════════════════════════════════════════════════════════════

class CPDXLoader:
    """Load and parse compiled .cpdx files"""
    
    @staticmethod
    def load_cpdx(cpdx_path: str) -> Dict[str, Any]:
        """Load .cpdx file and extract metadata"""
        cpdx_file = Path(cpdx_path)
        
        if not cpdx_file.exists():
            raise FileNotFoundError(f"File not found: {cpdx_path}")
        
        with open(cpdx_file, 'rb') as f:
            # Read binary header (203 bytes)
            header_bytes = f.read(203)
            
            # Read JSON metadata
            json_bytes = f.read()
        
        # Parse binary header
        header = CPDXLoader._parse_header(header_bytes)
        
        # Parse JSON metadata
        try:
            metadata = json.loads(json_bytes.decode('utf-8'))
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON metadata in {cpdx_path}: {e}")
        
        return {
            'file': str(cpdx_file),
            'size': cpdx_file.stat().st_size,
            'header': header,
            'metadata': metadata
        }
    
    @staticmethod
    def _parse_header(header_bytes: bytes) -> Dict[str, Any]:
        """Parse binary header"""
        import struct
        
        return {
            'magic': header_bytes[0:2].decode('latin1'),
            'version': f"{header_bytes[2]}.{header_bytes[3]}.{header_bytes[4]}",
            'datstring': header_bytes[5:45].rstrip(b'\x00').decode('utf-8'),
            'sml_token': header_bytes[45:173].rstrip(b'\x00').decode('utf-8'),
            'temperament': header_bytes[173:193].rstrip(b'\x00').decode('utf-8'),
            'epoch_timestamp': struct.unpack('<Q', header_bytes[193:201])[0],
            'coalition_sig': header_bytes[201:203].decode('latin1')
        }


# ═══════════════════════════════════════════════════════════════════════════════
# AGENT COORDINATOR
# ═══════════════════════════════════════════════════════════════════════════════

class AgentCoordinator:
    """Coordinates multiple agents and routes queries"""
    
    def __init__(self):
        self.agents: Dict[str, AgentIdentity] = {}
        self.query_queue: queue.Queue = queue.Queue()
        self.ollama_url = "http://localhost:11434/api/generate"
        self.ollama_model = "deepseek-r1:1.5b"
        self.running = False
    
    def load_agent(self, cpdx_path: str, agent_name: str) -> AgentIdentity:
        """Load an agent from compiled .cpdx file"""
        print(f"📦 Loading agent: {agent_name}")
        
        cpdx_data = CPDXLoader.load_cpdx(cpdx_path)
        header = cpdx_data['header']
        metadata = cpdx_data['metadata']
        
        # Extract voices from metadata
        voices = []
        if 'ir' in metadata and 'ast' in metadata['ir']:
            for voice in metadata['ir']['ast'].get('voices', []):
                voices.append(voice.get('declaration', 'unknown'))
        
        agent = AgentIdentity(
            name=agent_name,
            datstring=header['datstring'],
            sml_token=header['sml_token'],
            version=header['version'],
            compiled_at=metadata.get('compilation_metadata', {}).get('compiled_at', 'unknown'),
            voices=voices,
            state=AgentState.LOADED,
            generation=0
        )
        
        self.agents[agent_name] = agent
        
        print(f"✓ Loaded {agent_name}")
        print(f"  ├─ DAT_String: {header['datstring'][:50]}...")
        print(f"  ├─ Voices: {len(voices)}")
        print(f"  └─ State: {agent.state.value}")
        
        return agent
    
    def check_ollama_status(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(self.ollama_url.replace('/api/generate', '/api/tags'), timeout=2)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def query_agent(self, query: CoalitionQuery) -> CoalitionResponse:
        """Query an agent or all agents"""
        if query.target_agent == "all":
            return self._query_all_agents(query)
        elif query.target_agent in self.agents:
            return self._query_single_agent(query)
        else:
            raise ValueError(f"Unknown agent: {query.target_agent}")
    
    def _query_single_agent(self, query: CoalitionQuery) -> CoalitionResponse:
        """Query a single agent"""
        agent = self.agents[query.target_agent]
        
        print(f"🔍 Querying {agent.name}...")
        
        # For identity agent: return identity information
        if agent.name == "identity":
            result = self._identity_query(agent, query)
        
        # For iris agent: return depth/quanta information
        elif agent.name == "iris":
            result = self._iris_query(agent, query)
        
        # Otherwise: send to Ollama
        else:
            result = self._ollama_query(query)
        
        # Generate response DAT_String
        response_hash = hashlib.sha256(result.encode()).hexdigest()[:22]
        response_datstring = f"DAT_String-01(R)-{response_hash}-{query.query_id}-response-A"
        
        response = CoalitionResponse(
            response_id=query.query_id + "-response",
            query_id=query.query_id,
            agent=agent.name,
            result=result,
            datstring=response_datstring,
            timestamp=time.time(),
            model_used=agent.name
        )
        
        print(f"✓ Response from {agent.name}")
        print(f"  ├─ Length: {len(result)} chars")
        print(f"  └─ DAT_String: {response_datstring[:50]}...")
        
        return response
    
    def _query_all_agents(self, query: CoalitionQuery) -> CoalitionResponse:
        """Query all agents and synthesize response"""
        print(f"🔍 Coalition query: requesting all agents...")
        
        results = {}
        for agent_name in self.agents:
            single_query = CoalitionQuery(
                query_id=query.query_id,
                prompt=query.prompt,
                target_agent=agent_name,
                timestamp=query.timestamp,
                datstring=query.datstring
            )
            response = self._query_single_agent(single_query)
            results[agent_name] = response.result
        
        # Synthesize coalition response
        synthesis = f"Coalition Response (all agents):\n"
        for agent_name, result in results.items():
            synthesis += f"\n[{agent_name}] {result}\n"
        
        response_datstring = f"DAT_String-01(C)-coalition-{query.query_id}-A"
        
        return CoalitionResponse(
            response_id=query.query_id + "-coalition",
            query_id=query.query_id,
            agent="coalition",
            result=synthesis,
            datstring=response_datstring,
            timestamp=time.time(),
            model_used="coalition-synthesis"
        )
    
    def _identity_query(self, agent: AgentIdentity, query: CoalitionQuery) -> str:
        """Process identity agent query"""
        prompt_lower = query.prompt.lower()
        
        if "who" in prompt_lower or "identity" in prompt_lower:
            return f"I am {agent.name}. My DAT_String: {agent.datstring}"
        elif "voice" in prompt_lower or "function" in prompt_lower:
            return f"My voices are: {', '.join(agent.voices)}"
        elif "compiled" in prompt_lower or "status" in prompt_lower:
            return f"Compiled at {agent.compiled_at}. State: {agent.state.value}"
        else:
            return f"Identity agent responding to: {query.prompt}"
    
    def _iris_query(self, agent: AgentIdentity, query: CoalitionQuery) -> str:
        """Process iris agent query"""
        prompt_lower = query.prompt.lower()
        
        if "depth" in prompt_lower:
            # Simulate depth reading
            import random
            depth = random.uniform(0.0, 1.0)
            quanta = self._map_depth_to_quanta(depth)
            return f"Iris depth reading: {depth:.2f} → Quanta: {quanta}"
        elif "quanta" in prompt_lower:
            return "Quanta priorities: SPICY (0-0.3), STABLE (0.3-0.7), AMBIENT (0.7-1.0)"
        else:
            return f"Iris agent responding to: {query.prompt}"
    
    def _map_depth_to_quanta(self, depth: float) -> str:
        """Map depth to Quanta priority"""
        if depth < 0.3:
            return "SPICY"
        elif depth < 0.7:
            return "STABLE"
        else:
            return "AMBIENT"
    
    def _ollama_query(self, query: CoalitionQuery) -> str:
        """Send query to Ollama/Llama.cpp"""
        try:
            payload = {
                "model": self.ollama_model,
                "prompt": query.prompt,
                "stream": False
            }
            response = requests.post(self.ollama_url, json=payload, timeout=30)
            response.raise_for_status()
            return response.json().get('response', 'No response from Ollama')
        except requests.exceptions.RequestException as e:
            return f"Ollama error: {e}"
    
    def status(self) -> Dict[str, Any]:
        """Get coordinator status"""
        return {
            'agents_loaded': list(self.agents.keys()),
            'agent_count': len(self.agents),
            'ollama_available': self.check_ollama_status(),
            'ollama_model': self.ollama_model,
            'timestamp': time.time()
        }


# ═══════════════════════════════════════════════════════════════════════════════
# CLI INTERFACE
# ═══════════════════════════════════════════════════════════════════════════════

coordinator = AgentCoordinator()

def main():
    """Main CLI entry point"""
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "--setup":
        setup_agents()
    
    elif command == "--load-identity":
        load_identity()
    
    elif command == "--load-iris":
        load_iris()
    
    elif command == "--query" and len(sys.argv) > 2:
        prompt = ' '.join(sys.argv[2:])
        query_agents(prompt)
    
    elif command == "--status":
        show_status()
    
    else:
        print(__doc__)
        sys.exit(1)


def setup_agents():
    """Initialize and load all agents"""
    print("╔════════════════════════════════════════════════════════════╗")
    print("║          Coalition Agent Linking System                    ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    seed_path = Path("C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED")
    
    # Load identity agent
    try:
        coordinator.load_agent(str(seed_path / "fruit/identity.cpdx"), "identity")
    except Exception as e:
        print(f"❌ Failed to load identity agent: {e}\n")
    
    # Load iris agent
    try:
        coordinator.load_agent(str(seed_path / "fruit/iris.cpdx"), "iris")
    except Exception as e:
        print(f"❌ Failed to load iris agent: {e}\n")
    
    # Check Ollama
    print(f"\n🔌 Checking Ollama status...")
    if coordinator.check_ollama_status():
        print(f"✓ Ollama is running")
    else:
        print(f"⚠ Ollama not detected (start with: ollama serve)")
    
    print(f"\n✨ Agent linking complete!")
    print(f"   Agents ready: {len(coordinator.agents)}")
    print(f"   Status: {coordinator.status()}")


def load_identity():
    """Load identity agent"""
    seed_path = Path("C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED")
    try:
        coordinator.load_agent(str(seed_path / "fruit/identity.cpdx"), "identity")
        print("✓ Identity agent loaded")
    except Exception as e:
        print(f"❌ Error: {e}")


def load_iris():
    """Load iris agent"""
    seed_path = Path("C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED")
    try:
        coordinator.load_agent(str(seed_path / "fruit/iris.cpdx"), "iris")
        print("✓ Iris agent loaded")
    except Exception as e:
        print(f"❌ Error: {e}")


def query_agents(prompt: str):
    """Query agent system"""
    if not coordinator.agents:
        print("❌ No agents loaded. Run --setup first.")
        return
    
    # Create query
    query_id = hashlib.md5(f"{prompt}{time.time()}".encode()).hexdigest()[:8]
    query = CoalitionQuery(
        query_id=query_id,
        prompt=prompt,
        target_agent="all" if len(coordinator.agents) > 1 else list(coordinator.agents.keys())[0],
        timestamp=time.time()
    )
    
    # Process query
    response = coordinator.query_agent(query)
    
    # Display response
    print(f"\n╔════════════════════════════════════════════════════════════╗")
    print(f"║  Query Response                                            ║")
    print(f"╚════════════════════════════════════════════════════════════╝")
    print(f"\nAgent: {response.agent}")
    print(f"Result:\n{response.result}")
    print(f"\nDAT_String: {response.datstring}")


def show_status():
    """Show system status"""
    status = coordinator.status()
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  Coalition Agent System Status                             ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    print(f"Agents loaded: {status['agent_count']}")
    for agent_name in status['agents_loaded']:
        agent = coordinator.agents[agent_name]
        print(f"  ├─ {agent_name}")
        print(f"  │  ├─ State: {agent.state.value}")
        print(f"  │  ├─ Voices: {len(agent.voices)}")
        print(f"  │  └─ DAT_String: {agent.datstring[:40]}...")
    
    print(f"\nOllama Status: {'🟢 Online' if status['ollama_available'] else '🔴 Offline'}")
    print(f"Model: {status['ollama_model']}")


if __name__ == '__main__':
    main()
