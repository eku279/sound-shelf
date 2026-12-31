#!/usr/bin/env python3
"""Check the shelf before a change goes live: python3 tools/check.py"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
SOUNDS = (HERE / 'sounds').resolve()
shelf = json.loads((HERE / 'shelf.json').read_text(encoding='utf-8'))
credits = (HERE / 'CREDITS.md').read_text(encoding='utf-8')
by, free = credits.split('## Sounds that need no credit')
rows = lambda part: re.findall(r'^\| ([a-z-]+-\d+) \|', part, re.M)
number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
bad, ids, files, seen = [], {}, set(), set()

for s in shelf['sections']:
    if s['id'] in seen or not s.get('en') or not s.get('uk'): bad.append(f"section {s['id']}: twice, or no name")
    seen.add(s['id'])
sections, seen = set(seen), set()
for g in shelf['groups']:
    if g['id'] in seen: bad.append(f"{g['id']}: this kind is there twice")
    seen.add(g['id'])
    for k in ('en', 'uk', 'when', 'when_uk'):
        if not g.get(k): bad.append(f"{g['id']}: {k} is empty")
    if g['section'] not in sections or g['kind'] not in ('shot', 'loop') or not g['takes']: bad.append(f"{g['id']}: section, kind or takes")
    for t in g['takes']:
        i, f, sec, hit = t['id'], (HERE / t['file']).resolve(), t['seconds'], t['hit']
        if i in ids: bad.append(f'{i}: twice')
        ids[i] = t['licence']
        if f in files: bad.append(f'{i}: the file belongs to another sound too')
        files.add(f)
        if f.parent != SOUNDS or not f.is_file() or f.stat().st_size < 500: bad.append(f'{i}: no sound file in sounds/')
        if t['status'] not in ('yes', 'no', 'waiting'): bad.append(f'{i}: status')
        if t['licence'] not in ('CC0 1.0', 'Public domain', 'CC BY 4.0', 'AI-made') or t['credit'] != (t['licence'] == 'CC BY 4.0'): bad.append(f'{i}: licence')
        if not t['url'].startswith('https://'): bad.append(f'{i}: source')
        if not re.fullmatch('[0-9a-z]{36}', t['wave']): bad.append(f'{i}: wave')
        if not number(sec) or not 0 < sec <= (10 if g['kind'] == 'shot' else 20): bad.append(f'{i}: length')
        elif g['kind'] == 'loop' and hit is not None or g['kind'] == 'shot' and not (number(hit) and 0 <= hit <= sec): bad.append(f'{i}: hit')
for f in SOUNDS.iterdir():
    if f.resolve() not in files: bad.append(f'{f.name}: not in shelf.json')
for part, credit in ((by, True), (free, False)):
    if sorted(rows(part)) != sorted(i for i, l in ids.items() if (l == 'CC BY 4.0') == credit): bad.append('CREDITS.md differs from shelf.json: run tools/credits.py')
if 'CC BY 4.0' in ids.values() and (not shelf.get('attribution') or shelf['attribution'] not in by): bad.append('the credit line is missing or differs in CREDITS.md')
print('\n'.join(bad) or f"All good: {len(ids)} sounds of {len(shelf['groups'])} kinds.")
sys.exit(bool(bad))
