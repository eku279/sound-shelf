#!/usr/bin/env python3
"""Pick sounds from the shelf. Needs only Python 3.

  python3 tools/shelf.py list
  python3 tools/shelf.py pick page-turn:3 thud --series topic-film --day 2027-01-05
  python3 tools/shelf.py pick oars --series topic-film --credit       (allows sounds that need a credit line)

"page-turn:3" asks for three takes. Each day a series starts with the next take, so its videos on two days in a row
don't open with the same sound (as long as there are two takes or more). Keep the name of a series the same.
The same day and series always give the same answer.
Only sounds with the status "yes" are given. --waiting also gives sounds that still wait for a listener.
The answer is JSON: the file, its length, "hit" (the second at which the sound is loudest: put that on the cut)
and, where one is needed, the credit line for the description."""
import argparse, datetime, json, pathlib, sys, zlib

HERE = pathlib.Path(__file__).resolve().parent.parent

def load():
    return json.loads((HERE / 'shelf.json').read_text(encoding='utf-8'))

def usable(take, credit, waiting):
    return (take['status'] == 'yes' or (waiting and take['status'] == 'waiting')) and (credit or not take['credit'])

def pick(shelf, wishes, series='', day=None, credit=False, waiting=False):
    day = day or datetime.date.today()
    groups = {g['id']: g for g in shelf['groups']}
    sounds, missing = [], []
    for wish in wishes:
        name, _, n = wish.partition(':')
        n = int(n or 1) if (n or '1').isdecimal() else 0
        if n < 1:
            missing.append({'sound': wish, 'why': 'the number after the colon must be 1 or more'})
            continue
        if name not in groups:
            missing.append({'sound': name, 'why': 'not on the shelf'})
            continue
        takes = [t for t in groups[name]['takes'] if usable(t, credit, waiting)]
        if not takes:
            all_ = groups[name]['takes']
            why = 'needs a credit line: add --credit' if any(usable(t, True, waiting) for t in all_) else \
                  'still waits for a listener' if any(t['status'] == 'waiting' for t in all_) else 'taken off the shelf'
            missing.append({'sound': name, 'why': why})
            continue
        start = day.toordinal() + zlib.crc32(f'{series}/{name}'.encode())
        for i in range(n):
            t = takes[(start + i) % len(takes)]
            sounds.append({'sound': name, 'id': t['id'], 'path': str(HERE / t['file']), 'kind': groups[name]['kind'],
                           'seconds': t['seconds'], 'hit': t['hit'], 'loudness': t['loudness'], 'credit': t['credit'], 'ai': t['licence'] == 'AI-made'})
    need = any(s['credit'] for s in sounds)
    return {'sounds': sounds, 'missing': missing, 'credit_line': shelf['attribution'] if need else None}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='do', required=True)
    sub.add_parser('list')
    q = sub.add_parser('pick')
    q.add_argument('sounds', nargs='+')
    q.add_argument('--series', default='')
    q.add_argument('--day', type=datetime.date.fromisoformat)
    q.add_argument('--credit', action='store_true')
    q.add_argument('--waiting', action='store_true')
    a = p.parse_args()
    shelf = load()
    if a.do == 'list':
        for g in shelf['groups']:
            n = {s: sum(t['status'] == s for t in g['takes']) for s in ('yes', 'waiting', 'no')}
            c = [t['credit'] for t in g['takes']]
            mark = ' (needs credit)' if c and all(c) else ' (some need credit)' if any(c) else ''
            print(f"{g['id']:14} {g['kind']:5} yes {n['yes']}, waiting {n['waiting']}, no {n['no']}  {g['when']}{mark}")
        return
    out = pick(shelf, a.sounds, a.series, a.day, a.credit, a.waiting)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    sys.exit(1 if out['missing'] else 0)   # 1: at least one wish could not be met

if __name__ == '__main__':
    main()
