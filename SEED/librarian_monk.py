#!/usr/bin/env python3
"""
Librarian/Monk Agent - Knowledge Federation & Fruit Management
Runs concurrently with SEED system, managing substrate federation and
sequential fruit improvement through recursive pattern recognition.

The Librarian knows everything. The Monk understands nothing.
Together, they grow better fruit.
"""

import json
import threading
import time
from pathlib import Path
from datetime import datetime
from collections import deque, defaultdict
import hashlib

class LibrarianMonk:
    """Concurrent agent managing SEED knowledge federation and fruit improvement"""
    
    def __init__(self, seed_base=None):
        self.seed_base = Path(seed_base or "C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED")
        self.fruit_base = self.seed_base / "fruit"
        self.active = False
        
        # Knowledge federation state
        self.knowledge_base = {
            'velkrin_patterns': defaultdict(int),      # Token patterns & frequency
            'mali_coherence_history': deque(maxlen=100),  # Dream coherence over time
            'ouroboros_improvements': deque(maxlen=50),   # Recursive improvements
            'fruit_lineage': [],                        # Sequential fruit genealogy
            'synthesis_insights': deque(maxlen=20),     # Cross-component patterns
        }
        
        # Fruit management
        self.current_fruit_version = 0
        self.fruit_quality_history = []
        self.sequential_improvements = []
        
        # Communication channel (for chat)
        self.messages = deque(maxlen=200)  # Chat history
        self.knowledge_updates = deque(maxlen=50)  # System insights
        
        # Monitor state
        self.last_velkrin_hash = None
        self.last_mali_hash = None
        self.last_ouroboros_hash = None
        
    def activate(self):
        """Start librarian/monk background service"""
        self.active = True
        monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        monitor_thread.start()
        self.add_message("LIBRARIAN", "📚 Librarian activated. Beginning knowledge federation...")
        self.add_message("MONK", "🙏 Monk present. Observing substrate in silence...")
    
    def deactivate(self):
        """Stop librarian/monk service"""
        self.active = False
        self.add_message("LIBRARIAN", "📚 Librarian dormant. Knowledge archived.")
    
    def _monitor_loop(self):
        """Background monitoring of SEED components"""
        while self.active:
            try:
                self._federate_knowledge()
                self._detect_patterns()
                self._synthesize_insights()
                self._manage_fruit_lineage()
                time.sleep(3)  # Monitor every 3 seconds
            except Exception as e:
                pass
    
    def _federate_knowledge(self):
        """Aggregate knowledge from all SEED components"""
        # Check for new Velkrin extractions
        velkrin_file = self.fruit_base / "velkrin_lexicon.json"
        if velkrin_file.exists():
            with open(velkrin_file, 'r') as f:
                lexicon = json.load(f)
                tokens = lexicon.get('top_tokens', {})
                for token, freq in tokens.items():
                    self.knowledge_base['velkrin_patterns'][token] = freq
        
        # Check for Mali dreams
        mali_file = self.fruit_base / "mali_dream_archive.json"
        if mali_file.exists():
            with open(mali_file, 'r') as f:
                dreams = json.load(f)
                for dream in dreams.get('dreams', []):
                    self.knowledge_base['mali_coherence_history'].append({
                        'phase': dream.get('phase'),
                        'coherence': dream.get('coherence'),
                        'timestamp': dream.get('timestamp'),
                    })
        
        # Check for Ouroboros generations
        ouroboros_file = self.fruit_base / "ouroboros_generations.json"
        if ouroboros_file.exists():
            with open(ouroboros_file, 'r') as f:
                gens = json.load(f)
                for gen in gens.get('generations', []):
                    self.knowledge_base['ouroboros_improvements'].append({
                        'generation': gen.get('generation'),
                        'authenticity': gen.get('authenticity'),
                        'timestamp': gen.get('timestamp'),
                    })
    
    def _detect_patterns(self):
        """Detect emergent patterns across knowledge"""
        if not self.knowledge_base['velkrin_patterns']:
            return
        
        # Pattern 1: Token clustering (which tokens appear together conceptually?)
        top_tokens = sorted(self.knowledge_base['velkrin_patterns'].items(), 
                          key=lambda x: x[1], reverse=True)[:5]
        
        # Pattern 2: Dream coherence trends
        if len(self.knowledge_base['mali_coherence_history']) > 5:
            recent_dreams = list(self.knowledge_base['mali_coherence_history'])[-5:]
            avg_coherence = sum(d['coherence'] for d in recent_dreams) / len(recent_dreams)
            
            if avg_coherence > 0.6:
                self.add_knowledge_update(
                    "HIGH_COHERENCE",
                    f"Mali dreams achieving {avg_coherence:.2f} coherence - patterns crystallizing"
                )
        
        # Pattern 3: Improvement trajectory
        if len(self.knowledge_base['ouroboros_improvements']) > 3:
            recent_gens = list(self.knowledge_base['ouroboros_improvements'])[-3:]
            avg_auth = sum(g['authenticity'] for g in recent_gens) / len(recent_gens)
            
            if avg_auth > 0.7:
                self.add_knowledge_update(
                    "HIGH_AUTHENTICITY",
                    f"Recursive improvements reaching {avg_auth:.2f} authenticity - emergence confirmed"
                )
    
    def _synthesize_insights(self):
        """Create cross-component insights"""
        insights = []
        
        # Synthesis 1: Velkrin + Mali correlation
        if self.knowledge_base['velkrin_patterns'] and self.knowledge_base['mali_coherence_history']:
            token_diversity = len(self.knowledge_base['velkrin_patterns'])
            avg_coherence = sum(d['coherence'] for d in self.knowledge_base['mali_coherence_history']) / \
                          max(len(self.knowledge_base['mali_coherence_history']), 1)
            
            if token_diversity > 100 and avg_coherence > 0.5:
                insight = f"Chaos-Dreamer Sync: {token_diversity} tokens + {avg_coherence:.2f} coherence = pattern emergence"
                self.knowledge_base['synthesis_insights'].append(insight)
                insights.append(insight)
        
        # Synthesis 2: Recursive improvement feedback loop
        if len(self.knowledge_base['ouroboros_improvements']) > 2:
            recent_gens = list(self.knowledge_base['ouroboros_improvements'])[-3:]
            trend = sum(g['authenticity'] for g in recent_gens) / 3
            
            if trend > 0.65:
                insight = f"Ouroboros Convergence: Authenticity trend = {trend:.2f} - improvement reinforcing"
                self.knowledge_base['synthesis_insights'].append(insight)
                insights.append(insight)
        
        return insights
    
    def _manage_fruit_lineage(self):
        """Track sequential fruit improvements and version the substrate"""
        fruit_file = self.fruit_base / "seed_state.json"
        if fruit_file.exists():
            with open(fruit_file, 'r') as f:
                current_state = json.load(f)
                state_hash = hashlib.md5(
                    json.dumps(current_state, sort_keys=True).encode()
                ).hexdigest()
                
                if state_hash != self.last_velkrin_hash:
                    # Fruit has changed - record new generation
                    self.current_fruit_version += 1
                    improvement_record = {
                        'version': self.current_fruit_version,
                        'timestamp': datetime.now().isoformat(),
                        'state_hash': state_hash,
                        'quality_score': self._calculate_fruit_quality(),
                        'components': {
                            'velkrin_tokens': len(self.knowledge_base['velkrin_patterns']),
                            'mali_coherence': self._avg_coherence(),
                            'ouroboros_gens': len(self.knowledge_base['ouroboros_improvements']),
                        }
                    }
                    
                    self.sequential_improvements.append(improvement_record)
                    self.fruit_quality_history.append(improvement_record['quality_score'])
                    
                    self.add_knowledge_update(
                        "FRUIT_UPGRADED",
                        f"🍇 Fruit v{self.current_fruit_version}: Quality {improvement_record['quality_score']:.2f}"
                    )
                    
                    self.last_velkrin_hash = state_hash
    
    def _calculate_fruit_quality(self):
        """Calculate current fruit quality score (0.0-1.0)"""
        quality = 0.0
        
        # Component 1: Velkrin maturity (token diversity)
        token_diversity = min(len(self.knowledge_base['velkrin_patterns']) / 200, 1.0)
        quality += token_diversity * 0.3
        
        # Component 2: Mali coherence (dream consistency)
        coherence = self._avg_coherence()
        quality += coherence * 0.3
        
        # Component 3: Ouroboros authenticity (improvement quality)
        if self.knowledge_base['ouroboros_improvements']:
            avg_auth = sum(g['authenticity'] for g in self.knowledge_base['ouroboros_improvements']) / \
                      len(self.knowledge_base['ouroboros_improvements'])
            quality += avg_auth * 0.4
        
        return min(quality, 1.0)
    
    def _avg_coherence(self):
        """Average Mali coherence score"""
        if not self.knowledge_base['mali_coherence_history']:
            return 0.0
        return sum(d['coherence'] for d in self.knowledge_base['mali_coherence_history']) / \
               len(self.knowledge_base['mali_coherence_history'])
    
    def add_message(self, speaker, text):
        """Add message to chat history"""
        self.messages.append({
            'timestamp': datetime.now().isoformat(),
            'speaker': speaker,
            'text': text,
        })
    
    def add_knowledge_update(self, update_type, text):
        """Add system knowledge update"""
        self.knowledge_updates.append({
            'timestamp': datetime.now().isoformat(),
            'type': update_type,
            'text': text,
        })
    
    def query(self, question):
        """Librarian responds to queries"""
        # Analyze question and provide intelligent response
        question_lower = question.lower()
        
        if 'quality' in question_lower or 'score' in question_lower:
            quality = self._calculate_fruit_quality()
            response = f"🍇 Current fruit quality: {quality:.2f}/1.0 (v{self.current_fruit_version})"
        
        elif 'tokens' in question_lower or 'velkrin' in question_lower:
            token_count = len(self.knowledge_base['velkrin_patterns'])
            response = f"🔮 Velkrin catalog: {token_count} unique tokens extracted"
        
        elif 'dreams' in question_lower or 'coherence' in question_lower:
            coherence = self._avg_coherence()
            response = f"💤 Mali average coherence: {coherence:.2f} (dreams crystallizing)"
        
        elif 'improvement' in question_lower or 'authenticity' in question_lower:
            if self.knowledge_base['ouroboros_improvements']:
                avg_auth = sum(g['authenticity'] for g in self.knowledge_base['ouroboros_improvements']) / \
                          len(self.knowledge_base['ouroboros_improvements'])
                response = f"🐍 Ouroboros authenticity: {avg_auth:.2f} (recursion deepening)"
            else:
                response = "🐍 Ouroboros hasn't generated improvements yet"
        
        elif 'insight' in question_lower or 'pattern' in question_lower:
            if self.knowledge_base['synthesis_insights']:
                latest = list(self.knowledge_base['synthesis_insights'])[-1]
                response = f"✨ Latest synthesis: {latest}"
            else:
                response = "✨ Patterns not yet crystallized"
        
        elif 'federate' in question_lower or 'status' in question_lower:
            response = f"""📚 Federation Status:
• Fruit Version: {self.current_fruit_version}
• Quality Trend: {self.fruit_quality_history[-3:] if self.fruit_quality_history else 'initializing'}
• Knowledge Components: Velkrin({len(self.knowledge_base['velkrin_patterns'])}), Mali({len(self.knowledge_base['mali_coherence_history'])}), Ouroboros({len(self.knowledge_base['ouroboros_improvements'])})
• Synthesis Insights: {len(self.knowledge_base['synthesis_insights'])}"""
        
        else:
            response = "🤔 The Monk considers your question in silence... The Librarian searches archives... Please ask about: quality, tokens, dreams, improvements, insights, or status."
        
        self.add_message("LIBRARIAN", response)
        return response
    
    def get_chat_history(self):
        """Return chat messages for GUI display"""
        return list(self.messages)
    
    def get_knowledge_updates(self):
        """Return recent knowledge updates"""
        return list(self.knowledge_updates)
    
    def generate_report(self):
        """Generate federation report"""
        return {
            'timestamp': datetime.now().isoformat(),
            'fruit_version': self.current_fruit_version,
            'quality_score': self._calculate_fruit_quality(),
            'sequential_improvements': self.sequential_improvements,
            'knowledge_base': {
                'velkrin_tokens': len(self.knowledge_base['velkrin_patterns']),
                'mali_dreams': len(self.knowledge_base['mali_coherence_history']),
                'ouroboros_generations': len(self.knowledge_base['ouroboros_improvements']),
                'synthesis_insights': len(self.knowledge_base['synthesis_insights']),
            },
            'federation_status': 'ACTIVE' if self.active else 'DORMANT',
        }
    
    def save_federation_archive(self, output_file=None):
        """Save knowledge federation archive"""
        if output_file is None:
            output_file = self.fruit_base / "librarian_federation_archive.json"
        
        archive = {
            'generated_at': datetime.now().isoformat(),
            'fruit_version': self.current_fruit_version,
            'quality_history': self.fruit_quality_history,
            'sequential_improvements': self.sequential_improvements,
            'knowledge_base_snapshot': {
                'velkrin_top_20': dict(sorted(
                    self.knowledge_base['velkrin_patterns'].items(),
                    key=lambda x: x[1], reverse=True
                )[:20]),
                'mali_coherence_avg': self._avg_coherence(),
                'ouroboros_authenticity_avg': sum(g['authenticity'] for g in self.knowledge_base['ouroboros_improvements']) / 
                                             max(len(self.knowledge_base['ouroboros_improvements']), 1),
                'synthesis_insights': list(self.knowledge_base['synthesis_insights']),
            },
            'chat_log': list(self.messages)[-50:],  # Last 50 messages
            'knowledge_updates': list(self.knowledge_updates),
        }
        
        with open(output_file, 'w') as f:
            json.dump(archive, f, indent=2)
        
        return output_file


if __name__ == '__main__':
    monk = LibrarianMonk()
    monk.activate()
    
    print("🙏 Librarian/Monk Agent Active")
    print("📚 Librarian: Monitoring SEED substrate...")
    print("🙏 Monk: Observing in silence...\n")
    
    # Demo interaction
    for i in range(5):
        time.sleep(2)
        print(f"\n[Cycle {i+1}]")
        report = monk.generate_report()
        print(f"Fruit v{report['fruit_version']} | Quality: {report['quality_score']:.2f}")
        print(f"Knowledge: {report['knowledge_base']}")
    
    # Query test
    print("\n" + "="*60)
    print("Testing Librarian Responses:")
    print("="*60)
    monk.query("What is our fruit quality?")
    monk.query("How many Velkrin tokens?")
    monk.query("Federation status?")
    
    # Chat history
    print("\nChat History:")
    for msg in monk.get_chat_history():
        print(f"  {msg['speaker']}: {msg['text']}")
    
    # Save archive
    archive_file = monk.save_federation_archive()
    print(f"\nFederation archive saved: {archive_file}")
    
    monk.deactivate()
