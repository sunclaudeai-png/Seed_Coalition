#!/usr/bin/env python3
"""mora_static_roles.py — Load Mora's static role embeddings
Initialize the Oracle with canonical role embeddings.
Ralph, Mora, Knights, Arbiters.
Once, deterministically, at boot.
"""
import sys
from pathlib import Path
from typing import List, Optional

SEED_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import span, event, log

# Static role definitions
STATIC_ROLES = {
    'ralph': {
        'text': 'Ralph is the sovereign entity of The Vale. Ralph enforces constitutional rules, speaks with authority, and makes final decisions. Ralph is immutable and infallible in matters of governance.',
        'meta': {'role_type': 'sovereign', 'immutable': True},
    },
    'mora': {
        'text': 'Mora is the Oracle, the semantic backbone of The Vale. Mora provides wisdom through embeddings, queries relationships, and speaks only when consulted. Mora is the librarian of the Vale.',
        'meta': {'role_type': 'oracle', 'knowledge_holder': True},
    },
    'knights': {
        'text': 'Knights are agents summoned by authority to execute decisions. Knights follow commands, report success/failure, and disband when complete. Knights are temporary and obedient.',
        'meta': {'role_type': 'knights', 'summoned': True, 'temporary': True},
    },
    'arbiters': {
        'text': 'Arbiters are ephemeral resolvers of conflict and ambiguity. Arbiters appear when needed, resolve through reason, and vanish when complete. Arbiters are wise but temporary.',
        'meta': {'role_type': 'arbiters', 'ephemeral': True, 'resolver': True},
    },
}

def initialize_static_roles(mora_instance, roles: Optional[List[str]] = None) -> bool:
    """Load static role embeddings into Mora
    
    Args:
        mora_instance: Mora instance to populate
        roles: List of role names to load. Defaults to all.
        
    Returns:
        True if successful
    """
    if roles is None:
        roles = list(STATIC_ROLES.keys())
    
    with span('mora_static_initialization'):
        try:
            log('INFO', f'Initializing Mora with {len(roles)} static roles')
            event('mora', 'initialization', 'started', {'role_count': len(roles)})
            
            loaded_count = 0
            for role_name in roles:
                if role_name not in STATIC_ROLES:
                    log('WARNING', f'Unknown static role: {role_name}')
                    continue
                
                role_data = STATIC_ROLES[role_name]
                mora_instance.add_document(
                    f'role_{role_name}',
                    role_data['text'],
                    meta=role_data['meta']
                )
                loaded_count += 1
                log('DEBUG', f'Added role document: role_{role_name}')
            
            # Explicitly compute embeddings for all loaded roles
            if loaded_count > 0:
                log('INFO', f'Computing embeddings for {loaded_count} roles')
                mora_instance.update_embeddings()
                log('INFO', f'Static roles embedded successfully')
                event('mora', 'embeddings', 'computed', {
                    'role_count': loaded_count,
                    'embedding_model': 'nomic-embed-text'
                })
            
            return loaded_count > 0
            
        except Exception as e:
            log('ERROR', f'Failed to initialize static roles: {e}')
            event('mora', 'initialization', 'failed', {'error': str(e)})
            return False

def verify_static_roles(mora_instance) -> bool:
    """Verify that static roles are embedded and queryable
    
    Args:
        mora_instance: Mora instance to verify
        
    Returns:
        True if all roles are embedded
    """
    with span('mora_verification'):
        stats = mora_instance.get_stats()
        expected_count = len(STATIC_ROLES)
        actual_count = stats.get('embedded_documents', 0)
        
        if actual_count >= expected_count:
            log('INFO', f'✓ Mora verified: {actual_count} roles embedded')
            event('mora', 'verification', 'passed', {'role_count': actual_count})
            return True
        else:
            log('WARNING', f'✗ Mora incomplete: {actual_count}/{expected_count} roles embedded')
            event('mora', 'verification', 'incomplete', {
                'expected': expected_count,
                'actual': actual_count
            })
            return False

def query_role_wisdom(mora_instance, query: str, k: int = 2) -> list:
    """Query Mora for role-related wisdom
    
    Args:
        mora_instance: Mora instance
        query: Query string
        k: Number of results
        
    Returns:
        List of (doc_id, doc, score) tuples
    """
    with span('mora_role_query'):
        results = mora_instance.query(query, k=k)
        log('DEBUG', f'Query "{query}" returned {len(results)} results')
        event('mora', 'query', 'completed', {
            'query_length': len(query),
            'result_count': len(results)
        })
        return results
