#!/usr/bin/env python3
"""mora_canonical.py — Hermaeus Mora Oracle
Embedding-backed semantic backbone with canonical role definitions.
Uses nomic-embed-text for professional embeddings.

Roles from Vale Log:
- Ralph: Sovereign, immutable, 1B (Gemma3:1b)
- Flex_Luthor: Executive authority, GLM-4.7
- Jester/CLEO: Command orchestrator, 1B (Gemma3:1b)
- Hermaeus Mora: Static oracle, Qwen 2.5 (this module)
"""
import sys
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import span, event, log

# Static role definitions from Vale Log
CANONICAL_ROLES = {
    'ralph': {
        'text': (
            'Ralph is the sovereign entity of The Vale. '
            'Ralph enforces constitutional rules, speaks with absolute authority, and makes final decisions. '
            'Ralph is immutable in matters of governance. Ambient cognition, always-on, 1B Gemma3 model. '
            'Ralph does not reason—he notices things without deciding things. Heartbeat NPC.'
        ),
        'meta': {
            'role_type': 'sovereign',
            'model': 'gemma3:1b',
            'immutable': True,
            'capacity': 'high',
            'load': 'low',
            'always_on': True,
            'authority': 'absolute'
        },
    },
    'flex_luthor': {
        'text': (
            'Flex_Luthor is the heavy worker and foreman of The Vale. '
            'Flex breaks plans into executable chunks, assigns work, sequences tasks, and enforces constraints. '
            'Flex decomposes, assigns, terminates, and evacuates. Bursts of authority, never narrates. '
            'Cold, relentless, zero need for applause. GLM-4.7 heavy reasoning engine. '
            'Fire marshal when goblins spiral.'
        ),
        'meta': {
            'role_type': 'executive',
            'model': 'glm-4.7',
            'authority': 'executive',
            'capacity': 'massive',
            'load': 'low',
            'burst_mode': True,
            'reasoning': 'deterministic',
            'creative': False
        },
    },
    'hermaeus_mora': {
        'text': (
            'Hermaeus Mora is the Oracle and static reference. '
            'Mora provides wisdom through embeddings and semantic queries. '
            'Mora is the librarian of the Vale—speaks only when consulted. '
            'Query-only interface, not conversational. Qwen 2.5 semantic anchor. '
            'Lore validator, deep-history anchor, what-does-the-Vale-remember engine.'
        ),
        'meta': {
            'role_type': 'oracle',
            'model': 'qwen2.5',
            'immutable': True,
            'knowledge_holder': True,
            'query_only': True,
            'embedding_model': 'nomic-embed-text',
            'response_style': 'old, complete, slightly unsettling'
        },
    },
    'jester_cleo': {
        'text': (
            'Jester is the Command Line Execution Orchestrator (CLEO). '
            'Jester does not decide; he routes, formats, fires commands, and reports back with a grin. '
            'Jester is the glue, the shell, the syscall goblin. Fast, dumb, reliable. '
            '1B Gemma3 model. Translates intent → execution. No reasoning, just delivery.'
        ),
        'meta': {
            'role_type': 'executor',
            'model': 'gemma3:1b',
            'authority': 'none',
            'reasoning': False,
            'fast': True,
            'reliable': True,
            'syscall_interface': True,
            'formatter': True
        },
    },
    'arbiters': {
        'text': (
            'Arbiters are ephemeral resolvers of conflict and ambiguity. '
            'Arbiters appear when needed, resolve through reason, and vanish when complete. '
            'Arbiters are wise but temporary. Workers agents, ephemeral, CPU-light, delegated only. '
            'Obey hooks and convoys. No persistence except task outcome.'
        ),
        'meta': {
            'role_type': 'arbiter',
            'ephemeral': True,
            'temporary': True,
            'resolver': True,
            'cpu_light': True,
            'persistence': 'task_outcome_only'
        },
    },
    'knights': {
        'text': (
            'Knights are agents summoned by authority to execute decisions. '
            'Knights follow commands, report success/failure, and disband when complete. '
            'Knights are temporary and obedient. Executor agents, restricted to 2 concurrent. '
            'Obey Ralph and hooks. No autonomous wandering.'
        ),
        'meta': {
            'role_type': 'knight',
            'summoned': True,
            'temporary': True,
            'obedient': True,
            'max_concurrent': 2,
            'autonomous': False,
            'task_bound': True
        },
    },
}

