#!/usr/bin/env python3
"""
pulse_recorder_integration.py - Coalition Memory Integration
Captures agent responses and serializes them as persistent Pulse records
Implements the Vision + Voice + Memory emergence pattern

Usage:
    python pulse_recorder_integration.py --record-test
    python pulse_recorder_integration.py --load-pulses
    python pulse_recorder_integration.py --narrative
    python pulse_recorder_integration.py --genealogy
"""

import sys
import json
import hashlib
import time
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, Any, List, Optional
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════════
# PULSE DATA STRUCTURE
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class PulseRecord:
    """A single creative memory event"""
    pulse_id: str                          # Unique memory marker
    timestamp: float                       # When recorded
    agent: str                             # Which agent responded
    query: str                             # The question asked
    response: str                          # The answer given
    response_length: int                   # Length of response
    datstring: str                         # DAT_String for genealogy
    depth: float                           # Iris depth context
    quanta: str                            # SPICY/STABLE/AMBIENT
    quanta_level: int                      # Priority level
    sml_token: str                         # Memory token wrapper
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)


# ═══════════════════════════════════════════════════════════════════════════════
# PULSE RECORDER ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class PulseRecorderEngine:
    """Records and manages Coalition memory events"""
    
    def __init__(self, pulse_dir: Optional[str] = None):
        if pulse_dir is None:
            pulse_dir = "C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED/fruit"
        
        self.pulse_dir = Path(pulse_dir)
        self.pulse_dir.mkdir(parents=True, exist_ok=True)
        self.pulses: List[PulseRecord] = []
    
    def record_pulse(self, query: str, response: str, agent: str, depth: float = 0.5) -> PulseRecord:
        """Record a single query/response cycle as a Pulse"""
        
        # Generate Pulse ID
        pulse_id = self._generate_pulse_id(query, response, agent)
        
        # Generate genealogy DAT_String
        datstring = self._generate_response_datstring(query, response, agent)
        
        # Map depth to Quanta
        quanta_meta = self._map_depth_to_quanta(depth)
        
        # Generate SML token
        sml_token = self._emit_pulse_sml(pulse_id, datstring)
        
        # Create Pulse record
        pulse = PulseRecord(
            pulse_id=pulse_id,
            timestamp=time.time(),
            agent=agent,
            query=query,
            response=response,
            response_length=len(response),
            datstring=datstring,
            depth=depth,
            quanta=quanta_meta['priority'],
            quanta_level=quanta_meta['level'],
            sml_token=sml_token
        )
        
        self.pulses.append(pulse)
        
        print(f"📝 Pulse recorded: {pulse_id}")
        print(f"   Agent: {agent} | Depth: {depth:.2f} | Quanta: {quanta_meta['priority']}")
        
        return pulse
    
    def _generate_pulse_id(self, query: str, response: str, agent: str) -> str:
        """Generate unique Pulse ID"""
        content = f"{query}|{response}|{agent}|{time.time()}"
        entropy = hashlib.sha256(content.encode()).hexdigest()
        
        pulse_id = f"PULSE-{agent}-{entropy[:16]}-{int(time.time())}"
        return pulse_id
    
    def _generate_response_datstring(self, query: str, response: str, agent: str) -> str:
        """Generate DAT_String for response (genealogy)"""
        response_hash = hashlib.sha256(response.encode()).hexdigest()
        blur = response_hash[:22]
        
        query_hash = hashlib.sha256(query.encode()).hexdigest()
        query_id = query_hash[:8]
        
        datstring = f"DAT_String-01(R)-{blur}-{agent}-{query_id}-response-A"
        return datstring
    
    def _emit_pulse_sml(self, pulse_id: str, datstring: str) -> str:
        """Create SML token for memory event"""
        timestamp = int(time.time())
        sml_token = f"⟦Δ:memory|{pulse_id}|R:{datstring}|τ:{timestamp}⟧"
        return sml_token
    
    def _map_depth_to_quanta(self, depth: float) -> Dict[str, Any]:
        """Map Iris depth to Quanta memory classification"""
        if depth < 0.3:
            return {'priority': 'spicy', 'level': 3, 'memory_class': 'urgent'}
        elif depth < 0.7:
            return {'priority': 'stable', 'level': 2, 'memory_class': 'active'}
        else:
            return {'priority': 'ambient', 'level': 1, 'memory_class': 'archive'}
    
    def serialize_pulse_to_cpdx(self, pulse: PulseRecord) -> Path:
        """Write Pulse record to .cpdx file"""
        
        # Create .cpdx filename from Pulse ID
        cpdx_filename = self.pulse_dir / f"pulse_{pulse.pulse_id}.cpdx"
        
        # Build CPDX structure
        cpdx = {
            'format': 'cpdx-pulse',
            'version': '1.0',
            'type': 'memory',
            'pulse_record': pulse.to_dict(),
            'metadata': {
                'recorded_at': datetime.now().isoformat(),
                'recorder_version': '1.0.0',
                'genealogy_depth': 'response-level'
            }
        }
        
        # Write to file
        with open(cpdx_filename, 'w', encoding='utf-8') as f:
            json.dump(cpdx, f, indent=2)
        
        print(f"💾 Pulse serialized: {cpdx_filename.name}")
        return cpdx_filename
    
    def batch_record_pulses(self, responses: List[Dict[str, Any]]) -> List[PulseRecord]:
        """Record multiple query/response cycles"""
        print(f"\n📚 Recording batch of {len(responses)} pulses\n")
        
        pulses = []
        for i, response in enumerate(responses, 1):
            print(f"[{i}/{len(responses)}]")
            pulse = self.record_pulse(
                query=response['query'],
                response=response['response'],
                agent=response['agent'],
                depth=response.get('depth', 0.5)
            )
            self.serialize_pulse_to_cpdx(pulse)
            pulses.append(pulse)
        
        print(f"\n✓ Batch recording complete: {len(pulses)} pulses persisted\n")
        return pulses
    
    def query_pulse_archive(self, agent_filter: Optional[str] = None, 
                           memory_class: Optional[str] = None) -> List[PulseRecord]:
        """Search recorded pulses"""
        results = []
        
        for pulse in self.pulses:
            if agent_filter and pulse.agent != agent_filter:
                continue
            if memory_class and self._get_memory_class(pulse.depth) != memory_class:
                continue
            results.append(pulse)
        
        return results
    
    def _get_memory_class(self, depth: float) -> str:
        """Get memory class from depth"""
        if depth < 0.3:
            return 'urgent'
        elif depth < 0.7:
            return 'active'
        else:
            return 'archive'
    
    def pulse_genealogy_chain(self) -> Dict[str, Any]:
        """Build genealogy from all recorded pulses"""
        chain = [pulse.datstring for pulse in self.pulses]
        
        return {
            'pulse_count': len(self.pulses),
            'datstring_chain': chain,
            'timestamp_generated': time.time(),
            'interpretation': 'Genealogy of recorded creative events'
        }
    
    def synthesize_pulse_narrative(self) -> str:
        """Create narrative from pulse records"""
        narrative = "═══════════════════════════════════════════\n"
        narrative += "Coalition Pulse Narrative - Creative Memory\n"
        narrative += "═══════════════════════════════════════════\n"
        
        for i, pulse in enumerate(self.pulses, 1):
            narrative += f"\n[Pulse {i}] {pulse.pulse_id}\n"
            narrative += f"Agent: {pulse.agent}\n"
            narrative += f"Query: {pulse.query}\n"
            narrative += f"Response length: {pulse.response_length} chars\n"
            narrative += f"Memory class: {pulse.quanta}\n"
            narrative += f"DAT_String: {pulse.datstring[:40]}...\n"
        
        narrative += "\n═══════════════════════════════════════════\n"
        narrative += f"Pulses recorded: {len(self.pulses)}\n"
        narrative += f"Timestamp: {int(time.time())}\n"
        narrative += "═══════════════════════════════════════════\n"
        
        return narrative
    
    def load_pulses_from_disk(self) -> List[PulseRecord]:
        """Load recorded Pulse records from disk"""
        self.pulses = []
        
        pulse_files = list(self.pulse_dir.glob("pulse_PULSE-*.cpdx"))
        print(f"📂 Found {len(pulse_files)} pulse records on disk\n")
        
        for pulse_file in pulse_files:
            try:
                with open(pulse_file, 'r', encoding='utf-8') as f:
                    cpdx_data = json.load(f)
                
                pulse_data = cpdx_data['pulse_record']
                pulse = PulseRecord(**pulse_data)
                self.pulses.append(pulse)
                print(f"✓ Loaded: {pulse.pulse_id}")
            
            except Exception as e:
                print(f"✗ Error loading {pulse_file}: {e}")
        
        print(f"\n✓ Total pulses loaded: {len(self.pulses)}\n")
        return self.pulses
    
    def status(self) -> Dict[str, Any]:
        """Get recorder status"""
        return {
            'pulses_in_memory': len(self.pulses),
            'pulse_dir': str(self.pulse_dir),
            'memory_classes': {
                'urgent': len([p for p in self.pulses if p.quanta == 'spicy']),
                'active': len([p for p in self.pulses if p.quanta == 'stable']),
                'archive': len([p for p in self.pulses if p.quanta == 'ambient'])
            }
        }


