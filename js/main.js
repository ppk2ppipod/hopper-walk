import * as THREE from 'three';
import { buildWorld, U, terrainH, riverX, isStreet, isSunflower, isWheat, S } from './world.js';
import { makeSky, makeSkyStrokes } from './sky.js';
import { makePost } from './post.js';
import { makeHuman } from './human.js';
import { NPCs, lerpAng, angDiff } from './npc.js';
import { Sound } from './audio.js';

const $ = s => document.querySelector(s);
// TV 모드: 주소에 ?tv 를 붙이거나 스마트TV 브라우저로 접속하면 켜진다 (?tv=0 으로 끄기)
const _q = new URLSearchParams(location.search);
const TV = _q.has('tv') ? _q.get('tv') !== '0' : /Web0S|webOS|SMART-TV|SmartTV|Tizen|NetCast|BRAVIA|AFT[A-Z]/i.test(navigator.userAgent);
// 녹화 모드 (?rec): 유튜브용 긴 영상을 만들 때 쓴다. 그림마다 REC_SEC초, 그 안에서 REC_SHOT초마다 다른 숏으로 천천히 넘어간다.
//   ?rec          → 화면을 프레임 단위로 진행한다 (window.__rec.frame(dt) 한 번에 한 장). 소리는 내지 않는다.
//   ?rec&audio    → 실시간으로 돌며 소리만 녹음한다 (window.__rec.audio: 녹음이 끝나면 Blob).
const REC = _q.has('rec'), REC_AUDIO = REC && _q.has('audio'), REC_SEC = +(_q.get('sec') || 90), REC_SHOT = +(_q.get('shot') || 30);
const ui = {
  start: $('#start'), startMsg: $('#startMsg'), place: $('#place'), placeName: $('#placeName'), placeSub: $('#placeSub'),
  prompt: $('#prompt'), dialog: $('#dialog'), dName: $('#dName'), dText: $('#dText'), help: $('#help'),
  bag: $('#bag'), toast: $('#toast'), paint: $('#painting'), paintImg: $('#paintImg'), paintTitle: $('#paintTitle'),
  scenes: $('#scenes'), asmrSw: $('#asmrSwitch'), fsSw: $('#fsSwitch'), sbName: $('#sbName'),
};

// ---------- 렌더러 ----------
const canvas = $('#c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: REC });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;   // 수채화: 그림자 가장자리가 물에 번진 듯 부드럽다
const QUALITY = [{ name: 'Low', pr: 0.8, shadow: false }, { name: 'Medium', pr: 1.25, shadow: true }, { name: 'High', pr: 2, shadow: true }];
let qi = 1;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, 1, 0.1, 900);
scene.fog = new THREE.Fog(0x0b1416, 120, 900);
if (TV) renderer.shadowMap.enabled = false;
const rt = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType });
rt.depthTexture = new THREE.DepthTexture(1, 1);
const rtOld = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType });   // 전환용: 이전 그림 한 장
const post = makePost({ lite: TV });
post.mat.uniforms.tColor.value = rt.texture; post.mat.uniforms.tDepth.value = rt.depthTexture; post.mat.uniforms.tOld.value = rtOld.texture;
let paintT = 1, lastPaintMode = -1, scanOn = false;
let gradeFrom = [1, 0.96, 0.98, 0.010, 0.014, 0.016], gradeTo = gradeFrom.slice(), gradeNow = gradeFrom.slice();
// 가로 고정이 안 되는 기기(아이폰 등): '전체화면·가로' 스위치가 켜져 있고 화면이 세로면, 화면 전체를 90도 돌려 가로로 그린다
let fsWanted = false;
// 실제로 보이는 화면 크기. 아이폰은 홈 화면 앱(전체화면)에서 innerHeight가 실제 화면보다 작게 나올 때가 있어
// 그대로 쓰면 돌려 그린 화면 아래에 빈 띠가 남는다 → 화면을 꽉 채운 기준 상자와 기기 화면 크기로 바로잡는다.
const vpProbe = document.createElement('div');
vpProbe.style.cssText = 'position:fixed;left:0;top:0;width:100%;height:100%;visibility:hidden;pointer-events:none;z-index:-1';
document.documentElement.appendChild(vpProbe);
let vpW = innerWidth, vpH = innerHeight;
function vpSize() {
  const r = vpProbe.getBoundingClientRect();
  let w = Math.max(r.width, innerWidth, document.documentElement.clientWidth), h = Math.max(r.height, innerHeight, document.documentElement.clientHeight);
  if (navigator.standalone && window.screen) {                 // 홈 화면 앱: 상태 표시줄 아래까지 화면 전체가 앱의 것
    const sl = Math.max(screen.width, screen.height), ss = Math.min(screen.width, screen.height);
    if (h >= w) { h = Math.max(h, sl); w = Math.max(w, ss); } else { w = Math.max(w, sl); h = Math.max(h, ss); }
  }
  vpW = Math.round(w); vpH = Math.round(h);
}
function updateRot() {
  vpSize();
  const want = fsWanted && vpH > vpW, b = document.body;
  b.classList.toggle('rot', want);
  b.style.width = want ? vpH + 'px' : ''; b.style.height = want ? vpW + 'px' : '';
}
function resize() {
  // TV: 내부 해상도를 가로 약 960픽셀로 고정해 부담을 줄인다
  updateRot();
  const pr = TV ? Math.min(1, 960 / vpW) : Math.min(window.devicePixelRatio, QUALITY[qi].pr);
  const rot = document.body.classList.contains('rot'), vw = rot ? vpH : vpW, vh = rot ? vpW : vpH;
  renderer.setPixelRatio(pr); renderer.setSize(vw, vh, false);
  const w = Math.floor(vw * pr), h = Math.floor(vh * pr);
  rt.setSize(w, h); rtOld.setSize(w, h); post.mat.uniforms.uRes.value.set(w, h);
  post.mat.uniforms.uStroke.value = 0.034; post.mat.uniforms.uKuwa.value = 1.25 * pr;
  post.mat.uniforms.uPr.value = pr;
  camera.aspect = vw / vh; camera.updateProjectionMatrix();
}
// 캔버스 재질 강도 (B 키)
const CANVAS = [['Off', 0], ['Light', 0.5], ['Medium', 1], ['Strong', 1.5]];
let ci = 1;
addEventListener('resize', resize);
if (window.visualViewport) visualViewport.addEventListener('resize', () => resize());
// 아이폰은 화면 크기가 바뀌어도 알려 주지 않을 때가 있어, 가끔 직접 재 보고 달라졌으면 다시 맞춘다
setInterval(() => { const w = vpW, h = vpH; vpSize(); if (w !== vpW || h !== vpH) resize(); }, 700);

// ---------- 빛 ----------
const hemi = new THREE.HemisphereLight(0x9fb4e8, 0x6a5a30, 1.2); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff0d0, 2.6); sun.castShadow = !TV;
sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 320 });
sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.04;
scene.add(sun, sun.target);
const lampPool = [0, 1, 2].map(k => { const l = new THREE.PointLight(0xffffff, 0, 10, 1.3); if (k === 0 && !TV) { l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.008; l.shadow.normalBias = 0.09; l.shadow.radius = 4; l.shadow.camera.near = 0.2; } scene.add(l); return l; });
const LAMP_K = 0.7;   // 실내 등불의 전체 세기
const sky = makeSky(); scene.add(sky.mesh);
post.mat.uniforms.uCanvas.value = 0.5;
const skyStrokes = TV ? makeSkyStrokes(sky.mat.uniforms, 7000, 1.6) : makeSkyStrokes(sky.mat.uniforms, 20000); scene.add(skyStrokes);

