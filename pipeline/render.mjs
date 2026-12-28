// Call Path Notes renderer: script JSON -> vertical 1080x1920 MP4 with voice-over and burned-in captions.
// Usage: node pipeline/render.mjs scripts/001-loop.json   (output: videos/<id>.mp4)
import { execFileSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url)); const root = path.dirname(here);
const scriptPath = path.resolve(process.argv[2]); const script = JSON.parse(fs.readFileSync(scriptPath, 'utf8'));
const FPS = script.fps || 30, GAP = 0.35, TAIL = 1.2;
const work = fs.mkdtempSync(path.join(os.tmpdir(), 'cpn-')); const frames = path.join(work, 'f'); fs.mkdirSync(frames);
const py = process.env.CPN_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
// "voice": false in the script: no narrator, the sound effects carry the video (`say` then only times and describes the scene).
const spoken = script.voice !== false;
if (spoken) execFileSync(py, [path.join(here, 'tts.py'), scriptPath, work], { stdio: 'inherit' });
const voice = spoken ? JSON.parse(fs.readFileSync(path.join(work, 'voice.json'), 'utf8')) : { voice: 'none', durations: script.scenes.map(() => 1) };
let t = 0.4; const scenes = script.scenes.map((s, i) => { const start = s.at ?? t; t = start + voice.durations[i] + GAP; return { ...s, start, end: t, audioAt: start }; });
const duration = script.seconds || t + TAIL; scenes[scenes.length - 1].end = duration;
let chromium, launch = {};
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('playwright-core')); launch = { channel: 'msedge' }; }
// A one-off video may bring its own animation page: pipeline/templates/<name>.html (same setup/setTime contract).
const tpl = script.template ? path.join(here, 'templates', path.basename(String(script.template))) : path.join(here, 'template.html');
if (!fs.existsSync(tpl)) throw new Error(`template not found: ${tpl}`);
const n = Math.ceil(duration * FPS);
// CPN_JOBS=4 films with several browsers at once, for templates whose setTime() can jump to any instant.
const jobs = Math.max(1, Number(process.env.CPN_JOBS || 1)); let own;
await Promise.all(Array.from({ length: jobs }, async (_, job) => {
  // "webgl": true turns on the software 3D renderer, for templates built on three.js.
  const browser = await chromium.launch(script.webgl ? { ...launch, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] } : launch);
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(tpl).href);
  await page.evaluate(tl => window.setup(tl), { title: script.title, episode: script.episode || "", diagram: script.diagram || {}, links: script.links || [], data: script.data || {}, scenes, duration });
  // "follow": "text" adds the subscribe badge of kit.js over the last seconds ("followAt": earlier start, "followY": other height).
  if (script.follow) await page.evaluate(([text, end, from, y]) => { if (!window.follow) throw new Error('"follow" needs a page built on kit.js'); const draw = window.setTime; window.setTime = t => { draw(t); window.follow(t, text, end, from ?? undefined, y ?? undefined); }; }, [script.follow, duration, script.followAt ?? null, script.followY ?? null]);
  // A template that draws on a canvas exposes frame() (JPEG data URL), much faster than a screenshot; sounds() lists timed effects.
  const mine = await page.evaluate(() => ({ frame: !!window.frame, sounds: window.sounds ? window.sounds() : null })); if (!job) own = mine;
  for (let i = Math.floor(n * job / jobs); i < Math.floor(n * (job + 1) / jobs); i++) { const file = path.join(frames, `${String(i).padStart(5, '0')}.jpg`);
    if (mine.frame) { const url = await page.evaluate(x => { window.setTime(x); return window.frame(); }, i / FPS); fs.writeFileSync(file, Buffer.from(url.slice(url.indexOf(',') + 1), 'base64')); continue; }
    await page.evaluate(x => window.setTime(x), i / FPS); await page.screenshot({ path: file, type: 'jpeg', quality: 92 }); }
  await browser.close();
}));
const ins = [], fl = [];
if (spoken) scenes.forEach((s, i) => { ins.push('-i', path.join(work, `s${String(i).padStart(2, '0')}.wav`)); const ms = Math.round(s.audioAt * 1000); fl.push(`[${i + 1}]adelay=${ms}|${ms}[a${i}]`); });
const labels = spoken ? scenes.map((_, i) => `[a${i}]`) : [];
if (!spoken && !own.sounds) throw new Error('a video without a voice needs a template with sounds()');
if (own.sounds) { const list = path.join(work, 'sounds.json'), wav = path.join(work, 'sfx.wav'); fs.writeFileSync(list, JSON.stringify(own.sounds)); execFileSync(py, [path.join(here, 'sfx.py'), list, String(duration), wav], { stdio: 'inherit' });
  if (spoken) scenes.forEach((_, i) => { fl[i] = fl[i].replace(/\[a\d+\]$/, `,aresample=48000,pan=stereo|c0=c0|c1=c0[a${i}]`); }); ins.push('-i', wav);
  if (!spoken) labels.push('[1]'); else {
  // The effects step back while someone speaks, so the voice is always understood.
  fl.push(`${labels.join('')}amix=inputs=${labels.length}:normalize=0,apad=whole_dur=${duration.toFixed(3)},asplit=2[vo][key]`, `[${scenes.length + 1}][key]sidechaincompress=threshold=0.015:ratio=9:attack=15:release=280[fx]`); labels.splice(0, labels.length, '[vo]', '[fx]'); } }
const mix = fl.map(f => f + ';').join('') + labels.join('') + `amix=inputs=${labels.length}:normalize=0,${own.sounds ? 'alimiter=limit=0.9:level=0,' : ''}apad=whole_dur=${duration.toFixed(3)}[o]`;
const out = path.join(root, 'videos', `${script.id}.mp4`); fs.mkdirSync(path.dirname(out), { recursive: true });
// Peak rate capped at 6 Mbit/s with a key frame every 2 seconds: scenes full of small moving parts went over 10 Mbit/s.
execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(frames, '%05d.jpg'), ...ins, '-filter_complex', mix, '-map', '0:v', '-map', '[o]',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-maxrate', '6M', '-bufsize', '6M', '-g', String(FPS * 2), '-c:a', 'aac', '-b:a', '128k', '-t', duration.toFixed(3), '-movflags', '+faststart', out], { stdio: 'inherit' });
fs.rmSync(work, { recursive: true, force: true });
console.log(JSON.stringify({ out, seconds: +duration.toFixed(1), frames: n, voice: voice.voice }));