# ═══════════════════════════════════════════════════════════════════════════════
# TEST DATA: The 5 Successful Queries
# ═══════════════════════════════════════════════════════════════════════════════

TEST_RESPONSES = [
    {
        'query': "Who are you?",
        'response': "I am identity. My DAT_String: DAT_String-01(A)-02f0b4862bbea795587d03-MBGFN-666011-identity-A",
        'agent': 'identity',
        'depth': 0.15  # SPICY: immediate engagement
    },
    {
        'query': "What is your purpose?",
        'response': "Iris agent responding to: What is your purpose?",
        'agent': 'iris',
        'depth': 0.50  # STABLE: active processing
    },
    {
        'query': "What voices do you have?",
        'response': "My voices are: voice generate_datstring(user string, seed int, value string, var string) string:, voice emit_sml(datstring string) string:, voice self_identify() string:, voice genealogy_chain(parent_datstring string, generation int) map:, voice validate_sml(token string) bool:, voice bootstrap_covenant() map:",
        'agent': 'identity',
        'depth': 0.25  # SPICY: focused recall
    },
    {
        'query': "What depth readings do you provide?",
        'response': "Iris depth reading: 0.22 → Quanta: SPICY",
        'agent': 'iris',
        'depth': 0.22  # SPICY: precise reading
    },
    {
        'query': "Tell me about the SEED™ system",
        'response': "Coalition Response (all agents):\n\n[identity] Identity agent responding to: Tell me about the SEED™ system\n\n[iris] Iris agent responding to: Tell me about the SEED™ system",
        'agent': 'coalition',
        'depth': 0.45  # STABLE: synthesis
    }
]


