// Quick look at a script without the voice: node pipeline/stills.mjs scripts/<id>.json <out-dir> [seconds-per-scene]
// Writes one JPEG at the middle and one near the end of every scene (scene timing is approximate:
// the real render times scenes by the voice-over).
import fs from 'node:fs'; import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const script = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = process.argv[3] || '/tmp/stills'; const per = Number(process.argv[4] || 5);
fs.mkdirSync(out, { recursive: true });
let t = 0.4; const scenes = script.scenes.map(s => { const start = t; t += Math.max(per, s.say.split(' ').length / 2.7); return { ...s, start, end: t }; });
const tpl = script.template ? path.join(here, 'templates', path.basename(String(script.template))) : path.join(here, 'template.html');
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('playwright-core')); }
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
const errors = []; p.on('pageerror', e => errors.push(String(e)));
await p.goto(pathToFileURL(tpl).href);
await p.evaluate(tl => window.setup(tl), { title: script.title, episode: script.episode || '', diagram: script.diagram || {}, links: script.links || [], data: script.data || {}, scenes, duration: t + 1.2 });
for (const [i, s] of scenes.entries()) for (const [tag, at] of [['a', (s.start + s.end) / 2], ['b', s.end - 0.2]]) {
  await p.evaluate(x => window.setTime(x), at); await p.screenshot({ path: path.join(out, `s${String(i).padStart(2, '0')}${tag}.jpg`), type: 'jpeg', quality: 70 });
}
await b.close();
console.log(JSON.stringify({ out, scenes: scenes.length, seconds: +t.toFixed(1), errors }));
if (errors.length) process.exit(1);
