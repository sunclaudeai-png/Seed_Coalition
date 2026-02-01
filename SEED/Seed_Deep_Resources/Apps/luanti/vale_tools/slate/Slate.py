#!/usr/bin/env python3
"""Slate.py — Command palette for The Vale orchestration (Luanti-integrated)
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOKS_DIR = ROOT / 'hooks_data'

ROLE_ORDER = ['convoy','arbiter','knight','oracle','ralph']

def _hook_path(name):
    return HOOKS_DIR / f"hook_{name}.json"

def load_hook(name):
    p = _hook_path(name)
    if not p.exists(): return None
    return json.loads(p.read_text(encoding='utf-8'))

def cmd_invite(args):
    name = args.name.lower()
    if name == 'ralph':
        p = _hook_path('ralph')
        if p.exists():
            print('Cannot invite: Ralph already present')
            return 1
        p.write_text(json.dumps({'owner': args.actor, 'immutable': True}))
        print('Ralph invited. spawn with `spawn_ralph`')
        return 0
    print('Invite not supported for', name)
    return 1

def cmd_spawn_ralph(args):
    p = _hook_path('ralph')
    if not p.exists():
        print('Ralph must be invited first')
        return 1
    state = json.loads(p.read_text(encoding='utf-8'))
    state['spawned'] = True
    state['model_binding'] = 'raptor-mini'
    p.write_text(json.dumps(state))
    print('Ralph spawned (ceremonial).')
    return 0

# Role helpers
def role_rank(role):
    try:
        return ROLE_ORDER.index(role)
    except ValueError:
        return -1

def cmd_summon_knight(args):
    actor = args.actor.lower() if hasattr(args,'actor') else 'console'
    if role_rank(actor) < role_rank('oracle') and actor != 'ralph':
        print('Permission denied: summon_knight requires Oracle or higher')
        return 1
    p = _hook_path('knight_request_' + actor)
    p.write_text(json.dumps({'actor': actor, 'status': 'requested'}))
    print('Knight summon requested by', actor)
    return 0

def cmd_summon_arbiter(args):
    actor = args.actor.lower() if hasattr(args,'actor') else 'console'
    if role_rank(actor) < role_rank('knight'):
        print('Permission denied: summon_arbiter requires Knight or higher')
        return 1
    p = _hook_path('arbiter_request_' + actor)
    p.write_text(json.dumps({'actor': actor, 'status': 'requested'}))
    print('Arbiter summon requested by', actor)
    return 0

def cmd_consult_ralph(args):
    p = _hook_path('ralph')
    if not p.exists():
        print('Ralph is not present to consult')
        return 1
    st = json.loads(p.read_text(encoding='utf-8'))
    if not st.get('spawned'):
        print('Ralph not spawned')
        return 1
    prompt = args.prompt.lower()
    if 'status' in prompt:
        print('Ralph: State nominal.')
    else:
        print('Ralph: Affirmative.')
    return 0

def cmd_create_convoy(args):
    cid = args.convoy_id
    tasks = args.tasks or []
    p = ROOT / f"convoy_{cid}.json"
    p.write_text(json.dumps({'id': cid, 'tasks': tasks, 'pos': 0}))
    print('Convoy created:', cid)
    return 0

def cmd_request_hook_embedding(args):
    p = _hook_path(args.hook)
    if not p.exists():
        print('No such hook', args.hook)
        return 1
    h = json.loads(p.read_text(encoding='utf-8'))
    h['pending_embeddings'] = h.get('pending_embeddings', {})
    h['pending_embeddings'][args.doc_id] = {'text': args.text}
    p.write_text(json.dumps(h, indent=2))
    print('Requested embedding for', args.doc_id, 'on hook', args.hook)
    return 0

def cmd_query_mora(args):
    try:
        from mora.mora import Mora
    except Exception as e:
        print('Mora unavailable:', e)
        return 1
    m = Mora()
    res = m.query(args.text, k=args.k)
    for doc_id, doc, s in res:
        print(f"{doc_id}: score={s:.4f} meta={doc.get('meta')}")
    return 0

def main(argv=None):
    parser = argparse.ArgumentParser(prog='Slate')
    sub = parser.add_subparsers(dest='cmd')

    p = sub.add_parser('invite'); p.add_argument('name'); p.add_argument('--actor', default='console'); p.set_defaults(func=cmd_invite)
    p = sub.add_parser('spawn_ralph'); p.set_defaults(func=cmd_spawn_ralph)
    p = sub.add_parser('summon_knight'); p.add_argument('--actor', default='console'); p.set_defaults(func=cmd_summon_knight)
    p = sub.add_parser('summon_arbiter'); p.add_argument('--actor', default='console'); p.set_defaults(func=cmd_summon_arbiter)
    p = sub.add_parser('consult_ralph'); p.add_argument('prompt'); p.set_defaults(func=cmd_consult_ralph)
    p = sub.add_parser('create_convoy'); p.add_argument('convoy_id'); p.add_argument('tasks', nargs='*'); p.set_defaults(func=cmd_create_convoy)
    p = sub.add_parser('request_hook_embedding'); p.add_argument('hook'); p.add_argument('doc_id'); p.add_argument('text'); p.set_defaults(func=cmd_request_hook_embedding)
    p = sub.add_parser('query_mora'); p.add_argument('text'); p.add_argument('--k', type=int, default=3); p.set_defaults(func=cmd_query_mora)

    args = parser.parse_args(argv)
    if not hasattr(args, 'func'):
        parser.print_help(); return 1
    return args.func(args)

if __name__ == '__main__':
    sys.exit(main())