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
rows = []
for b in books:
    n = sum(1 for c in range(1, b['chapters'] + 1) if '%s-%d' % (b['code'], c) in m['chapters'])
    rows.append('| %s | %d / %d |' % (b['name'], n, b['chapters']))
open('site/STATUS.md', 'w').write('# Verbum Bible audio\n\n%d of %d chapters recorded (%s).\n\n| Book | Chapters |\n|---|---|\n' % (done, total, m['updated']) + '\n'.join(rows) + '\n')
print(done, 'of', total)
