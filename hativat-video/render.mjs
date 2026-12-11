import { chromium } from '/opt/node-tools/node_modules/playwright/index.mjs';
import { spawn } from 'child_process';
import fs from 'fs';
const DIR = new URL('.', import.meta.url).pathname;
const args = process.argv.slice(2), FPS = 30;
const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', e => console.log('PAGEERR', e.message));
await p.goto('file://' + DIR + (process.env.STAGE || 'stage.html'));
await p.evaluate(() => window.ready);
const timing = await p.evaluate(() => window.TIMING);
fs.writeFileSync(DIR + 'timing.json', JSON.stringify(timing, null, 1));
const cdp = await p.context().newCDPSession(p);
const shot = async () => Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92 })).data, 'base64');
if (args[0] === 'stills') {
  fs.mkdirSync(DIR + 'stills', { recursive: true });
  for (const t of args.slice(1).map(Number)) { await p.evaluate(t => render(t), t); fs.writeFileSync(DIR + `stills/${t}.jpg`, await shot()); }
  console.log('total', timing.total.toFixed(1));
} else {
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', DIR + 'video_noaudio.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
  const N = Math.ceil(timing.total * FPS);
  for (let i = 0; i < N; i++) { await p.evaluate(t => render(t), i / FPS); const buf = await shot(); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 300 === 0) console.log('frame', i, N); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
}
await b.close();