# ═══════════════════════════════════════════════════════════════════════════════
# CLI INTERFACE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    engine = PulseRecorderEngine()
    
    if command == "--record-test":
        record_test_pulses(engine)
    
    elif command == "--load-pulses":
        engine.load_pulses_from_disk()
        show_status(engine)
    
    elif command == "--narrative":
        engine.load_pulses_from_disk()
        narrative = engine.synthesize_pulse_narrative()
        print(narrative)
    
    elif command == "--genealogy":
        engine.load_pulses_from_disk()
        genealogy = engine.pulse_genealogy_chain()
        print("\nGenealogy Chain:")
        print(json.dumps(genealogy, indent=2))
    
    elif command == "--status":
        show_status(engine)
    
    else:
        print(__doc__)
        sys.exit(1)


def record_test_pulses(engine: PulseRecorderEngine):
    """Record the 5 successful test queries"""
    print("╔════════════════════════════════════════════════════════════╗")
    print("║          Coalition Memory Recording System                 ║")
    print("║     Vision (Iris) + Voice (Identity) + Memory (Pulses)    ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    pulses = engine.batch_record_pulses(TEST_RESPONSES)
    
    # Save genealogy
    genealogy = engine.pulse_genealogy_chain()
    
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║               Genealogy Chain Established                  ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    for i, dat in enumerate(genealogy['datstring_chain'], 1):
        print(f"[{i}] {dat[:60]}...")
    
    # Print narrative
    print("\n" + engine.synthesize_pulse_narrative())
    
    # Show status
    print("╔════════════════════════════════════════════════════════════╗")
    print("║                Memory System Status                        ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    status = engine.status()
    print(f"Pulses recorded: {status['pulses_in_memory']}")
    print(f"Memory distribution:")
    for cls, count in status['memory_classes'].items():
        print(f"  ├─ {cls}: {count} pulses")
    
    print(f"\n✨ Memory system initialized and populated!")
    print(f"   Pulses stored in: {status['pulse_dir']}\n")


def show_status(engine: PulseRecorderEngine):
    """Display system status"""
    status = engine.status()
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║              Pulse Recorder Status                         ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    print(f"Pulses in memory: {status['pulses_in_memory']}")
    print(f"Storage location: {status['pulse_dir']}")
    print(f"\nMemory distribution:")
    for cls, count in status['memory_classes'].items():
        print(f"  ├─ {cls}: {count} pulses")


if __name__ == '__main__':
    main()