// ---------- 그림별 스테이지 ----------
// 각 스테이지 = 원작 한 점. spawn/face: 원작 구도에 가까운 시작점, bound: 걸어 다닐 수 있는 범위, show: 켜는 무대, tour: 자동 감상 동선
const rectBound = (x0, x1, z0, z1) => p => { const x = Math.max(x0, Math.min(x1, p.x)), z = Math.max(z0, Math.min(z1, p.z)); const c = x !== p.x || z !== p.z; p.x = x; p.z = z; return c; };
const circle = (cx, cz, r) => p => { const dx = p.x - cx, dz = p.z - cz, d = Math.hypot(dx, dz); if (d > r) { p.x = cx + dx / d * r; p.z = cz + dz / d * r; return true; } return false; };
// 그림 한 점 = 무대 하나. 좌표는 그 무대의 원점 기준 (+z가 보는 사람 쪽)
const at = (i, x, z) => [S[i].x + x, S[i].z + z], L3 = (i, x, y, z) => [S[i].x + x, y, S[i].z + z];
const NIGHTSKY = { dusk: 0, night: 1, sun: [0.3, 0.8, 0.4] };
const SC = (i, name, sub, o) => ({
  name, sub, show: ['s' + i], hour: o.sky.night > 0.6 ? 0 : 12, fog: o.fog || [120, 900], pitch: 0, dist: o.dist || 4.5, ...o,
  spawn: at(i, o.tour[0][0], o.tour[0][1]), face: at(i, o.tour[0][2], o.tour[0][4]), bound: rectBound(S[i].x + o.b[0], S[i].x + o.b[1], S[i].z + o.b[2], S[i].z + o.b[3]),
  tour: o.tour.map(t => ({ p: at(i, t[0], t[1]), look: L3(i, t[2], t[3], t[4]), h: t[5] ?? 1.6, fov: t[6] ?? 52, wait: 10 })),
});
const SCENES = [
  SC(0, 'Nighthawks', 'Edward Hopper · 1942', { sky: NIGHTSKY, amb: 'diner', b: [-14, 20, 3.6, 15], baked: true, oil: { sat: 1.0, gain: 1.12, lift: [0.004, 0.008, 0.008] }, move: { travel: 2.6, look: 0.75 }, tour: [[3.12, 11.29, -1.76, 2.08, 0.32, 1.62, 30.5], [1.2, 6.8, 0.0, 1.5, -3.8, 1.62, 32], [3.4, 3.9, 0.2, 1.45, -4.8, 1.58, 34], [-4.6, 5.2, -1.2, 1.45, -2.0, 1.6, 36]] }),
  SC(1, 'Automat', 'Edward Hopper · 1927', { sky: NIGHTSKY, amb: 'cafe', b: [-2.5, 4.5, -2.4, 3.2], baked: true, oil: { sat: 1.0, gain: 1.06, lift: [0.006, 0.006, 0.004] }, move: { travel: 0.8, look: 0.7 }, tour: [[-0.3, 1.5, 0.75, 1.2, -1.6, 1.22, 44], [0.3, 0.7, 0.35, 1.1, -1.75, 1.2, 30], [-1.6, 1.8, 0.6, 1.5, -2.2, 1.4, 46], [1.6, 1.2, 0.0, 1.3, -2.0, 1.3, 44]] }),
  SC(2, 'Night Windows', 'Edward Hopper · 1928', { sky: NIGHTSKY, amb: 'nightcity', b: [-14, 14, 1, 12], baked: true, oil: { sat: 1.0, gain: 1.12, lift: [0.006, 0.008, 0.01] }, move: { travel: 1.2, look: 0.7 }, tour: [[0.5, 5.6, 0, 5.2, -0.6, 7.6, 42], [1.0, 4.0, 0.1, 5.0, -1.0, 6.6, 34], [-1.2, 5.2, -1.4, 5.4, -0.6, 7.2, 38], [2.2, 5.4, 1.4, 5.2, -0.8, 7.4, 40]] }),
  SC(3, 'New York Movie', 'Edward Hopper · 1939', { sky: NIGHTSKY, amb: 'theatre', b: [-9.5, 4, -4.6, 4.6], baked: true, oil: { sat: 1.0, gain: 1.2, lift: [0.01, 0.006, 0.006] }, move: { travel: 1.2, look: 0.7 }, tour: [[0.5, 3.9, -0.4, 2.2, -6, 1.6, 56], [2.4, 0.6, 3.95, 1.45, -2.2, 1.5, 36], [-0.8, 3.2, -8, 2.6, -12, 1.6, 50], [1.6, 2.6, 2.3, 1.8, -7, 1.6, 46]] }),
  SC(4, 'Drug Store', 'Edward Hopper · 1927', { sky: NIGHTSKY, amb: 'nightcity', b: [-14, 13, -1.3, 14], baked: true, oil: { sat: 1.0, gain: 1.1, lift: [0.004, 0.008, 0.01] }, move: { travel: 2.0, look: 0.7 }, tour: [[0.8, 11, 1.0, 2.7, -2, 1.7, 38], [-0.2, 5.0, -0.2, 2.4, -2.6, 1.7, 34], [-6, 8, -2, 2.6, -2, 1.7, 44], [7, 8, 3.5, 2.6, -3, 1.7, 44]] }),
  SC(5, 'Office at Night', 'Edward Hopper · 1940', { sky: NIGHTSKY, amb: 'office', b: [-3, 3, -2.6, 4.2], baked: true, oil: { sat: 1.0, gain: 1.02, lift: [0.006, 0.006, 0.004] }, move: { travel: 1.0, look: 0.7 }, tour: [[0.7, 2.5, 0.3, 0.8, -1.8, 3.4, 50], [0.4, 0.6, -0.4, 1.0, -2.4, 2.6, 40], [2.2, 2.8, 0.4, 0.9, -1.8, 3.2, 44], [-1.6, 3.4, 0.6, 0.9, -1.6, 3.4, 50]] }),
  SC(6, 'Hotel Room', 'Edward Hopper · 1931', { sky: NIGHTSKY, amb: 'room', b: [-2, 2.4, -0.5, 2.6], baked: true, oil: { sat: 1.0, gain: 1.04, lift: [0.006, 0.006, 0.004] }, move: { travel: 0.8, look: 0.7 }, tour: [[-0.75, 1.55, -0.05, 0.8, -1.1, 1.3, 46], [0.4, 0.4, -0.15, 0.8, -1.0, 1.15, 38], [-1.6, 1.2, 0.4, 0.9, -1.4, 1.4, 50], [1.4, 1.8, -0.4, 0.9, -1.4, 1.4, 46]] }),
  SC(7, 'Night Shadows', 'Edward Hopper · 1921', { sky: { dusk: 0, night: 1, sun: [-0.78, 0.42, 0.46], key: 2.4, keyColor: '#f0f0dc' }, amb: 'nightcity', b: [-6, 8, -2, 18], baked: true, oil: { sat: 0.6, gain: 1.12, lift: [0.004, 0.008, 0.01] }, move: { travel: 1.6, look: 0.7 }, tour: [[-2, 17, 2.4, 0.6, -1.6, 16, 46], [0, 14, 2.6, 0.4, 2.0, 12, 42], [-5, 15, 3.5, 1.0, -2.0, 14, 46], [3, 16, 1.0, 0.4, 0.0, 15, 44]] }),
  SC(8, 'Railroad Sunset', 'Edward Hopper · 1929', { sky: { dusk: 1, night: 0.5, sun: [0, 0.01, -1], band: 1 }, amb: 'railroad', b: [-30, 30, 3, 20], baked: true, oil: { sat: 1.0, gain: 1.15, lift: [0.01, 0.006, 0.004] }, move: { travel: 3.0, look: 0.7 }, tour: [[3, 11, -6, 4.5, -5, 1.7, 52], [-3, 8, -9, 4.5, -5, 1.7, 46], [-14, 9, -9, 4, -5, 1.7, 50], [10, 8, -2, 4, -6, 1.7, 52]] }),
  SC(9, 'Gas', 'Edward Hopper · 1940', { sky: { dusk: 0.8, night: 0.58, sun: [-0.6, 0.02, -0.8], band: 0.35 }, amb: 'country', b: [-13, 13, 1.5, 14], baked: true, oil: { sat: 1.0, gain: 1.06, lift: [0.006, 0.006, 0.006] }, move: { travel: 1.8, look: 0.7 }, tour: [[-2.4, 10.5, 2.6, 1.8, -1.0, 1.6, 46], [-1.6, 5.2, 0.4, 1.3, 0.6, 1.5, 38], [-6.5, 7.0, 3.0, 2.0, -1.0, 1.6, 46], [3.0, 8.5, 4.6, 3.2, -2.0, 1.7, 46]] }),
  SC(10, 'Manhattan Bridge Loop', 'Edward Hopper · 1928', { sky: { dusk: 0.12, night: 0, sun: [0.35, 0.76, 0.55] }, amb: 'cityday', b: [-40, 40, -3.4, 22], baked: true, oil: { sat: 0.95, gain: 1.0, lift: [0.006, 0.006, 0.006] }, move: { travel: 2.6, look: 0.7 }, tour: [[0, 20, 2.0, 4.4, -6, 1.6, 46], [-10, 12, -14, 2.0, -2, 1.6, 40], [4, 14, -4, 6, -8, 1.6, 46], [10, 16, 6, 4.5, -6, 1.6, 44]] }),
  SC(11, 'The City', 'Edward Hopper · 1927', { sky: { dusk: 0.08, night: 0, sun: [-0.45, 0.74, 0.5] }, amb: 'cityday', spawnY: 24, b: [-11.4, 11.4, 34.6, 41.4], baked: true, oil: { sat: 0.95, gain: 1.0, lift: [0.006, 0.006, 0.006] }, move: { travel: 2.6, look: 0.7 }, tour: [[-10, 36, 1, 5, -4, 2, 50], [-6, 35, -20, 2, -6, 2, 44], [4, 36, 0, 12, -4, 2, 40], [8, 37, -30, 8, -36, 2, 50]] }),
  SC(12, 'New York Corner (Corner Saloon)', 'Edward Hopper · 1913', { sky: { dusk: 0.1, night: 0, sun: [0.55, 0.55, 0.62] }, amb: 'cityday', b: [-20, 20, 3.4, 16], baked: true, oil: { sat: 0.95, gain: 1.0, lift: [0.006, 0.006, 0.006] }, move: { travel: 2.6, look: 0.7 }, tour: [[17, 13, 4, 4.2, -2, 1.7, 52], [8, 8, -1, 1.6, 0.5, 1.7, 44], [-6, 9, 1, 2.6, -2.5, 1.7, 50], [14, 6, 4, 3.8, -6, 1.7, 50]] }),
  SC(13, 'Room in New York', 'Edward Hopper · 1932', { sky: NIGHTSKY, amb: 'nightroom', b: [-12, 12, 0.9, 10], baked: true, oil: { sat: 1.0, gain: 1.08, lift: [0.004, 0.006, 0.008] }, move: { travel: 0.8, look: 0.7 }, tour: [[-0.3, 2.7, 0.3, 2.15, -1.8, 2.35, 50], [-1.4, 1.2, -1.3, 2.0, -1.6, 2.3, 36], [1.3, 1.4, 1.6, 2.0, -1.8, 2.3, 36], [0.4, 4.4, 0.2, 2.4, -2.0, 2.5, 42]] }),
  SC(14, 'Cape Cod Evening', 'Edward Hopper · 1939', { sky: { dusk: 0.5, night: 0.16, sun: [0.82, 0.45, 0.3], band: 0.08 }, amb: 'country', b: [-20, 16, 0.4, 16], baked: true, oil: { sat: 1.0, gain: 1.04, lift: [0.006, 0.006, 0.004] }, move: { travel: 1.8, look: 0.7 }, tour: [[1.4, 10.5, 3.0, 1.7, -1.0, 1.6, 40], [2.6, 5.5, 3.4, 1.0, -1.2, 1.5, 34], [-3, 8, 0.2, 0.9, 1.5, 1.6, 40], [6, 9, 2.0, 1.6, -0.8, 1.7, 42]] }),
  SC(15, 'Night on the El Train', 'Edward Hopper · 1918', { sky: NIGHTSKY, amb: 'eltrain', b: [-0.8, 0.8, -9.4, 3.4], baked: true, oil: { sat: 1.0, gain: 1.08, lift: [0.006, 0.006, 0.004] }, move: { travel: 1.2, look: 0.7 }, tour: [[0.9, -1.0, -1.1, 1.05, -5.3, 1.55, 50], [0.4, -3.4, -1.1, 1.1, -5.3, 1.3, 42], [0.3, -8.4, -1.1, 1.0, -5.2, 1.5, 46], [0.6, 2.6, -0.4, 1.4, -9.0, 1.6, 52]] }),
  SC(16, 'Early Sunday Morning', 'Edward Hopper · 1930', { sky: { dusk: 0.3, night: 0, sun: [0.9, 0.17, 0.42] }, amb: 'morning', b: [-50, 50, -2.4, 18], baked: true, oil: { sat: 1.0, gain: 1.02, lift: [0.006, 0.006, 0.006] }, move: { travel: 3.0, look: 0.7 }, tour: [[1.5, 11, 1.5, 4.4, -3, 2.2, 46], [-8, 8, -6, 1.6, -1, 1.7, 44], [12, 10, 2, 3.4, -3, 1.7, 50], [-20, 12, -6, 4.2, -3, 1.8, 48]] }),
  SC(17, 'Hotel Lobby', 'Edward Hopper · 1943', { sky: NIGHTSKY, amb: 'lobby', b: [-4.4, 5.4, -5.6, 4.6], baked: true, oil: { sat: 1.0, gain: 1.03, lift: [0.006, 0.006, 0.004] }, move: { travel: 1.4, look: 0.7 }, tour: [[4.4, 5.0, -1.2, 1.0, -3.0, 2.0, 54], [0.4, 0.6, -2.6, 1.1, -3.0, 1.5, 40], [2.6, 4.2, 3.6, 0.8, 2.4, 1.6, 44], [-1.2, 3.6, 2.0, 1.8, -4.6, 1.7, 50]] }),
  SC(18, 'Summer Evening', 'Edward Hopper · 1947', { sky: NIGHTSKY, amb: 'country', b: [-12, 12, 1.3, 14], baked: true, oil: { sat: 1.0, gain: 1.05, lift: [0.004, 0.006, 0.008] }, move: { travel: 1.6, look: 0.7 }, tour: [[3.2, 4.6, 4.1, 1.45, -1.6, 1.8, 44], [1.5, 6.5, 3.6, 1.6, -1.4, 1.9, 46], [5.0, 3.6, 3.0, 1.5, -2.4, 1.7, 40], [-2.5, 5, 3.4, 1.6, -1.8, 1.8, 48]] }),
  SC(19, 'House at Dusk', 'Edward Hopper · 1935', { sky: { dusk: 0.85, night: 0.42, sun: [-0.3, 0.01, -1], band: 0.3 }, amb: 'duskcity', spawnY: 11, b: [-9.4, 5.4, 16.6, 21.4], baked: true, oil: { sat: 1.0, gain: 1.08, lift: [0.006, 0.008, 0.012] }, move: { travel: 2.4, look: 0.7 }, tour: [[-2, 19, -4, 13.5, -2, 1.6, 50], [-3.6, 17.4, -3.9, 14.0, -2, 1.6, 30], [3, 18.6, 14, 7, -6, 1.6, 48], [-7, 18.6, -14, 15, -2, 1.6, 46]] }),
];