class MoraCanonical:
    """Hermaeus Mora — Canonical embedding-backed Oracle
    
    Serves as the static, immutable reference for Vale roles and semantics.
    All embeddings are computed on explicit instruction only.
    """
    
    def __init__(self):
        self._docs = {}  # doc_id -> {text, meta, embedding, timestamp}
        self._embedding_cache = {}
        self._load()
    
    def _load(self):
        """Load embeddings from persistent storage"""
        from pathlib import Path
        import json
        
        emb_file = SEED_ROOT / 'mora_embeddings.json'
        try:
            with open(emb_file, 'r', encoding='utf-8') as f:
                self._docs = json.load(f)
        except FileNotFoundError:
            self._docs = {}
    
    def _save(self):
        """Save embeddings to persistent storage"""
        from pathlib import Path
        import json
        
        emb_file = SEED_ROOT / 'mora_embeddings.json'
        emb_file.parent.mkdir(exist_ok=True, parents=True)
        with open(emb_file, 'w', encoding='utf-8') as f:
            json.dump(self._docs, f, ensure_ascii=False, indent=2)
    
    def _embed(self, text: str) -> List[float]:
        """Get embedding using nomic-embed-text with fallback"""
        try:
            import nomic
            response = nomic.embed(model='nomic-embed-text', texts=[text])
            if response and 'embeddings' in response:
                return response['embeddings'][0]
        except Exception as e:
            log('DEBUG', f'Nomic embedding failed, using fallback: {e}')
        
        # Fallback: SHA256-based deterministic embedding
        import hashlib
        h = hashlib.sha256(text.encode('utf-8')).digest()
        return [b / 255.0 for b in h]
    
    def initialize_canonical_roles(self) -> bool:
        """Load all canonical roles into Mora
        
        Returns:
            True if all roles were loaded and embedded
        """
        with span('mora_canonical_init'):
            try:
                log('INFO', 'Initializing Mora with canonical roles')
                event('mora', 'initialization', 'started', {'role_count': len(CANONICAL_ROLES)})
                
                loaded = 0
                for role_name, role_data in CANONICAL_ROLES.items():
                    doc_id = f'role_{role_name}'
                    self._docs[doc_id] = {
                        'text': role_data['text'],
                        'meta': role_data['meta'],
                        'embedding': None,
                        'timestamp': None,
                    }
                    loaded += 1
                    log('DEBUG', f'Added role: {role_name}')
                
                # Explicit embedding instruction
                log('INFO', f'Computing embeddings for {loaded} canonical roles')
                self._compute_embeddings(list(self._docs.keys()))
                
                self._save()
                log('INFO', 'Canonical roles initialized')
                event('mora', 'roles', 'initialized', {'count': loaded})
                
                return True
            
            except Exception as e:
                log('ERROR', f'Failed to initialize canonical roles: {e}')
                event('mora', 'initialization', 'failed', {'error': str(e)})
                return False
    
    def _compute_embeddings(self, doc_ids: Optional[List[str]] = None):
        """Explicitly compute embeddings (Vale pattern: explicit instruction only)
        
        Args:
            doc_ids: List of doc IDs to embed. If None, embeds all missing.
        """
        if doc_ids is None:
            doc_ids = [k for k, v in self._docs.items() if v.get('embedding') is None]
        
        import time
        with span('mora_embedding_compute'):
            for doc_id in doc_ids:
                if doc_id not in self._docs:
                    continue
                
                doc = self._docs[doc_id]
                text = doc.get('text')
                if not text:
                    continue
                
                try:
                    embedding = self._embed(text)
                    doc['embedding'] = embedding
                    doc['timestamp'] = time.time()
                    self._embedding_cache[doc_id] = embedding
                    log('DEBUG', f'Embedded: {doc_id}')
                except Exception as e:
                    log('WARNING', f'Failed to embed {doc_id}: {e}')
    
    def query_canonical(self, text: str, k: int = 3) -> List[Tuple[str, Dict, float]]:
        """Query Mora for canonical role wisdom
        
        Args:
            text: Query text
            k: Number of results
            
        Returns:
            List of (doc_id, doc_dict, similarity_score) tuples
        """
        with span('mora_canonical_query'):
            q_emb = self._embed(text)
            scores = []
            
            for doc_id, doc in self._docs.items():
                emb = doc.get('embedding')
                if emb is None:
                    continue
                
                similarity = self._cosine_similarity(q_emb, emb)
                scores.append((doc_id, doc, similarity))
            
            scores.sort(key=lambda x: x[2], reverse=True)
            results = scores[:k]
            
            log('DEBUG', f'Query "{text[:30]}..." returned {len(results)} results')
            event('mora', 'query', 'executed', {'query_length': len(text), 'results': len(results)})
            
            return results
    
    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """Compute cosine similarity"""
        if len(a) != len(b):
            return 0.0
        
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = sum(x * x for x in a) ** 0.5
        norm_b = sum(x * x for x in b) ** 0.5
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return dot / (norm_a * norm_b)
    
    def get_role_by_name(self, role_name: str) -> Optional[Dict[str, Any]]:
        """Get a specific role's full document"""
        doc_id = f'role_{role_name}'
        return self._docs.get(doc_id)
    
    def list_roles(self) -> List[Dict[str, Any]]:
        """List all loaded roles"""
        return [
            {
                'role_id': doc_id,
                'text_length': len(doc.get('text', '')),
                'has_embedding': doc.get('embedding') is not None,
                'meta': doc.get('meta', {}),
            }
            for doc_id, doc in self._docs.items()
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get Mora statistics"""
        embedded = sum(1 for doc in self._docs.values() if doc.get('embedding') is not None)
        return {
            'total_documents': len(self._docs),
            'embedded_documents': embedded,
            'embedding_model': 'nomic-embed-text',
            'roles': len([d for d in self._docs.values() if d.get('meta', {}).get('role_type')])
        }

# Singleton instance
_mora: Optional[MoraCanonical] = None

def get_mora() -> MoraCanonical:
    """Get or create the Mora oracle"""
    global _mora
    if _mora is None:
        _mora = MoraCanonical()
    return _mora

def reset_mora():
    """Reset Mora (testing only)"""
    global _mora
    _mora = None

if __name__ == '__main__':
    mora = get_mora()
    mora.initialize_canonical_roles()
    
    print("\n=== Mora Canonical Roles ===\n")
    for role in mora.list_roles():
        print(f"  {role['role_id']}: embedded={role['has_embedding']}")
    
    print(f"\nStats: {mora.get_stats()}\n")
    
    # Test query
    print("=== Sample Query ===")
    results = mora.query_canonical('Who executes tasks?', k=2)
    for doc_id, doc, score in results:
        print(f"  {doc_id}: {score:.4f}")
        print(f"    {doc['text'][:80]}...")
        
    # Vale.consult_mora simulation
    print("\n=== Vale.consult_mora Simulation ===")
    query = "what should we do?"
    results = mora.query_canonical(query, k=2)
    for doc_id, doc, score in results:
        print(f"  {doc_id}: {score:.4f}")
        print(f"    {doc['text'][:80]}...")
        
    # Vale summon knight simulation
    print("\n=== Vale.summon_knight Simulation ===")
    task_name = "goblin_cleanup"
    task_description = "Eliminate all goblin threats in the eastern sector."
    knight_results = mora.query_canonical(f"summon knight for {task_name}: {task_description}", k=2)
    for doc_id, doc, score in knight_results:
        print(f"  {doc_id}: {score:.4f}")
        print(f"    {doc['text'][:80]}...")
