# update_embeddings.py — one-shot: scan hook files for pending embedding requests and compute embeddings
import json
import os
from pathlib import Path
from mora.mora import Mora

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / 'hooks_data'

if __name__ == '__main__':
    m = Mora()
    for p in HOOKS.glob('hook_*.json'):
        try:
            h = json.loads(p.read_text(encoding='utf-8'))
        except Exception:
            continue
        pending = h.get('pending_embeddings') or {}
        if not pending:
            continue
        ids = []
        for doc_id, info in pending.items():
            m.add_document(doc_id, info.get('text',''), meta={'hook': p.stem})
            ids.append(doc_id)
        m.update_embeddings(ids)
        h['pending_embeddings'] = {}
        p.write_text(json.dumps(h, indent=2))
    print('update loop finished')