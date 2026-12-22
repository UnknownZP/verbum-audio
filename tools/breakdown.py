#!/usr/bin/env python3
"""Record The Breakdown (casual passage explanations) in Verbum voice.
Reads https://verbum-catholic.vercel.app/breakdown-v181-data.js, finds clips missing from the bd1-BOOK releases and
records them as BOOK-CH-FROM-ID.m4a (ID = hash of the text, so an edited breakdown gets a new recording).
Usage: python3 tools/breakdown.py OUTDIR [MAX]"""
import json, os, re, subprocess, sys, time, urllib.request
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
SRC = 'https://verbum-catholic.vercel.app/breakdown-v181-data.js'
out = sys.argv[1]; limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
js = urllib.request.urlopen(SRC, timeout=60).read().decode()
data = json.loads(re.search(r'const breakdown181=(\{.*\});', js, re.S).group(1))
repo = os.environ['GITHUB_REPOSITORY']
rels = json.loads(subprocess.run(['gh', 'api', '--paginate', f'repos/{repo}/releases?per_page=100', '--jq', '[.[] | {t: .tag_name, a: [.assets[].name]}]'], capture_output=True, text=True, check=True).stdout.replace('][', ','))
have = {r['t']: set(r['a']) for r in rels}
todo = []
for key, ps in data.items():
    b, c = key.split(':')
    for p in ps:
        name = f'{b}-{c}-{p[0]}-{p[2]}.m4a'
        if name not in have.get('bd1-' + b, set()): todo.append((b, name, p[3]))
print(len(todo), 'breakdowns to record', flush=True)
if not todo: sys.exit(0)
os.makedirs(out, exist_ok=True)
k = Kokoro(os.environ.get('KOKORO_MODEL', 'kokoro-v1.0.onnx'), os.environ.get('KOKORO_VOICES', 'voices-v1.0.bin'))
voice = k.get_voice_style('am_michael') * 0.5 + k.get_voice_style('am_liam') * 0.5
made = set(); failed = 0
for b, name, text in todo[:limit]:
    tag = 'bd1-' + b
    if tag not in have and tag not in made:
        subprocess.run(['gh', 'release', 'create', tag, '--title', 'Breakdown: ' + b, '--notes', 'The Breakdown (casual explanations, not Scripture) in Verbum voice v1 — ' + b + '.'], capture_output=True)
        made.add(tag)
    t0 = time.time(); parts = []
    for s in re.split(r'(?<=[.!?])\s+', text.strip()):
        a, sr = k.create(s, voice=voice, speed=1.0, lang='en-us'); parts += [a, np.zeros(int(sr * .35), dtype=a.dtype)]
    wav = os.path.join(out, name[:-4] + '.wav'); path = os.path.join(out, name)
    sf.write(wav, np.concatenate(parts), sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-c:a', 'aac', '-b:a', '32k', '-movflags', '+faststart', path], check=True); os.remove(wav)
    for attempt in range(6):
        if subprocess.run(['gh', 'release', 'upload', tag, path] + (['--clobber'] if attempt else [])).returncode == 0: break
        time.sleep(10 * (attempt + 1))
    else: failed += 1; print('WARNING: could not upload', name, flush=True)
    print(name, f'{time.time() - t0:.0f}s', flush=True)
print('done; upload failures:', failed)
