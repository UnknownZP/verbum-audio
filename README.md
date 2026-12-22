# Verbum Bible audio

Audio of the whole 73-book Catholic Bible for the [Verbum](https://verbum-catholic.vercel.app) app.

- **Text:** World English Bible, Catholic edition ([ebible.org/eng-web-c](https://ebible.org/eng-web-c/)), public domain. Each verse is extracted with the same parser the app uses, so the audio reads exactly what is on screen.
- **Voice:** "Verbum voice v1", an even blend of the `am_michael` and `am_liam` voices of [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0), speed 0.95. No person's voice was cloned.
- **Files:** `audio/BOOK-CH.m4a` (AAC, mono, 32 kbps) and `audio/BOOK-CH.json` (start time of every verse, for highlighting). `manifest.json` lists every recorded chapter.
- **The Breakdown:** `bd/BOOK-CH-FROM-ID.m4a`, casual passage explanations written in the Verbum app (not Scripture), recorded by *Record the Breakdown* every 3 hours.
- **Build:** Actions → *Record Bible audio* → Run (optionally list books). It works in Bible order (Genesis first) and also runs every 3 hours until everything is recorded; *Publish audio site* runs every hour. Each book is stored in release `v1-BOOK`; finished chapters are skipped, so re-runs resume. *Publish audio site* puts everything on GitHub Pages.

The recordings may be used freely.
