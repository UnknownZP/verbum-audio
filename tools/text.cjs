#!/usr/bin/env node
/* Fetch the World English Bible (Catholic) chapters from ebible.org/eng-web-c — the same pages the Verbum app shows —
   and extract each verse with the app's own parser. Usage: node tools/text.cjs OUT.json BOOK|BOOK:CH [...] */
const fs = require('fs'), { JSDOM } = require('jsdom');
const { window } = new JSDOM('');
const src = fs.readFileSync(__dirname + '/r5parse.js', 'utf8').replace('module.exports = r5parse;', 'return r5parse;');
const r5parse = new Function('document', 'DOMParser', 'Range', src)(window.document, window.DOMParser, window.Range);
const books = require('./books.json');
(async () => {
  const [out, ...codes] = process.argv.slice(2); const res = {}; let failed = 0;
  const items = codes.flatMap(x => { if (x.includes(':')) return [x]; const b = books.find(y => y.code === x); if (!b) throw Error('Unknown book ' + x); return Array.from({ length: b.chapters }, (_, i) => x + ':' + (i + 1)) });
  for (const item of items) {
    const [code, cs] = item.split(':'), c = +cs, b = books.find(x => x.code === code); if (!b) throw Error('Unknown book ' + code);
    for (let tries = 0; ; tries++) {
      try {
        const r = await fetch('https://ebible.org/eng-web-c/' + code + String(c).padStart(code === 'PSA' ? 3 : 2, '0') + '.htm', { signal: AbortSignal.timeout(30000) });
        if (!r.ok) throw Error('HTTP ' + r.status);
        res[item] = { book: b.name, rows: r5parse(await r.text()) }; break;
      } catch (e) { if (tries >= 4) { console.error('FAILED', code, c, e.message); failed++; break } await new Promise(s => setTimeout(s, 3000 * (tries + 1))) }
    }
    await new Promise(s => setTimeout(s, 250));   // be gentle with ebible.org
  }
  fs.writeFileSync(out, JSON.stringify(res)); console.log('chapters', Object.keys(res).length, 'failed', failed);
  if (failed) process.exitCode = 1;
})();
