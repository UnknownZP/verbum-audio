#!/usr/bin/env python3
"""Verbum voice — render chapters with Verbum's own voice (Kokoro-82M, Apache-2.0: 50% am_michael + 50% am_liam).
Usage: python3 tools/render.py TEXT.json OUTDIR [BOOK:CH ...]
  TEXT.json comes from tools/text.cjs. Writes OUTDIR/BOOK-CH.m4a (AAC mono 32 kbps) and OUTDIR/BOOK-CH.json
  (verse start times in seconds, for verse highlighting). Chapters already rendered are skipped, so it can resume."""
import json, os, re, subprocess, sys, time
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get('KOKORO_MODEL', 'kokoro-v1.0.onnx'); VOICES = os.environ.get('KOKORO_VOICES', 'voices-v1.0.bin')
VOICE_ID = 'verbum-1'   # bump if the voice recipe changes, so old and new audio never mix
SPEED, GAP, TITLE_GAP = 0.95, 0.45, 0.9
NUM = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = {2: 'twenty', 3: 'thirty', 4: 'forty', 5: 'fifty', 6: 'sixty', 7: 'seventy', 8: 'eighty', 9: 'ninety'}
def words(n):
    if n < 20: return NUM[n]
    if n < 100: return TENS[n // 10] + ('-' + NUM[n % 10] if n % 10 else '')
    return NUM[n // 100] + ' hundred' + (' ' + words(n % 100) if n % 100 else '')
def spoken_book(name):  # "1 Samuel" -> "First Samuel"
    return re.sub(r'^([123]) ', lambda m: ['First ', 'Second ', 'Third '][int(m.group(1)) - 1], name)
def clean(t):
    t = re.sub(r'[\u2020\u2021\u00a7*]', '', t)            # stray footnote marks
    return re.sub(r'\s+', ' ', t).strip()

def main():
    text_path, out = sys.argv[1], sys.argv[2]
    text = json.load(open(text_path)); keys = sys.argv[3:] or list(text)
    os.makedirs(out, exist_ok=True)
    k = Kokoro(MODEL, VOICES); failed = []
    voice = k.get_voice_style('am_michael') * 0.5 + k.get_voice_style('am_liam') * 0.5
    for key in keys:
        b, c = key.split(':'); base = os.path.join(out, f'{b}-{c}')
        if os.path.exists(base + '.m4a') and os.path.exists(base + '.json'): continue
        had = [f for f in (base + '.m4a', base + '.json') if os.path.exists(f)]   # already in the release (half-finished upload)
        ch = text[key]; t0 = time.time(); parts = []; starts = []; pos = 0.0; sr = 24000
        title = f"{spoken_book(ch['book'])}, chapter {words(int(c))}."
        for i, (n, verse) in enumerate([['0', title]] + ch['rows']):
            a, sr = k.create(clean(verse), voice=voice, speed=SPEED, lang='en-us')
            if i: starts.append([n, round(pos, 2)])
            gap = np.zeros(int(sr * (TITLE_GAP if i == 0 else GAP)), dtype=a.dtype)
            parts += [a, gap]; pos += (len(a) + len(gap)) / sr
        wav = base + '.wav'; sf.write(wav, np.concatenate(parts), sr)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-c:a', 'aac', '-b:a', '32k', '-movflags', '+faststart', base + '.m4a'], check=True)
        os.remove(wav)
        json.dump({'v': VOICE_ID, 'dur': round(pos, 2), 'verses': starts}, open(base + '.json', 'w'), separators=(',', ':'))
        if os.environ.get('UPLOAD_TAG'):   # save each chapter as soon as it is done, so a timeout loses nothing
            for attempt in range(6):    # GitHub sometimes answers "release not found" or rate-limits for a moment
                if subprocess.run(['gh', 'release', 'upload', os.environ['UPLOAD_TAG']] + [f for f in (base + '.m4a', base + '.json') if f not in had] + (['--clobber'] if attempt else [])).returncode == 0: break
                time.sleep(10 * (attempt + 1))
            else:
                print('WARNING: could not upload', key, '- it will be recorded again next run', flush=True); failed.append(key)
        print(key, f'{pos:.0f}s audio in {time.time() - t0:.0f}s', flush=True)
    if failed: print('not uploaded:', ' '.join(failed), flush=True)

if __name__ == '__main__': main()
