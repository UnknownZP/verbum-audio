#!/usr/bin/env python3
"""Merge every site/audio/BOOK-CH.json into site/manifest.json (what the app reads) and site/STATUS.md."""
import glob, json, os, datetime
books = json.load(open(os.path.join(os.path.dirname(__file__), 'books.json')))
m = {'voice': 'verbum-1', 'base': 'audio/', 'updated': datetime.date.today().isoformat(), 'chapters': {}}
for f in sorted(glob.glob('site/audio/*.json')):
    key = os.path.basename(f)[:-5]
    if os.path.exists(f[:-5] + '.m4a'): m['chapters'][key] = json.load(open(f))
done = len(m['chapters']); total = sum(b['chapters'] for b in books)
json.dump(m, open('site/manifest.json', 'w'), separators=(',', ':'))
rows = [f"| {b['name']} | {sum(1 for c in range(1, b['chapters']+1) if f\"{b['code']}-{c}\" in m['chapters'])} / {b['chapters']} |" for b in books]
open('site/STATUS.md', 'w').write(f"# Verbum Bible audio\n\n{done} of {total} chapters recorded ({m['updated']}).\n\n| Book | Chapters |\n|---|---|\n" + '\n'.join(rows) + '\n')
print(done, 'of', total)
