// 호퍼의 밤 — 유튜브용 긴 영상 녹화 (설치 없이 Node 기본 기능과 크롬만 쓴다)
//   영상: node tools/rec/rec.mjs video <출력.mp4> [그림당 초=90] [숏 초=30] [초당 프레임=30] [시작 그림=0] [그림 수=20]
//   소리: node tools/rec/rec.mjs audio <출력.webm> [그림당 초=90] [숏 초=30] [그림 수=20]
// 앱을 ?rec 로 열어 프레임마다 화면을 한 장씩 받아 ffmpeg에 넘긴다. 앱 서버(python3 -m http.server 8767)가 떠 있어야 한다.
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [mode, out, a1, a2, a3, a4, a5] = process.argv.slice(2);
const SEC = +(a1 || 90), SHOT = +(a2 || 30);
const FPS = mode === 'video' ? +(a3 || 30) : 0, START = mode === 'video' ? +(a4 || 0) : 0, COUNT = mode === 'video' ? +(a5 || 20) : +(a3 || 20);
const PORT = +(process.env.PORT || 9333), W = 1920, H = 1080;
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const url = `http://localhost:8767/?rec&sec=${SEC}&shot=${SHOT}${mode === 'audio' ? '&audio' : ''}`;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const prof = mkdtempSync(join(tmpdir(), 'hopper-rec-'));
const chrome = spawn(CHROME, [`--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, '--headless=new', '--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist',
  '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--no-first-run', '--no-default-browser-check', '--disable-background-timer-throttling',
  '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
const cleanup = () => { try { chrome.kill('SIGKILL'); } catch (e) { } };
process.on('exit', cleanup); process.on('SIGINT', () => { cleanup(); process.exit(1); });

let targets;
for (let i = 0; i < 50; i++) { try { targets = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json(); if (targets.find(t => t.type === 'page')) break; } catch (e) { } await sleep(200); }
const page = targets.find(t => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, { once: true }));
let id = 0; const pend = new Map();
ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { const p = pend.get(m.id); pend.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } });
const cdp = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pend.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
const js = async (expr, awaitPromise = true) => { const r = await cdp('Runtime.evaluate', { expression: expr, awaitPromise, returnByValue: true }); if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 400)); return r.result.value; };

await cdp('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
await cdp('Page.navigate', { url });
// 앱과 그림 스무 점의 모델이 다 올 때까지 기다린다
for (let i = 0; i < 600; i++) { const ok = await js(`!!(window.__rec && window.__v && Object.values(window.__v.W.groups).every(g => { let n = 0; g.traverse(o => { if (o.isSkinnedMesh || (o.isMesh && o.name.startsWith('nh_'))) n++; }); return n > 0; }))`).catch(() => false); if (ok) break; await sleep(500); }
console.log('앱 준비 완료', await js(`[innerWidth, innerHeight, document.querySelector('#c').width, document.querySelector('#c').height]`));

if (mode === 'audio') {
  const total = SEC * COUNT;
  console.log(`소리 녹음: ${total}초 (실시간)`);
  for (let t = 0; t < total; t += 10) { await sleep(10000); console.log(`  ${Math.min(total, t + 30)} / ${total}초, 그림 ${await js('window.__rec.scene()')}`); }
  await js('window.__rec.stop()');
  for (let i = 0; i < 100; i++) { if (await js('!!window.__rec.audio')) break; await sleep(300); }
  const b64 = await js(`(async () => { const b = new Uint8Array(await window.__rec.audio.arrayBuffer()); let s = ''; for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000)); return btoa(s); })()`);
  writeFileSync(out, Buffer.from(b64, 'base64')); console.log('저장', out);
  cleanup(); process.exit(0);
}

// 영상: 시작 그림까지 건너뛰고(빠르게 진행), 프레임마다 한 장씩
const dt = 1 / FPS;
if (START > 0) { console.log(`그림 ${START}까지 건너뛰는 중`); await js(`(() => { for (let i = 0; i < ${Math.round(SEC * START * 10)}; i++) window.__rec.frame(0.1); })()`); }
const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(FPS), out], { stdio: ['pipe', 'inherit', 'inherit'] });
const frames = Math.round(SEC * COUNT * FPS), t0 = Date.now();
for (let f = 0; f < frames; f++) {
  const b64 = await js(`(() => { window.__rec.frame(${dt}); return document.querySelector('#c').toDataURL('image/jpeg', 0.94).slice(23); })()`);
  if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
  if (f % (FPS * 10) === 0) { const el = (Date.now() - t0) / 1000, eta = el / (f + 1) * (frames - f - 1); console.log(`  ${f} / ${frames} 프레임 (${(f / FPS).toFixed(0)}초), 그림 ${await js('window.__rec.scene()')}, 남은 시간 약 ${(eta / 60).toFixed(1)}분`); }
}
ff.stdin.end(); await new Promise(r => ff.on('close', r));
console.log('저장', out, `${((Date.now() - t0) / 60000).toFixed(1)}분 걸림`);
cleanup(); process.exit(0);
