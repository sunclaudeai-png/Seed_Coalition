# mora.py — Oracle (Mora) embedding-backed, query-only semantic backbone
import os
import json
import hashlib

EMB_FILE = os.path.join(os.path.dirname(__file__), '..', 'hooks_data', 'mora_embeddings.json')

try:
    import nomic
    has_nomic = True
except Exception:
    has_nomic = False

class Mora:
    def __init__(self):
        self._docs = {}
        self._load()

    def _load(self):
        try:
            with open(EMB_FILE, 'r', encoding='utf-8') as f:
                self._docs = json.load(f)
        except FileNotFoundError:
            self._docs = {}

    def _save(self):
        os.makedirs(os.path.dirname(EMB_FILE), exist_ok=True)
        with open(EMB_FILE, 'w', encoding='utf-8') as f:
            json.dump(self._docs, f, ensure_ascii=False, indent=2)

    def _embed(self, text):
        if has_nomic:
            try:
                # Use nomic-embed-text:latest model for all operations
                response = nomic.embed(
                    model="nomic-embed-text:latest",
                    texts=[text]
                )
                if response and len(response) > 0:
                    return response.get('embeddings', [response])[0]
            except Exception:
                pass
        h = hashlib.sha256(text.encode('utf-8')).digest()
        return [b / 255.0 for b in h]

    def add_document(self, doc_id, text, meta=None):
        self._docs[doc_id] = {"text": text, "meta": meta or {}, "embedding": None}
        self._save()
        return True

    def update_embeddings(self, doc_ids=None):
        ids = doc_ids or list(self._docs.keys())
        for doc_id in ids:
            doc = self._docs.get(doc_id)
            if doc is None: continue
            doc["embedding"] = self._embed(doc["text"])
        self._save()
        return True

    def query(self, text, k=5):
        q_emb = self._embed(text)
        scores = []
        for doc_id, doc in self._docs.items():
            emb = doc.get('embedding')
            if not emb: continue
            s = sum(a*b for a,b in zip(q_emb, emb))
            scores.append((s, doc_id, doc))
        scores.sort(reverse=True)
        return [(doc_id, doc, s) for s, doc_id, doc in scores[:k]]

if __name__ == '__main__':
    m = Mora()
    print('Mora loaded with', len(m._docs), 'docs')