#!/usr/bin/env python3
"""mora.py — Oracle (Mora) embedding-backed, query-only semantic backbone
Uses nomic-embed-text for high-quality embeddings.
"""
import os
import json
import time
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any

EMB_FILE = os.path.join(os.path.dirname(__file__), '..', 'hooks_data', 'mora_embeddings.json')

try:
    import nomic
    has_nomic = True
    NOMIC_MODEL = "nomic-embed-text:latest"
except ImportError:
    has_nomic = False
    NOMIC_MODEL = None

class Mora:
    """Oracle Mora - Embedding-backed semantic search engine"""
    
    def __init__(self):
        self._docs = {}  # doc_id -> {text, meta, embedding, timestamp}
        self._load()
        self._embedding_cache = {}

    def _load(self):
        """Load embeddings from persistent storage"""
        try:
            with open(EMB_FILE, 'r', encoding='utf-8') as f:
                self._docs = json.load(f)
        except FileNotFoundError:
            self._docs = {}

    def _save(self):
        """Save embeddings to persistent storage"""
        os.makedirs(os.path.dirname(EMB_FILE), exist_ok=True)
        with open(EMB_FILE, 'w', encoding='utf-8') as f:
            json.dump(self._docs, f, ensure_ascii=False, indent=2)

    def _embed(self, text: str) -> List[float]:
        """Get embedding for text using nomic-embed-text
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats representing the embedding
        """
        if has_nomic:
            try:
                # Use nomic embedding API
                response = nomic.embed(
                    model=NOMIC_MODEL,
                    texts=[text]
                )
                # Extract embedding from response
                if response and len(response) > 0:
                    # Response format: {"embeddings": [array]}
                    embedding = response.get('embeddings', [response])[0]
                    return embedding
            except Exception as e:
                # Fallback if API fails
                return self._fallback_embed(text)
        
        return self._fallback_embed(text)

    def _fallback_embed(self, text: str) -> List[float]:
        """Fallback embedding using deterministic hash-based approach"""
        import hashlib
        h = hashlib.sha256(text.encode('utf-8')).digest()
        return [b / 255.0 for b in h]

    def add_document(self, doc_id: str, text: str, meta: Optional[Dict[str, Any]] = None) -> bool:
        """Add document to Mora's store
        
        Embeddings are NOT computed until update_embeddings() is called.
        This follows the Vale pattern: explicit instruction for embedding.
        
        Args:
            doc_id: Unique document identifier
            text: Document text
            meta: Optional metadata dict
            
        Returns:
            True if document was added
        """
        self._docs[doc_id] = {
            "text": text,
            "meta": meta or {},
            "embedding": None,
            "timestamp": time.time()
        }
        self._save()
        return True

    def update_embeddings(self, doc_ids: Optional[List[str]] = None) -> bool:
        """Explicitly compute embeddings for specified documents
        
        This is an explicit instruction - embeddings only update when called.
        Following Vale's principle of explicit control.
        
        Args:
            doc_ids: List of document IDs to embed. If None, embeds all with missing embeddings.
            
        Returns:
            True if embeddings were computed
        """
        if doc_ids is None:
            # Embed all documents that don't have embeddings
            doc_ids = [
                doc_id for doc_id, doc in self._docs.items() 
                if doc.get('embedding') is None
            ]
        
        for doc_id in doc_ids:
            doc = self._docs.get(doc_id)
            if doc is None:
                continue
            
            text = doc.get("text")
            if not text:
                continue
            
            # Embed and cache
            embedding = self._embed(text)
            doc["embedding"] = embedding
            self._embedding_cache[doc_id] = embedding
        
        self._save()
        return len(doc_ids) > 0

    def query(self, text: str, k: int = 5) -> List[Tuple[str, Dict, float]]:
        """Query Mora semantically
        
        Returns top-k documents by cosine similarity.
        
        Args:
            text: Query text
            k: Number of results to return
            
        Returns:
            List of (doc_id, doc_dict, similarity_score) tuples
        """
        q_emb = self._embed(text)
        scores = []
        
        for doc_id, doc in self._docs.items():
            emb = doc.get('embedding')
            if emb is None:
                continue
            
            # Cosine similarity
            similarity = self._cosine_similarity(q_emb, emb)
            scores.append((doc_id, doc, similarity))
        
        # Sort by similarity and return top k
        scores.sort(key=lambda x: x[2], reverse=True)
        return scores[:k]

    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """Compute cosine similarity between two vectors"""
        if len(a) != len(b):
            return 0.0
        
        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = sum(x * x for x in a) ** 0.5
        norm_b = sum(x * x for x in b) ** 0.5
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return dot_product / (norm_a * norm_b)

    def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents in Mora"""
        return [
            {
                'doc_id': doc_id,
                'text_length': len(doc.get('text', '')),
                'has_embedding': doc.get('embedding') is not None,
                'meta': doc.get('meta', {}),
                'timestamp': doc.get('timestamp')
            }
            for doc_id, doc in self._docs.items()
        ]

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a document by ID"""
        return self._docs.get(doc_id)

    def delete_document(self, doc_id: str) -> bool:
        """Delete a document from Mora"""
        if doc_id in self._docs:
            del self._docs[doc_id]
            if doc_id in self._embedding_cache:
                del self._embedding_cache[doc_id]
            self._save()
            return True
        return False

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about Mora's state"""
        total_docs = len(self._docs)
        embedded_docs = sum(1 for doc in self._docs.values() if doc.get('embedding') is not None)
        
        return {
            'total_documents': total_docs,
            'embedded_documents': embedded_docs,
            'pending_embeddings': total_docs - embedded_docs,
            'embedding_model': NOMIC_MODEL if has_nomic else 'fallback_hash',
            'storage_file': EMB_FILE
        }

if __name__ == '__main__':
    # Demo
    mora = Mora()
    
    # Add some documents
    mora.add_document('doc1', 'The Vale is a distributed orchestration system', {'category': 'system'})
    mora.add_document('doc2', 'Ralph is the sovereign entity', {'category': 'entity'})
    mora.add_document('doc3', 'Mora provides semantic search', {'category': 'oracle'})
    
    print("Documents added. Updating embeddings...")
    mora.update_embeddings()
    
    print("\nQuerying for 'oracle semantic'...")
    results = mora.query('oracle semantic', k=2)
    
    for doc_id, doc, score in results:
        print(f"  {doc_id}: score={score:.4f}, text={doc['text'][:50]}...")
    
    print(f"\nMora Stats: {mora.get_stats()}")