// ---------- 세계 ----------
const sound = new Sound();
let W, npcs, player;
const state = { started: false, hour: 21.5, night: 0, day: 1, dusk: 0, dialog: null, painting: false, help: false, sunflowers: 0, sitting: null, capture: null, si: 0, fading: false, edgeT: -99 };
const ASMR_SCENE_SEC = REC ? REC_SHOT : 15;
const asmr = { sceneT: 0, on: false, i: 0, phase: 'gaze', wait: 0, yaw: 0, pitch: 0, walked: 0, stuck: 0, t: 0, wake: null };

async function init() {
  await new Promise(r => setTimeout(r, 30));
  W = buildWorld(scene, { lite: TV });
  npcs = new NPCs(scene, W);
  // 플레이어 (캐릭터 시트: 밀짚모자, 파란 코트, 황토 바지, 갈색 가방, 붉은 수염)
  const h = makeHuman({ coat: '#b8a888', coatLong: true, shirt: '#f0ece0', pants: '#3a3a40', skin: '#e8bc98', hair: '#3a2c22', hat: 'fedora', hatColor: '#4a4238', boots: '#2a2420' });
  scene.add(h.root);
  player = { h, pos: new THREE.Vector3(0, 0, 14), vel: new THREE.Vector3(), yaw: Math.PI, vy: 0, grounded: true, speed: 0, lastGround: 0 };
  h.st.onStep = () => sound.step(surfaceAt(player.pos.x, player.pos.z));
  SCENES.forEach((s, i) => {
    const b = document.createElement('button'); b.textContent = `${i + 1}. ${s.name}`;
    b.addEventListener('click', e => { e.stopPropagation(); document.body.classList.remove('listopen'); if (state.started) goScene(i); b.blur(); });
    ui.scenes.appendChild(b);
  });
  applyScene(0);
  player.h.root.visible = false;            // 타이틀의 카메라는 걷는 사람이 선 자리에 있다: 시작 전에는 몸을 숨긴다 (머리 속이 비치지 않게)
  window.__v = { player, state, npcs, cam, asmr, SCENES, goScene, setAsmr, W, renderer, rtOld, rt, post, skipPaint() { if (trans && trans.phase === 'out') applyScene(trans.next); trans = null; fadeV = 1; }, bench() { const gl = renderer.getContext(), px = new Uint8Array(4), t0 = performance.now(); for (let i = 0; i < 8; i++) { renderer.setRenderTarget(rt); renderer.render(scene, camera); renderer.setRenderTarget(null); renderer.render(post.scene, post.cam); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); } return { ms: (performance.now() - t0) / 8, tris: renderer.info.render.triangles, size: [rt.width, rt.height] }; } };
  resize();
  ui.startMsg.textContent = TV ? 'Starting soon · press OK on the remote to turn on the sound' : 'Starting soon · tap the screen to enter now';
  ui.start.classList.add('ready');
  if (!REC || REC_AUDIO) requestAnimationFrame(loop);
  if (REC) { setClean(true); begin(); window.__rec = { frame: dt => tick(dt), scene: () => state.si, audio: null }; if (REC_AUDIO) recAudio(); }
  // TV: 리모컨만으로 볼 수 있게 알아서 시작 → ASMR 자동 감상 + 표시 숨김
  // 타이틀이 잠시 보인 뒤 알아서 시작 (누르면 바로 시작)
  setTimeout(() => { if (!state.started) begin(); }, TV ? 3500 : 4500);
  // 자동으로 시작하면 브라우저가 소리를 막아 두므로, 처음 누르는 순간 소리를 깨운다
  for (const ev of ['pointerdown', 'touchend', 'click', 'keydown']) addEventListener(ev, () => { if (state.started && !TV) sound.start(); }, true);
}
const isNightHour = h => h >= 20.3 || h < 5.6;
// 그림마다 다른 현장음과 발밑 재질
const AMB_FLOOR = { diner: 'stone', cafe: 'stone', nightcity: 'stone', theatre: 'carpet', office: 'carpet', room: 'carpet', railroad: 'grass', country: 'grass', cityday: 'stone', nightroom: 'stone', eltrain: 'wood', morning: 'stone', lobby: 'carpet', duskcity: 'stone' };
function surfaceAt() { return AMB_FLOOR[SCENES[state.si].amb] || 'stone'; }

