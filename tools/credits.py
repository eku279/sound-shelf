#!/usr/bin/env python3
"""Write CREDITS.md from shelf.json: python3 tools/credits.py (after every change to shelf.json)"""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
shelf = json.loads((HERE / 'shelf.json').read_text(encoding='utf-8'))
takes = [t for g in shelf['groups'] for t in g['takes']]
cell = lambda s: s.replace('|', '/').replace('[', '(').replace(']', ')')
out = ['# Credits', '', 'Every sound was trimmed, brought to an even loudness and saved as a mono MP3. The originals are linked.', '',
       '## Sounds that need a credit line (CC BY 4.0)', '', 'If a video uses one of these, put this line in its description:', '', '> ' + shelf['attribution'], '',
       '| Sound | Original file |', '|---|---|']
out += [f"| {t['id']} | {cell(t['original'])} |" for t in takes if t['credit']]
out += ['', 'License: https://creativecommons.org/licenses/by/4.0/ . Source: https://github.com/facebookincubator/Meta-open-sound', '',
        '## Sounds that need no credit (CC0 1.0 or public domain)', '', 'Thank you to the people who gave these away.', '',
        '| Sound | Original file | By | License | Source |', '|---|---|---|---|---|']
out += [f"| {t['id']} | {cell(t['original'])} | {cell(t['author'])} | {t['licence']} | [{cell(t['source'])}]({t['url'].replace('(', '%28').replace(')', '%29')}) |" for t in takes if not t['credit'] and t['licence'] != 'AI-made']
out += ['', '## Sounds made with AI', '', 'No free recording was found for these, so Google Gemini made them. They are not recordings of the real thing: say so if somebody asks.',
        'They need no credit line. Google claims no ownership of them, but its terms do not allow using them to develop AI models: https://policies.google.com/terms', '',
        '| Sound | Origin | Made with |', '|---|---|---|']
out += [f"| {t['id']} | {cell(t['original'])} | {cell(t['source'])} |" for t in takes if t['licence'] == 'AI-made']
out += ['', 'Most CC0 files were found through [free-sfx-library](https://github.com/Robj1925/free-sfx-library), which records the license of each source.',
        'The public domain recordings come from Wikimedia Commons, where most were saved from the former site PDSounds.org.',
        'CC0: https://creativecommons.org/publicdomain/zero/1.0/', '']
(HERE / 'CREDITS.md').write_text('\n'.join(out), encoding='utf-8')
print(len(takes), 'sounds')
