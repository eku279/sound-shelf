#!/usr/bin/env python3
"""Check the shelf before a change goes live: python3 tools/check.py"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
shelf = json.loads((HERE / 'shelf.json').read_text(encoding='utf-8'))
credits = (HERE / 'CREDITS.md').read_text(encoding='utf-8')
bad, ids, files = [], set(), set()
sections = {s['id'] for s in shelf['sections']}
for g in shelf['groups']:
    for k in ('en', 'uk', 'when', 'when_uk'):
        if not g.get(k):
            bad.append(f"{g['id']}: {k} is empty")
    if g['section'] not in sections or g['kind'] not in ('shot', 'loop') or not g['takes']:
        bad.append(f"{g['id']}: section, kind or takes")
    for t in g['takes']:
        i = t['id']
        f = HERE / t['file']
        files.add(f.name)
        if i in ids: bad.append(f'{i}: twice')
        ids.add(i)
        if not f.is_file() or f.stat().st_size < 500: bad.append(f'{i}: no sound file')
        if t['status'] not in ('yes', 'no', 'waiting'): bad.append(f'{i}: status')
        if t['licence'] not in ('CC0 1.0', 'CC BY 4.0') or t['credit'] != (t['licence'] == 'CC BY 4.0'): bad.append(f'{i}: licence')
        if not t['url'].startswith('https://') or f'| {i} |' not in credits: bad.append(f'{i}: source or CREDITS.md')
        if not re.fullmatch('[0-9a-z]{36}', t['wave']): bad.append(f'{i}: wave')
        if g['kind'] == 'shot' and not 0 <= t['hit'] <= t['seconds'] <= 10: bad.append(f'{i}: hit or length')
for f in (HERE / 'sounds').iterdir():
    if f.name not in files: bad.append(f'{f.name}: not in shelf.json')
print('\n'.join(bad) or f"All good: {len(ids)} sounds of {len(shelf['groups'])} kinds.")
sys.exit(bool(bad))