// 스테이지 적용 (즉시)
function applyScene(i) {
  const sc = SCENES[i]; state.si = i;
  if (state.sitting) { state.sitting.occupant = null; state.sitting = null; }
  if (state.dialog) closeDialog();
  state.hour = sc.hour;
  npcs.isNight = null; npcs.setNight(isNightHour(sc.hour), true);
  const p = player.pos; p.set(sc.spawn[0], 0, sc.spawn[1]); p.y = sc.spawnY ?? W.support(p.x, p.z, terrainH(p.x, p.z) + 0.6);
  player.vel.set(0, 0, 0); player.vy = 0; player.grounded = true;
  player.yaw = Math.atan2(sc.face[0] - p.x, sc.face[1] - p.z);
  cam.yaw = player.yaw + Math.PI; cam.pitch = sc.pitch ?? 0.05; cam.tdist = cam.dist = sc.dist ?? 6;
  cam.target.set(p.x, p.y + 1.55, p.z); lastCamInput = now;
  player.h.root.position.copy(p); player.h.body.rotation.y = player.yaw;
  [...ui.scenes.children].forEach((b, k) => b.classList.toggle('cur', k === i));
  ui.sbName.textContent = sc.name;
  // 이 그림의 바닥 붓자국만 켠다
  for (const id in W.groups) W.groups[id].visible = sc.show.includes(id);
  const fg = sc.fog || [45, 300]; scene.fog.near = fg[0]; scene.fog.far = fg[1];
  gradeFrom = gradeNow.slice(); const og = sc.oil; gradeTo = og ? [1, og.sat, og.gain, og.lift[0], og.lift[1], og.lift[2]] : [1, 0.96, 0.98, 0.010, 0.014, 0.016];
  post.mat.uniforms.uInk.value = sc.baked ? 0 : 1; post.mat.uniforms.uSoft.value = sc.baked ? 0.3 : 1;   // 구운 장면은 먹선 없이, 번짐도 옅게
  const ls = W.setLights[i] || []; lampPool.forEach((l, k) => { const d = ls[k]; if (d) { l.position.set(d[0], d[1], d[2]); l.color.set(d[3]); l.intensity = d[4] * LAMP_K; l.distance = d[5] * 1.6; l.shadow.camera.far = d[5] * 1.6; } else l.intensity = 0; });   // 그림마다 다른 공기의 두께 (런던의 안개 등)
  if (asmr.on) tourStart();
}
// 그림 전환: 두 그림을 겹치지 않는다. 지금 그림이 눈을 감듯 천천히 어두워지고, 다음 그림이 눈을 뜨듯 밝아진다.
// (겹쳐 넘기면 새 그림의 윤곽선이 먼저 떠 보여 몰입이 깨졌다)
let trans = null, fadeV = 1;
const FADE_OUT = 1.5, FADE_IN = 2.2;
function goScene(i, quiet) {
  if (state.fading || trans) return;
  i = (i + SCENES.length) % SCENES.length;
  keys.clear();
  trans = { phase: 'out', t: 0, next: i };
  ui.place.classList.remove('on');
}
function updateTrans(dt) {
  if (trans) {
    if (trans.phase === 'out') { trans.t += dt / FADE_OUT; if (trans.t >= 1) { applyScene(trans.next); const sc = SCENES[trans.next]; setTimeout(() => showPlace(sc), 900); trans = { phase: 'in', t: 0 }; fadeV = 0; } else { const e = trans.t * trans.t * (3 - 2 * trans.t); fadeV = 1 - e; } }
    else { trans.t += dt / FADE_IN; if (trans.t >= 1) { trans = null; fadeV = 1; } else { const e = trans.t * trans.t * (3 - 2 * trans.t); fadeV = e; } }
  }
  post.mat.uniforms.uFade.value = fadeV;
}

