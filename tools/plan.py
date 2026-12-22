#!/usr/bin/env python3
"""Plan a recording run in Bible order: list every chapter not yet in its v1-BOOK release, split the list into small
consecutive chunks and deal them out to the parallel jobs, so all jobs work from Genesis downward together.
Usage: python3 tools/plan.py JOBS [BOOK ...]   (reads releases with gh; prints the JSON matrix)"""
import json, os, subprocess, sys
jobs = int(sys.argv[1]); only = set(sys.argv[2:])
books = json.load(open(os.path.join(os.path.dirname(__file__), 'books.json')))
rel = json.loads(subprocess.run(['gh', 'api', '--paginate', 'repos/' + os.environ['GITHUB_REPOSITORY'] + '/releases?per_page=100',
                                 '--jq', '[.[] | {t: .tag_name, a: [.assets[].name]}]'], capture_output=True, text=True, check=True).stdout.replace('][', ','))
have = {r['t']: set(r['a']) for r in rel}
todo = []
for b in books:
    if only and b['code'] not in only: continue
    a = have.get('v1-' + b['code'], set())
    todo += [f"{b['code']}:{c}" for c in range(1, b['chapters'] + 1) if not ({f"{b['code']}-{c}.m4a", f"{b['code']}-{c}.json"} <= a)]
CHUNK = 3
chunks = [todo[i:i + CHUNK] for i in range(0, len(todo), CHUNK)]
lanes = [[] for _ in range(min(jobs, len(chunks)) or 1)]
for i, ch in enumerate(chunks): lanes[i % len(lanes)] += ch
print(json.dumps([' '.join(l) for l in lanes if l]))
print(f'{len(todo)} chapters to record', file=sys.stderr)
