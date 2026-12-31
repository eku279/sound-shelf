#!/usr/bin/env python3
"""Pick sounds from the shelf. Needs only Python 3.

  python3 tools/shelf.py list
  python3 tools/shelf.py pick page-turn:3 thud --video john-19-en --day 2027-01-05
  python3 tools/shelf.py pick oars --video paul-en --credit        (allows sounds that need a credit line)

"page-turn:3" asks for three takes. The day and the name of the video decide which take comes first, so two videos
in a row don't open with the same sound. The same day and name always give the same answer.
Only sounds with the status "yes" are given. --waiting also gives sounds nobody has listened to yet.
The answer is JSON: the file, its length, "hit" (the second at which the sound is loudest: put that on the cut)
and, where one is needed, the credit line for the description."""
import argparse, datetime, json, pathlib, sys, zlib

HERE = pathlib.Path(__file__).resolve().parent.parent

def load():
    return json.loads((HERE / 'shelf.json').read_text(encoding='utf-8'))

def usable(take, credit, waiting):
    return (take['status'] == 'yes' or (waiting and take['status'] == 'waiting')) and (credit or not take['credit'])

def pick(shelf, wishes, video='', day=None, credit=False, waiting=False):
    day = day or datetime.date.today()
    groups = {g['id']: g for g in shelf['groups']}
    sounds, missing = [], []
    for wish in wishes:
        name, _, n = wish.partition(':')
        n = int(n or 1)
        if name not in groups:
            missing.append({'sound': name, 'why': 'not on the shelf'})
            continue
        takes = [t for t in groups[name]['takes'] if usable(t, credit, waiting)]
        if not takes:
            all_ = groups[name]['takes']
            why = 'needs a credit line: add --credit' if any(usable(t, True, waiting) for t in all_) else \
                  'not listened to yet' if any(t['status'] == 'waiting' for t in all_) else 'taken off the shelf'
            missing.append({'sound': name, 'why': why})
            continue
        start = day.toordinal() + zlib.crc32(f'{video}/{name}'.encode())
        for i in range(n):
            t = takes[(start + i) % len(takes)]
            sounds.append({'sound': name, 'id': t['id'], 'path': str(HERE / t['file']), 'kind': groups[name]['kind'],
                           'seconds': t['seconds'], 'hit': t['hit'], 'loudness': t['loudness'], 'credit': t['credit']})
    need = any(s['credit'] for s in sounds)
    return {'sounds': sounds, 'missing': missing, 'credit_line': shelf['attribution'] if need else None}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='do', required=True)
    sub.add_parser('list')
    q = sub.add_parser('pick')
    q.add_argument('sounds', nargs='+')
    q.add_argument('--video', default='')
    q.add_argument('--day', type=datetime.date.fromisoformat)
    q.add_argument('--credit', action='store_true')
    q.add_argument('--waiting', action='store_true')
    a = p.parse_args()
    shelf = load()
    if a.do == 'list':
        for g in shelf['groups']:
            n = {s: sum(t['status'] == s for t in g['takes']) for s in ('yes', 'waiting', 'no')}
            mark = ' (needs credit)' if all(t['credit'] for t in g['takes']) else ''
            print(f"{g['id']:14} {g['kind']:5} yes {n['yes']}, waiting {n['waiting']}, no {n['no']}  {g['when']}{mark}")
        return
    out = pick(shelf, a.sounds, a.video, a.day, a.credit, a.waiting)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    sys.exit(0 if out['sounds'] else 1)

if __name__ == '__main__':
    main()