// ---------- 입력 ----------
const keys = new Set();
let lastCamInput = -10, now = 0;
const cam = { yaw: 0, pitch: 0.22, dist: 6.2, tdist: 6.2, target: new THREE.Vector3() };
// e.code(물리 키 위치)를 사용 → 한글 입력 상태에서도 WASD·Space가 동작
const keyOf = e => {
  if (e.code === 'NumpadEnter') return 'Enter';
  if (e.code && e.code.startsWith('Shift')) return 'Shift';
  if (e.code) return e.code;
  const kc = { 13: 'Enter', 37: 'ArrowLeft', 38: 'ArrowUp', 39: 'ArrowRight', 40: 'ArrowDown', 32: 'Space' }[e.keyCode];
  if (kc) return kc;
  return e.key === ' ' ? 'Space' : e.key;
};
addEventListener('keydown', e => {
  const k = keyOf(e);
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'Tab'].includes(k)) e.preventDefault();
  if (!state.started) { if ((k === 'Enter' || k === 'Space') && W) begin(); return; }
  if (TV) {   // 리모컨: ← → 로 그림 넘기기, 확인(OK)으로 소리 켜기/끄기
    if (k === 'ArrowLeft') { goScene(state.si - 1); return; }
    if (k === 'ArrowRight') { goScene(state.si + 1); return; }
    if (k === 'Enter') { sound.start(); if (state.tvSoundOn) { sound.setMuted(!sound.muted); toast(sound.muted ? 'Sound off' : 'Sound on'); } else { state.tvSoundOn = true; sound.setMuted(false); toast('Sound on'); } return; }
  }
  lastInput = now;
  if (e.repeat && !k.startsWith('Arrow') && !/^Key[WASDQE]$/.test(k) && k !== 'Shift') return;
  if (state.painting) {
    if (k === 'Enter' || k === 'Escape') closePainting();
    if (k === 'KeyS') savePainting();
    return;
  }
  // 어디서나: 스테이지 이동 · ASMR · 소리 · 품질
  if (k === 'KeyV') { setClean(!state.clean); return; }
  if (k === 'KeyF') { toggleFullscreen(); return; }
  if (k === 'KeyN') { scanOn = !scanOn; post.mat.uniforms.uScan.value = scanOn ? 1 : 0; toast(scanOn ? 'Scanlines on' : 'Scanlines off'); return; }
  if (k === 'KeyB') { ci = (ci + 1) % CANVAS.length; post.mat.uniforms.uCanvas.value = CANVAS[ci][1]; toast('Canvas texture: ' + CANVAS[ci][0]); return; }
  const dm = /^(?:Digit|Numpad)([0-9])$/.exec(k);
  if (dm) { const n = dm[1] === '0' ? 9 : +dm[1] - 1; if (n < SCENES.length) goScene(n); return; }
  if (k === 'BracketRight' || k === 'Tab') { goScene(state.si + (e.shiftKey ? -1 : 1)); return; }
  if (k === 'BracketLeft' || k === 'Comma') { goScene(state.si - 1); return; }
  if (k === 'Period') { goScene(state.si + 1); return; }
  if (k === 'KeyR') { setAsmr(!asmr.on); return; }
  if (k === 'KeyM') { sound.setMuted(!sound.muted); toast(sound.muted ? 'Sound off' : 'Sound on'); return; }
  if (k === 'KeyG') { qi = (qi + 1) % QUALITY.length; sun.castShadow = QUALITY[qi].shadow; resize(); toast('Graphics: ' + QUALITY[qi].name); return; }
  if (k === 'KeyH') { toggleHelp(); return; }
  // 자동 감상이 기본. 걷기·시점·상호작용 키를 누르는 순간 직접 조작으로 바뀐다
  if (asmr.on) {
    if (/^(Key[WASDQE]|Arrow.*|Space|Enter|Escape)$/.test(k)) setAsmr(false);
    else return;
    if (k === 'Enter' || k === 'Escape') return;
  }
  if (k === 'Enter') { e.preventDefault(); onEnter(); return; }
  if (k === 'Escape') { if (state.dialog) closeDialog(); if (state.help) toggleHelp(); return; }
  keys.add(k);
  if (k === 'Space' && !state.dialog) jump();
  if (k === 'KeyT') skipTime();
  if (k === 'KeyH') toggleHelp();
  if (k === 'KeyP') requestPainting('Sketch');
  if (k === 'KeyC') { cam.tdist = cam.tdist > 8 ? 4.2 : cam.tdist > 5 ? 10 : 6.2; }
});
addEventListener('keyup', e => keys.delete(keyOf(e)));
addEventListener('blur', () => keys.clear());
let drag = null;
canvas.addEventListener('pointerdown', e => { if (!state.started || asmr.on) return; drag = { x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => {
  if (!drag) return;
  let ddx = e.clientX - drag.x, ddy = e.clientY - drag.y;
  if (document.body.classList.contains('rot')) [ddx, ddy] = [ddy, -ddx];   // 화면을 돌려 그릴 때는 손가락 방향도 돌린다
  cam.yaw -= ddx * 0.005; cam.pitch = Math.max(-0.25, Math.min(1.25, cam.pitch + ddy * 0.004));
  drag = { x: e.clientX, y: e.clientY }; lastCamInput = now;
});
canvas.addEventListener('pointerup', () => drag = null);
canvas.addEventListener('wheel', e => { cam.tdist = Math.max(2.5, Math.min(16, cam.tdist * (1 + e.deltaY * 0.001))); e.preventDefault(); }, { passive: false });
ui.start.addEventListener('click', () => { if (W) begin(); });
$('#paintClose').addEventListener('click', closePainting);
$('#paintSave').addEventListener('click', savePainting);
ui.asmrSw.addEventListener('click', e => { e.stopPropagation(); if (state.started) setAsmr(!asmr.on); ui.asmrSw.blur(); });
// 소리 조절: 전체 · 음악 · 현장음 (다음에 열 때도 기억한다)
{ let saved = {}; try { saved = JSON.parse(localStorage.getItem('hopper-vol') || '{}'); } catch (e) { }
  for (const [id, key] of [['vMaster', 'master'], ['vMusic', 'music'], ['vAmb', 'amb']]) { const el = $('#' + id); if (!el) continue;
    if (saved[key] != null) { el.value = saved[key]; sound.setVol(key, +saved[key]); }
    el.addEventListener('input', () => { sound.setVol(key, +el.value); saved[key] = +el.value; try { localStorage.setItem('hopper-vol', JSON.stringify(saved)); } catch (e) { } peek(); });
    for (const ev of ['pointerdown', 'click', 'touchstart']) el.addEventListener(ev, e => e.stopPropagation()); }
  $('#sound') && $('#sound').addEventListener('click', e => e.stopPropagation()); }

// 조작부(스위치·그림 넘기기)는 평소에 숨겨져 있고, 화면을 누르면 몇 초 나타난다
let peekT = null, lastInput = 0;
function peek(ms = 6000) {
  document.body.classList.add('peek'); clearTimeout(peekT);
  peekT = setTimeout(() => { if (!document.body.classList.contains('listopen')) document.body.classList.remove('peek'); }, ms);
}
addEventListener('pointerdown', e => {
  lastInput = now;
  if (!state.started || TV) return;
  if (document.body.classList.contains('listopen') && !e.target.closest('#scenes, #sceneBar')) document.body.classList.remove('listopen');
  peek();
});
$('#sbPrev').addEventListener('click', e => { e.stopPropagation(); goScene(state.si - 1); peek(); });
$('#sbNext').addEventListener('click', e => { e.stopPropagation(); goScene(state.si + 1); peek(); });
ui.sbName.addEventListener('click', e => { e.stopPropagation(); document.body.classList.toggle('listopen'); peek(60000); });

// 전체화면 + 가로 (스위치, F 키). 진짜 전체화면·가로 고정을 먼저 시도하고, 안 되는 기기는 화면을 돌려 그린다
const fsEl = () => document.fullscreenElement || document.webkitFullscreenElement;
let realFs = false;
async function toggleFullscreen() {
  const el = document.documentElement;
  fsWanted = !fsWanted; ui.fsSw.classList.toggle('on', fsWanted);
  if (!fsWanted) {
    try { screen.orientation && screen.orientation.unlock && screen.orientation.unlock(); } catch (e) {}
    if (fsEl()) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
    realFs = false; resize(); return;
  }
  const req = el.requestFullscreen || el.webkitRequestFullscreen;
  if (req) {
    try {
      await req.call(el, { navigationUI: 'hide' }); realFs = true;
      if (screen.orientation && screen.orientation.lock) await screen.orientation.lock('landscape').catch(() => {});
    } catch (e) {}
  }
  setTimeout(resize, 200); resize();
}
for (const ev of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(ev, () => {
  if (realFs && !fsEl()) { realFs = false; fsWanted = false; ui.fsSw.classList.remove('on'); }   // 기기에서 직접 전체화면을 빠져나온 경우
  setTimeout(resize, 150);
});
addEventListener('orientationchange', () => setTimeout(resize, 250));
ui.fsSw.addEventListener('click', e => { e.stopPropagation(); toggleFullscreen(); ui.fsSw.blur(); peek(); });
// V: 그림만 남기고 모든 표시 숨기기
function setClean(on) {
  state.clean = on;
  document.body.classList.toggle('clean', on);
  if (!TV) toast(on ? 'Overlay hidden · press V to show it again' : 'Overlay shown');
}
function begin() {
  if (state.started) return;
  state.started = true; ui.start.classList.add('gone'); sound.start();
  document.body.classList.add('playing');
  showPlace(SCENES[state.si]);
  setAsmr(true);                       // 자동 감상이 기본
  if (TV) { setClean(true); toast('← → previous / next painting · OK turns on the sound'); }
}
const down = (...ks) => ks.some(k => keys.has(k));

// ---------- 시간 ----------
function skipTime() {
  const h = state.hour;
  let target;
  if (h >= 5.6 && h < 9.5) target = [12, 'Midday'];
  else if (h >= 9.5 && h < 17.8) target = [18.4, 'Dusk'];
  else if (h >= 17.8 && h < 21) target = [21.5, 'Night'];
  else target = [6.5, 'Early morning'];
  state.hour = target[0];
  npcs.setNight(isNightHour(state.hour), true);
  toast(target[1]);
}
function fmtHour(h) {
  const hh = Math.floor(h) % 24, mm = Math.floor((h % 1) * 60);
  const ap = hh < 12 ? 'AM' : 'PM', h12 = hh % 12 === 0 ? 12 : hh % 12;
  return `${ap} ${h12}:${String(mm).padStart(2, '0')}`;
}
const cA = new THREE.Color(), cB = new THREE.Color();
function lerpHex(a, b, t) { return cA.set(a).lerp(cB.set(b), t).clone(); }
let dayS = null, duskS = 0, skyK = 0, skyO = null, bandS = 0, keyS = 0; const _sv = new THREE.Vector3(); // 장면 전환 시 빛이 부드럽게 바뀌도록
function updateTime(dt) {
  // 그림마다 정해진 시간대에 머문다 (T로 바꿀 수 있음)
  const h = state.hour;
  const e = Math.sin((h - 6) / 12 * Math.PI);
  const dayT = THREE.MathUtils.smoothstep(e, -0.12, 0.18);
  let duskT = Math.exp(-Math.pow(h - 18.6, 2) / 2.0) + 0.7 * Math.exp(-Math.pow(h - 6.2, 2) / 0.9);
  if (dayS === null) { dayS = dayT; duskS = duskT; }
  const k = Math.min(1, dt * 1.6);
  dayS += (dayT - dayS) * k; duskS += (duskT - duskS) * k;
  state.day = dayS; state.night = 1 - dayS;
  state.dusk = Math.min(1, duskS) * (1 - state.night * 0.35);
  const az = (h - 6) / 12 * Math.PI;
  const sunDir = new THREE.Vector3(Math.cos(az), Math.max(0.05, e) * 0.9 + 0.02, -0.35 - 0.1 * Math.sin(az)).normalize();
  if (e < 0) sunDir.y = e * 0.9;
  const moonDir = sky.mat.uniforms.uMoon.value;
  // 석양 그림: 그 그림 속 하늘 그대로 (해의 자리, 노을의 짙기)를 쓴다
  const sk = SCENES[state.si].sky; if (sk) skyO = sk;
  skyK += ((sk ? 1 : 0) - skyK) * Math.min(1, dt * 1.6);
  if (skyO && skyK > 0.001) { state.dusk += (skyO.dusk - state.dusk) * skyK; state.night += (skyO.night - state.night) * skyK; state.day = 1 - state.night; sunDir.lerp(_sv.set(...skyO.sun).normalize(), skyK).normalize(); }
  const n = state.night, d = state.dusk;
  const horizon = lerpHex('#cfd8d4', '#e8a060', d).lerp(new THREE.Color('#0b1416'), n);
  scene.fog.color.copy(horizon);
  sky.mat.uniforms.uNight.value = n; sky.mat.uniforms.uDusk.value = d; sky.mat.uniforms.uSun.value.copy(sunDir); sky.mat.uniforms.uHorizon.value.copy(horizon);
  bandS += (((sk && sk.band) || 0) - bandS) * Math.min(1, dt * 1.6); sky.mat.uniforms.uBand.value = bandS;
  const ldir = sunDir;
  // 밤 그림의 가로등은 '해' 자리의 빛으로 흉내 낸다 (그림자를 던지는 단 하나의 빛)
  keyS += (((sk && sk.key) || 0) - keyS) * Math.min(1, dt * 1.6);
  sun.color.copy(lerpHex('#fff4dc', '#ffb070', d).lerp(new THREE.Color((sk && sk.keyColor) || '#8fa8b0'), n));
  sun.intensity = THREE.MathUtils.lerp(2.3, 0.05, n) + keyS * n;
  hemi.color.copy(lerpHex('#b8d0e0', '#d8b890', d).lerp(new THREE.Color('#1a2c30'), n));
  hemi.groundColor.copy(lerpHex('#5a7a70', '#6a5a50', d).lerp(new THREE.Color('#0a1012'), n));
  hemi.intensity = THREE.MathUtils.lerp(1.15, 0.85, n);
  sun.position.copy(player.pos).addScaledVector(ldir, 140); sun.target.position.copy(player.pos);
  post.mat.uniforms.uNight.value = n;
}

// ---------- 플레이어 ----------
function jump() {
  if (state.sitting) { standUp(); return; }
  if (player.grounded || now - player.lastGround < 0.12) { player.vy = 6.1; player.grounded = false; player.lastGround = -1; }
}
function updatePlayer(dt) {
  const p = player;
  let f = 0, s = 0, run = keys.has('Shift');
  if (!state.dialog) {
    if (down('KeyW')) f += 1; if (down('KeyS')) f -= 1;
    if (down('KeyD')) s += 1; if (down('KeyA')) s -= 1;
  }
  // 방향키 = 마우스와 같은 시점 조작
  if (down('ArrowLeft', 'KeyQ')) { cam.yaw += 2.0 * dt; lastCamInput = now; }
  if (down('ArrowRight', 'KeyE')) { cam.yaw -= 2.0 * dt; lastCamInput = now; }
  if (down('ArrowUp')) { cam.pitch = Math.max(-0.25, cam.pitch - 1.1 * dt); lastCamInput = now; }
  if (down('ArrowDown')) { cam.pitch = Math.min(1.25, cam.pitch + 1.1 * dt); lastCamInput = now; }
  if (state.sitting) {
    if (f || s) standUp();
    else { p.h.update(dt, { mode: state.sitting.kind === 'ground' ? 'ground' : 'sit', seatH: 0.52 }); return; }
  }
  const fx = -Math.sin(cam.yaw), fz = -Math.cos(cam.yaw), rx = Math.cos(cam.yaw), rz = -Math.sin(cam.yaw);
  let mx = fx * f + rx * s, mz = fz * f + rz * s;
  const ml = Math.hypot(mx, mz);
  const target = ml > 0 ? (run ? 4.4 : 1.75) : 0;   // 실제 사람의 걷기·달리기 속도
  if (ml > 0) { mx /= ml; mz /= ml; p.yaw = lerpAng(p.yaw, Math.atan2(mx, mz), dt * 10); }
  const acc = p.grounded ? 12 : 4;
  p.vel.x += ((ml > 0 ? mx * target : 0) - p.vel.x) * Math.min(1, acc * dt);
  p.vel.z += ((ml > 0 ? mz * target : 0) - p.vel.z) * Math.min(1, acc * dt);
  p.pos.x += p.vel.x * dt; p.pos.z += p.vel.z * dt;
  W.resolve(p.pos, 0.33, p.pos.y);
  // 이 그림의 무대 밖으로는 나가지 않는다
  if (SCENES[state.si].bound(p.pos) && ml > 0 && now - state.edgeT > 7) { state.edgeT = now; toast('This is the edge of the painting · use , and . for the previous / next painting'); }
  for (const n of npcs.list) {
    if (!n.visible) continue;
    const dx = p.pos.x - n.pos.x, dz = p.pos.z - n.pos.z, d = Math.hypot(dx, dz), R = n.mode === 'sit' ? 0.45 : 0.6;
    if (d < R && d > 0.001) { p.pos.x = n.pos.x + dx / d * R; p.pos.z = n.pos.z + dz / d * R; }
  }
  const sup = W.support(p.pos.x, p.pos.z, p.pos.y);
  p.vy -= 15 * dt;
  p.pos.y += p.vy * dt;
  if (p.pos.y <= sup) {
    if (!p.grounded && p.vy < -4) sound.thud();
    if (p.grounded && sup - p.pos.y < 0.5) p.pos.y += (sup - p.pos.y) * Math.min(1, dt * 18);
    else p.pos.y = sup;
    if (p.pos.y < sup - 0.02) p.pos.y = sup - 0.02;
    p.vy = 0; p.grounded = true;
  } else if (p.pos.y > sup + 0.12) p.grounded = false;
  else if (p.vy <= 0) { p.pos.y = sup; p.vy = 0; p.grounded = true; }
  if (p.grounded) p.lastGround = now;
  p.speed = Math.hypot(p.vel.x, p.vel.z);
  if (f > 0 && s === 0 && now - lastCamInput > 1.4) cam.yaw = lerpAng(cam.yaw, p.yaw + Math.PI, dt * 1.6);
  p.h.root.position.copy(p.pos);
  p.h.body.rotation.y = p.yaw;
  p.h.update(dt, { mode: !p.grounded ? 'air' : p.speed > 0.4 ? 'walk' : 'idle', speed: p.speed, vy: p.vy, night: state.night, skyLook: p.pos.y < 70 });
}
function sitOn(seat) {
  state.sitting = seat; seat.occupant = 'player';
  player.pos.set(seat.x, seat.kind === 'ground' ? seat.y : seat.y - 0.52, seat.z);
  player.yaw = seat.th; player.vel.set(0, 0, 0);
  player.h.root.position.copy(player.pos); player.h.body.rotation.y = player.yaw;
  if (seat.kind === 'cafe') say('', [state.night > 0.5 ? 'You sit under the yellow gaslight. A warm cup of coffee arrives.' : 'You sit on the terrace and order a coffee. The square hums pleasantly.']);
  else if (seat.view) say('', [state.night > 0.5 ? 'Stars swirl over the town. A crescent moon shines beyond the spire…' : 'The whole town lies below the hill. They say the sky here is loveliest at night.']);
  else if (seat.kind === 'ground') say('', ['You rest against a haystack. It smells of dry grass.']);
  if (seat.view) { cam.tdist = 9; cam.pitch = 0.05; cam.yaw = seat.th + Math.PI; }
}
function standUp() {
  const s = state.sitting; if (!s) return;
  s.occupant = null; state.sitting = null;
  player.pos.x += Math.sin(s.th) * 0.7; player.pos.z += Math.cos(s.th) * 0.7;
  player.pos.y = W.support(player.pos.x, player.pos.z, 0.6 + player.pos.y);
  if (cam.tdist === 9) cam.tdist = 6.2;
}

// ---------- ASMR: 1인칭 자동 산책 ----------
function setAsmr(on) {
  if (asmr.on === on) return;
  asmr.on = on;
  document.body.classList.toggle('asmr', on); ui.asmrSw.classList.toggle('on', on);
  if (state.sitting) standUp();
  if (state.dialog) closeDialog();
  keys.clear();
  if (on) {
    player.h.root.visible = false; asmr.yaw = player.yaw; asmr.pitch = 0;
    tourStart(true);
    if (navigator.wakeLock) navigator.wakeLock.request('screen').then(w => asmr.wake = w).catch(() => {});
  } else {
    player.h.root.visible = true; player.yaw = asmr.yaw; player.vel.set(0, 0, 0);
    cam.yaw = player.yaw + Math.PI; cam.pitch = 0.08; cam.target.set(player.pos.x, player.pos.y + 1.55, player.pos.z);
    if (asmr.wake) { asmr.wake.release().catch(() => {}); asmr.wake = null; }
  }
}
// 자동 감상의 카메라: 한 그림에 한 번의 느린 달리 숏.
// 걷는 흔들림 없이 미끄러지듯 조금만 움직이고, 한 곳을 지긋이 보다가 아주 천천히 시선을 옮긴다.
const SHOT_TRAVEL = 0.35;                      // 자동 감상의 카메라는 거의 고정: 숨 쉬는 정도로만 아주 천천히                       // 한 숏에서 움직이는 최대 거리(m)
const SHOT_SEC = ASMR_SCENE_SEC + 2.6;         // 전환(붓질)이 끝날 때까지 계속 흐르도록 조금 길게
const eye = new THREE.Vector3(), lookP = new THREE.Vector3(), camP = new THREE.Vector3();
const lerp3 = (a, b, t, out) => out.set(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t);
function tourStart(fromHere) {
  const tour = SCENES[state.si].tour;
  // 같은 그림에 다시 오면 다음 자리에서 다른 각도로
  asmr.visit = asmr.visit || {};
  const k = asmr.visit[state.si] = ((asmr.visit[state.si] ?? -1) + 1) % tour.length;
  const a = tour[k], b = tour[(k + 1) % tour.length];
  let ax = a.p[0], az = a.p[1];
  if (fromHere) { ax = player.pos.x; az = player.pos.z; }          // 직접 걷다가 켰으면 지금 선 자리에서 시작
  const dx = b.p[0] - ax, dz = b.p[1] - az, d = Math.hypot(dx, dz) || 1, mv = SCENES[state.si].move || {}, travel = Math.min(d * 0.8, mv.travel ?? SHOT_TRAVEL);
  asmr.from = [ax, az]; asmr.to = [ax + dx / d * travel, az + dz / d * travel];
  asmr.eyeH = a.h ?? 1.6; asmr.fov = a.fov ?? 52; asmr.fovA = asmr.fov; asmr.fovB = mv.look ? (b.fov ?? asmr.fov) : asmr.fov; asmr.lookK = mv.look ?? 0.1;
  if (!fromHere) { camera.fov = asmr.fov; camera.updateProjectionMatrix(); }      // 새 그림은 처음부터 제 화각으로 (들어오며 줌이 움직이지 않게)
  asmr.lookA = a.look; asmr.lookB = b.look; asmr.sceneT = 0; asmr.shotT = 0; asmr.fresh = true;
  player.pos.x = ax; player.pos.z = az;
}
function updateAsmr(dt) {
  const p = player.pos;
  asmr.t += dt; asmr.sceneT += dt; asmr.shotT += dt;
  if (REC) {                                   // 녹화: 그림 하나를 REC_SEC초 동안, 그 안에서 숏을 바꿔 가며
    asmr.recT = (asmr.recT || 0) + dt;
    if (asmr.recT >= REC_SEC && !trans) { asmr.recT -= REC_SEC; asmr.sceneT = -99; goScene(state.si + 1); return; }
    if (asmr.sceneT >= ASMR_SCENE_SEC && asmr.recT < REC_SEC - ASMR_SCENE_SEC * 0.5) { asmr.sceneT = -99; goScene(state.si); return; }
  } else if (asmr.sceneT >= ASMR_SCENE_SEC) { asmr.sceneT = -99; goScene(state.si + 1); return; }   // 다음 그림으로 (새 숏은 tourStart에서)
  // 진행: 처음과 끝이 부드러운 가감속. 완전히 멈추지 않고 늘 조금은 흐른다
  const u = Math.min(1, asmr.shotT / SHOT_SEC), e = u * u * (3 - 2 * u), s = u * 0.45 + e * 0.55;
  p.x = asmr.from[0] + (asmr.to[0] - asmr.from[0]) * s; p.z = asmr.from[1] + (asmr.to[1] - asmr.from[1]) * s;
  W.resolve(p, 0.35, p.y);
  const sup = W.support(p.x, p.z, p.y);
  if (asmr.fresh) p.y = sup; else p.y += (sup - p.y) * Math.min(1, dt * 3);
  // 시선: 한 곳을 보다가 다음 볼거리 쪽으로 아주 조금만, 그리고 숨 쉬는 정도의 미세한 흔들림
  lerp3(asmr.lookA, asmr.lookB, (asmr.lookK ?? 0.1) * s, lookP);
  if (asmr.fovB !== undefined) asmr.fov = asmr.fovA + (asmr.fovB - asmr.fovA) * (asmr.lookK ?? 0.1) * s;      // 다가가며 아주 천천히 당긴다
  eye.set(p.x, p.y + (asmr.eyeH ?? 1.6), p.z);
  if (asmr.fresh) camP.copy(eye); else camP.lerp(eye, 1 - Math.exp(-dt * 2.2));    // 장애물에 밀려도 화면은 매끄럽게
  const lx = lookP.x - camP.x, ly = lookP.y - camP.y, lz = lookP.z - camP.z;
  const wantYaw = Math.atan2(lx, lz) + Math.sin(asmr.t * 0.19) * 0.012;
  const wantPitch = Math.max(-1.0, Math.min(0.75, Math.atan2(ly, Math.hypot(lx, lz)))) + Math.sin(asmr.t * 0.15 + 1.3) * 0.007;
  if (asmr.fresh) { asmr.yaw = wantYaw; asmr.pitch = wantPitch; asmr.fresh = false; }
  else { asmr.yaw = lerpAng(asmr.yaw, wantYaw, 1 - Math.exp(-dt * 1.1)); asmr.pitch += (wantPitch - asmr.pitch) * (1 - Math.exp(-dt * 1.1)); }
  const cp = Math.cos(asmr.pitch);
  camera.position.copy(camP);
  camera.lookAt(camP.x + Math.sin(asmr.yaw) * cp, camP.y + Math.sin(asmr.pitch), camP.z + Math.cos(asmr.yaw) * cp);
}

// ---------- 상호작용 ----------
let focus = null;
function findFocus() {
  const p = player.pos, fx = Math.sin(player.yaw), fz = Math.cos(player.yaw);
  let best = null, bs = 1e9;
  const consider = (x, z, r, obj) => {
    const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz);
    if (d > r) return;
    const facing = d < 0.01 ? 1 : (dx * fx + dz * fz) / d;
    const score = d - facing * 0.8;
    if (score < bs) { bs = score; best = obj; }
  };
  for (const n of npcs.list) if (n.visible) consider(n.pos.x, n.pos.z, 2.4, { type: 'npc', n, label: `Talk — ${n.name}` });
  for (const it of W.interact) consider(it.x, it.z, it.r, { type: it.kind, it, label: it.label });
  for (const id in W.seats) { const s = W.seats[id]; if (!s.occupant) consider(s.x, s.z, 1.3, { type: 'seat', s, label: s.kind === 'cafe' ? 'Sit on the terrace' : s.kind === 'chair' ? 'Sit down' : s.kind === 'ground' ? 'Lean on the haystack' : 'Sit on the bench' }); }
  if (isSunflower(p.x, p.z) && !best) best = { type: 'sunflower', label: 'Pick a sunflower' };
  if (isWheat(p.x, p.z) && !best) best = { type: 'wheat', label: 'Touch the wheat' };
  return best;
}
const LETTERS = [
  'Dear Theo — looking at the stars always makes me dream.',
  'Dear Theo — I often think the night is more alive and richly coloured than the day.',
  'Dear Theo — great things are not done by impulse, but by a series of small things brought together.',
  'Dear Theo — I dream my painting, and I paint my dream.',
  'Dear Theo — how beautiful yellow is! It stands for the sun.',
  'Dear Theo — I think the best way to know God is to love many things.',
];
let letterIdx = 0;
function onEnter() {
  if (state.dialog) { advanceDialog(); return; }
  if (state.sitting) { standUp(); return; }
  const f = focus; if (!f) return;
  const night = state.night > 0.5;
  switch (f.type) {
    case 'npc': {
      const n = f.n, lines = (night ? n.def.lines.night : n.def.lines.day) || n.def.lines.day || n.def.lines.night;
      n.talking = true;
      say(n.name, lines, () => { n.talking = false; });
      break;
    }
    case 'seat': sitOn(f.s); break;
    case 'say': say('', [f.it.text]); break;
    case 'fountain': say('', [night ? 'Starlight ripples on the water. You toss a coin and make a wish.' : 'You splash cold water on your face. Sunlight breaks in every drop.']); sound.pluck(); break;
    case 'church': sound.bell(); say('', ['Dong — dong — dong — the bell rolls over the rooftops.']); break;
    case 'yellowhouse': {
      const lines = ['The Yellow House, where a room was filled with sunflowers while waiting for a friend.'];
      if (state.sunflowers > 0) { lines.push(`You put ${state.sunflowers} sunflowers in the vase. The room feels brighter.`); state.sunflowers = 0; updateBag(); }
      else lines.push('Pick flowers in the Sunflowers painting and bring them here for the vase.');
      say('', lines); break;
    }
    case 'mailbox': say('Letter', [LETTERS[letterIdx++ % LETTERS.length]]); break;
    case 'windmill': say('', ['The windmill creaks slowly round. Wind passes over the hill.']); break;
    case 'bridge': say('', [night ? 'Lamplight sways on the water like yellow pillars, as if the stars had spilled into the river.' : 'You lean on the drawbridge rail and watch the river. Someone hums while washing.']); break;
    case 'easel': {
      const it = f.it; player.yaw = it.th + Math.PI; cam.yaw = it.th; lastCamInput = now;
      requestPainting('Painting'); break;
    }
    case 'sunflower':
      if (state.sunflowers >= 12) say('', ['Your bag is full of sunflowers. Put them in the vase at the Yellow House.']);
      else { state.sunflowers++; updateBag(); sound.pluck(); toast(`Picked a sunflower (${state.sunflowers})`); }
      break;
    case 'wheat': say('', ['The ears of wheat are warm to the touch. The field ripples gold in the wind.']); break;
  }
}
function updateBag() { ui.bag.textContent = state.sunflowers ? `🌻 × ${state.sunflowers}` : ''; ui.bag.classList.toggle('on', state.sunflowers > 0); }

// ---------- 대화 ----------
let typeT = 0;
function say(name, lines, onClose) {
  state.dialog = { name, lines, i: 0, onClose, shown: 0 };
  ui.dName.textContent = name; ui.dName.style.display = name ? '' : 'none';
  ui.dialog.classList.add('on'); typeT = 0; ui.dText.textContent = '';
}
function advanceDialog() {
  const d = state.dialog; const full = d.lines[d.i];
  if (d.shown < full.length) { d.shown = full.length; ui.dText.textContent = full; return; }
  d.i++;
  if (d.i >= d.lines.length) closeDialog(); else { d.shown = 0; typeT = 0; ui.dText.textContent = ''; }
}
function closeDialog() { const d = state.dialog; state.dialog = null; ui.dialog.classList.remove('on'); d && d.onClose && d.onClose(); }
function updateDialog(dt) {
  const d = state.dialog; if (!d) return;
  const full = d.lines[d.i];
  if (d.shown < full.length) { typeT += dt * 38; d.shown = Math.min(full.length, Math.floor(typeT)); ui.dText.textContent = full.slice(0, d.shown); }
  ui.dialog.classList.toggle('done', d.shown >= full.length);
}
function toggleHelp() { state.help = !state.help; ui.help.classList.toggle('on', state.help); }
let toastT = null;
function toast(msg) { ui.toast.textContent = msg; ui.toast.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => ui.toast.classList.remove('on'), 2600); }
let placeT = null;
function showPlace(z) {
  if (!z) return;
  ui.placeName.textContent = z.name; ui.placeSub.textContent = z.sub || '';
  ui.place.classList.add('on');
}

// ---------- 그림 남기기 ----------
function requestPainting(title) { state.capture = title; }
function finishCapture() {
  const url = renderer.domElement.toDataURL('image/jpeg', 0.92);
  const tod = state.night > 0.6 ? 'night' : state.dusk > 0.4 ? 'dusk' : state.hour < 11 ? 'morning' : 'midday';
  ui.paintImg.src = url; ui.paintTitle.textContent = `${SCENES[state.si].name}, ${tod}`;
  state.painting = true; ui.paint.classList.add('on'); keys.clear();
}
function closePainting() { state.painting = false; ui.paint.classList.remove('on'); }
function savePainting() {
  const a = document.createElement('a'); a.href = ui.paintImg.src; a.download = `vincent-${ui.paintTitle.textContent.replace(/[\s,]+/g, '_')}.jpg`; a.click();
}

// ---------- 카메라 ----------
const tmpA = new THREE.Vector3(), tmpB = new THREE.Vector3();
let titleT = 0;
function updateCamera(dt) {
  if (!state.started) {
    // 타이틀: 길 건너에서 식당을 바라보는 원작의 시점
    titleT += dt;
    camera.position.set(S[0].x + 3.12 + Math.sin(titleT * 0.11) * 0.12, 1.62, S[0].z + 11.29 + Math.cos(titleT * 0.09) * 0.1);
    camera.lookAt(S[0].x - 1.76, 2.08, S[0].z + 0.32);
    if (camera.fov !== 30.5) { camera.fov = 30.5; camera.updateProjectionMatrix(); }
    return;
  }
  cam.dist += (cam.tdist - cam.dist) * Math.min(1, dt * 4);
  const tgt = tmpA.set(player.pos.x, player.pos.y + (state.sitting ? 1.1 : 1.55), player.pos.z);
  // 점프할 때는 카메라 높이가 천천히 따라가서 뛰는 게 잘 보이도록
  const kxz = Math.min(1, dt * 10), ky = Math.min(1, dt * (player.grounded ? 7 : 1.8));
  cam.target.x += (tgt.x - cam.target.x) * kxz; cam.target.z += (tgt.z - cam.target.z) * kxz; cam.target.y += (tgt.y - cam.target.y) * ky;
  const cp = Math.cos(cam.pitch);
  const want = tmpB.set(cam.target.x + Math.sin(cam.yaw) * cp * cam.dist, cam.target.y + Math.sin(cam.pitch) * cam.dist, cam.target.z + Math.cos(cam.yaw) * cp * cam.dist);
  const t = W.camBlock(cam.target, want);
  if (t < 1) want.lerpVectors(cam.target, want, Math.max(0.15, t - 0.08));
  const gy = terrainH(want.x, want.z) + 0.4; if (want.y < gy) want.y = gy;
  camera.position.copy(want);
  camera.lookAt(cam.target);
}

// ---------- 루프 ----------
let last = performance.now();
function loop(tm) {
  requestAnimationFrame(loop);
  tick(Math.min(TV ? 0.12 : 0.05, (tm - last) / 1000)); last = tm;   // TV는 프레임이 낮아도 시간이 느려지지 않게
}
// 녹음: 소리 전체를 MediaRecorder로 받아 둔다 (녹화 모드 ?rec&audio)
function recAudio() {
  const go = () => {
    if (!sound.ctx || !sound.master) return setTimeout(go, 200);
    const dst = sound.ctx.createMediaStreamDestination(); sound.master.connect(dst);
    const mr = new MediaRecorder(dst.stream, { mimeType: 'audio/webm;codecs=opus', audioBitsPerSecond: 192000 }), parts = [];
    mr.ondataavailable = e => parts.push(e.data); mr.onstop = () => { window.__rec.audio = new Blob(parts, { type: 'audio/webm' }); };
    mr.start(1000); window.__rec.stop = () => mr.stop(); window.__rec.t0 = performance.now();
  };
  go();
}
function tick(dt) {
  now += dt;
  U.time.value = now;
  updateTime(dt);
  const active = state.started && !state.painting && !state.fading;
  if (active && !asmr.on && !state.sitting && !state.dialog && !state.help && now - lastInput > 60) setAsmr(true);
  if (active && !asmr.on) {
    updatePlayer(dt);
    focus = state.dialog ? null : findFocus();
    ui.prompt.innerHTML = focus || state.sitting ? `<kbd>Enter</kbd> ${state.sitting ? 'Stand up' : focus.label}` : '';
    ui.prompt.classList.toggle('on', !!(focus || state.sitting) && !state.dialog);
    updateDialog(dt);
  } else ui.prompt.classList.remove('on');
  npcs.update(dt, player);
  W.update(dt, now, state);
  if (state.started && asmr.on) { if (active) updateAsmr(dt); }
  else updateCamera(dt);
  sky.mesh.position.copy(camera.position);
  sky.mat.uniforms.uTime.value = now;
  post.mat.uniforms.uTime.value = now;
  updateTrans(dt);
  { const e = paintT * paintT * (3 - 2 * paintT), u = post.mat.uniforms; for (let q = 0; q < 6; q++) gradeNow[q] = gradeFrom[q] + (gradeTo[q] - gradeFrom[q]) * e; u.uOil.value = gradeNow[0]; u.uSat.value = gradeNow[1]; u.uGain.value = gradeNow[2]; u.uLift.value.set(gradeNow[3], gradeNow[4], gradeNow[5]); }
  post.mat.uniforms.uNear.value = camera.near; post.mat.uniforms.uFar.value = camera.far;
  camera.updateMatrixWorld();
  post.mat.uniforms.uInvProj.value.copy(camera.projectionMatrixInverse); post.mat.uniforms.uCamW.value.copy(camera.matrixWorld); post.mat.uniforms.uCamPos.value.copy(camera.position);
  { let wf = asmr.on ? (asmr.fov || 52) : 55;
    // 구운 장면은 원작의 가로 구도를 지킨다: 화면이 좁으면 세로 화각을 넓혀 좌우가 잘리지 않게
    if (asmr.on && SCENES[state.si].baked && camera.aspect < 1.83) wf = Math.min(62, 2 * Math.atan(Math.tan(wf * Math.PI / 360) * 1.83 / camera.aspect) * 180 / Math.PI);
    if (Math.abs(camera.fov - wf) > 0.01) { camera.fov += (wf - camera.fov) * Math.min(1, dt * 3); camera.updateProjectionMatrix(); } }
  if (player) sound.update(dt, {
    day: state.day, night: state.night, amb: SCENES[state.si].amb,
    
    open: player.pos.y < 70 && !isStreet(player.pos.x, player.pos.z),
  });
  if (REC_AUDIO) return;                       // 소리만 녹음할 때는 그리지 않는다
  renderer.setRenderTarget(rt); renderer.render(scene, camera);
  renderer.setRenderTarget(null); renderer.render(post.scene, post.cam);
  if (state.capture) { state.capture = null; finishCapture(); }
}
init();
