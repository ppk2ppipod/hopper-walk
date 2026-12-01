import * as THREE from 'three';
import { cloudTex } from './textures.js';

// 에드워드 호퍼의 세계.
// 붓자국이 보이지 않는 매끈하고 평평한 색면, 자로 그은 듯 곧은 모서리, 칼로 자른 듯한 빛과 그림자.
// 밤 장면의 실내는 스스로 빛나는 색면(lit)으로 칠해, 어두운 거리로 불빛이 새어 나온다.
export const U = { time: { value: 0 } };
export const terrainH = () => 0, riverX = () => 1e6, isStreet = () => true, isSunflower = () => false, isWheat = () => false;
// 스무 점의 무대: 서로 보이지 않게 멀리 떨어뜨려 놓는다. 각 무대는 자기 원점(S[i]) 기준의 좌표로 짓는다 (+z가 보는 사람 쪽)
export const S = Array.from({ length: 20 }, (_, i) => ({ x: (i % 5 - 2) * 400, z: (Math.floor(i / 5) - 1.5) * 400 }));

// ---------- 물감 면: 아주 옅은 얼룩만 있는 평평한 칠 ----------
const _tex = {};
// 재질마다 다른 표면: 칠한 벽은 넓고 옅은 붓질, 나무는 결을 따라 길게, 돌·타일은 잘고 고르지 않게
function paintTex(kind = 'paint') {
  if (_tex[kind]) return _tex[kind];
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  x.fillStyle = '#f2f2f2'; x.fillRect(0, 0, 256, 256);
  let s = kind.length * 7 + 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const wrap = f => { for (const ox of [-256, 0, 256]) for (const oy of [-256, 0, 256]) { x.setTransform(1, 0, 0, 1, ox, oy); f(); } x.setTransform(1, 0, 0, 1, 0, 0); };
  for (let i = 0; i < 220; i++) { const px = r() * 256, py = r() * 256, R = 14 + r() * 40, v = r() < 0.5 ? 255 : 200; wrap(() => { const g = x.createRadialGradient(px, py, 0, px, py, R); g.addColorStop(0, `rgba(${v},${v},${v},0.09)`); g.addColorStop(1, `rgba(${v},${v},${v},0)`); x.fillStyle = g; x.fillRect(px - R, py - R, R * 2, R * 2); }); }
  x.lineCap = 'round';
  if (kind === 'wood') for (let i = 0; i < 150; i++) { const py = r() * 256, v = r() < 0.5 ? 255 : 150, a = 0.05 + r() * 0.09, w = 1 + r() * 3, wob = (r() - 0.5) * 8; wrap(() => { x.strokeStyle = `rgba(${v},${v},${v},${a})`; x.lineWidth = w; x.beginPath(); x.moveTo(-10, py); x.bezierCurveTo(80, py + wob, 170, py - wob, 266, py); x.stroke(); }); }
  else if (kind === 'stone') for (let i = 0; i < 900; i++) { const px = r() * 256, py = r() * 256, v = r() < 0.5 ? 255 : 150; x.fillStyle = `rgba(${v},${v},${v},${0.05 + r() * 0.1})`; x.beginPath(); x.arc(px, py, 0.6 + r() * 2.4, 0, 7); x.fill(); }
  else for (let i = 0; i < 90; i++) { const px = r() * 256, py = r() * 256, an = (r() - 0.5) * 0.9, l = 30 + r() * 70, v = r() < 0.5 ? 255 : 175, a = 0.06 + r() * 0.07, w = 5 + r() * 9; wrap(() => { x.strokeStyle = `rgba(${v},${v},${v},${a})`; x.lineWidth = w; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(an) * l, py + Math.sin(an) * l); x.stroke(); }); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return (_tex[kind] = t);
}
const cache = new Map();
// 빛을 받는 면 (낮의 햇빛, 밤의 가로등)
export const mat = (hex, kind) => { const k = 'm' + hex + (kind || ''); if (!cache.has(k)) { const m = new THREE.MeshLambertMaterial({ color: hex, map: paintTex(kind), side: THREE.DoubleSide }); m.shadowSide = THREE.DoubleSide; cache.set(k, m); } return cache.get(k); };
// 스스로 빛나는 면 (불 켜진 실내의 벽·천장·전등갓)
export const lit = (hex, kind) => { const k = 'l' + hex + (kind || ''); if (!cache.has(k)) { const m = new THREE.MeshLambertMaterial({ color: hex, emissive: hex, emissiveIntensity: 0.2, map: paintTex(kind), emissiveMap: paintTex(kind), side: THREE.DoubleSide }); m.shadowSide = THREE.DoubleSide; cache.set(k, m); } return cache.get(k); };
// 빛 그 자체인 면 (영화 화면, 멀리서 본 불 켜진 창)
export const lum = hex => { const k = 'u' + hex; if (!cache.has(k)) cache.set(k, new THREE.MeshBasicMaterial({ color: hex, map: paintTex(), side: THREE.DoubleSide })); return cache.get(k); };

class Builder {
  constructor() { this.b = new Map(); }
  tri(m, a, b, c) { let arr = this.b.get(m); if (!arr) this.b.set(m, arr = []); arr.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]); }
  quad(m, a, b, c, d) { this.tri(m, a, b, c); this.tri(m, a, c, d); }
  box(m, x0, x1, y0, y1, z0, z1, Tf) {
    const P = []; for (let i = 0; i < 8; i++) { const p = [i & 1 ? x1 : x0, i & 2 ? y1 : y0, i & 4 ? z1 : z0]; P.push(Tf ? Tf(p[0], p[1], p[2]) : p); }
    for (const f of [[0, 2, 6, 4], [1, 5, 7, 3], [2, 3, 7, 6], [0, 4, 5, 1], [0, 1, 3, 2], [4, 6, 7, 5]]) this.quad(m, P[f[0]], P[f[1]], P[f[2]], P[f[3]]);
  }
  build(group) {
    for (const [m, arr] of this.b) {
      const pos = new Float32Array(arr), uv = new Float32Array(pos.length / 3 * 2);
      for (let i = 0; i < pos.length; i += 3) { const x = pos[i], y = pos[i + 1], z = pos[i + 2], w = 0.022;
        pos[i] += w * (Math.sin(y * 1.9 + z * 1.3) + 0.6 * Math.sin(z * 3.1 + y * 0.7)); pos[i + 1] += w * 0.8 * (Math.sin(x * 1.7 + z * 2.3) + 0.5 * Math.sin(x * 3.7)); pos[i + 2] += w * (Math.sin(y * 2.1 + x * 1.1) + 0.6 * Math.sin(x * 2.9 - y * 0.9)); }
      for (let t = 0; t < pos.length; t += 9) {
        const ux = pos[t + 3] - pos[t], uy = pos[t + 4] - pos[t + 1], uz = pos[t + 5] - pos[t + 2], vx = pos[t + 6] - pos[t], vy = pos[t + 7] - pos[t + 1], vz = pos[t + 8] - pos[t + 2];
        const nx = Math.abs(uy * vz - uz * vy), ny = Math.abs(uz * vx - ux * vz), nz = Math.abs(ux * vy - uy * vx);
        for (let j = 0; j < 3; j++) { const x = pos[t + j * 3], y = pos[t + j * 3 + 1], z = pos[t + j * 3 + 2], o = (t / 3 + j) * 2; if (ny >= nx && ny >= nz) { uv[o] = x / 5; uv[o + 1] = z / 5; } else if (nx >= nz) { uv[o] = z / 5; uv[o + 1] = y / 5; } else { uv[o] = x / 5; uv[o + 1] = y / 5; } }
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.computeVertexNormals();
      const mesh = new THREE.Mesh(g, m); mesh.castShadow = !m.isMeshBasicMaterial; mesh.receiveShadow = true; group.add(mesh);
    }
    this.b.clear();
  }
}
const rotT = (cx, cz, th) => { const c = Math.cos(th), s = Math.sin(th); return (x, y, z) => [cx + x * c + z * s, y, cz - x * s + z * c]; };

// =====================================================================
export function buildWorld(scene, opt = {}) {
  const W = { colliders: [], seats: {}, interact: [], doors: [{ x: 0, z: 0, fx: 0, fz: 0 }], lamps: [], lights: [], anim: [], groups: {}, setLights: {}, cafePos: new THREE.Vector3(1e5, 0, 1e5) };
  W.graph = { nodes: [[0, 0]], adj: [[0]] }; W.route = (ax, az, bx, bz) => [[bx, bz]];
  const root = new THREE.Group(); scene.add(root);
  let seed = 1942; const r = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  // ---------- 충돌 (축에 나란한 상자) ----------
  const cell = (x, z) => Math.round(x / 400) + ',' + Math.round(z / 400), grid = new Map();
  const addCol = c => { const k = cell((c.x0 + c.x1) / 2, (c.z0 + c.z1) / 2); let a = grid.get(k); if (!a) grid.set(k, a = []); a.push(c); W.colliders.push(c); };
  const STEP = 0.45;
  W.resolve = (p, rad, feetY) => {
    const list = grid.get(cell(p.x, p.z)) || [];
    for (let it = 0; it < 2; it++) for (const c of list) {
      if (feetY >= c.top - STEP || (c.bottom != null && feetY + 1.7 < c.bottom)) continue;
      if (p.x < c.x0 - rad || p.x > c.x1 + rad || p.z < c.z0 - rad || p.z > c.z1 + rad) continue;
      const dl = p.x - (c.x0 - rad), dr = (c.x1 + rad) - p.x, db = p.z - (c.z0 - rad), df = (c.z1 + rad) - p.z, m = Math.min(dl, dr, db, df);
      if (m === dl) p.x = c.x0 - rad; else if (m === dr) p.x = c.x1 + rad; else if (m === db) p.z = c.z0 - rad; else p.z = c.z1 + rad;
    }
  };
  W.support = (x, z, feetY) => {
    let s = 0; const list = grid.get(cell(x, z)) || [];
    for (const c of list) { if (feetY < c.top - STEP || c.bottom != null) continue; if (x >= c.x0 - 0.15 && x <= c.x1 + 0.15 && z >= c.z0 - 0.15 && z <= c.z1 + 0.15) s = Math.max(s, c.top); }
    return s;
  };
  W.camBlock = (A, B) => {
    let best = 1; const list = grid.get(cell(A.x, A.z)) || [];
    for (const c of list) {
      if (c.top - (c.bottom || 0) < 2.2 || c.nocam) continue;
      let t0 = 0, t1 = 1, ok = true;
      for (const [o, d, lo, hi] of [[A.x, B.x - A.x, c.x0, c.x1], [A.z, B.z - A.z, c.z0, c.z1]]) {
        if (Math.abs(d) < 1e-6) { if (o < lo || o > hi) { ok = false; break; } continue; }
        let ta = (lo - o) / d, tb = (hi - o) / d; if (ta > tb) [ta, tb] = [tb, ta];
        t0 = Math.max(t0, ta); t1 = Math.min(t1, tb); if (t0 > t1) { ok = false; break; }
      }
      if (!ok || t0 <= 0) continue;
      const y = A.y + (B.y - A.y) * t0; if (y < c.top + 0.3 && y > (c.bottom || 0) - 0.3 && t0 < best) best = t0;
    }
    return best;
  };
  W.update = (dt, t) => { U.time.value = t; for (const f of W.anim) f(dt, t); };

  // ---------- 호퍼의 색 ----------
  const C = {
    brick: '#8c3b2a', brickD: '#6e2c22', brickN: '#3a1e1c', green: '#2c5a48', greenD: '#1c3a30', greenN: '#14241f', cream: '#e9dfb4', creamL: '#f3ecc4', ochre: '#c9a04c',
    walk: '#c4bfa2', walkN: '#56685e', road: '#4a504e', roadN: '#1c2423', dark: '#141a19', stone: '#9c9a8a', stoneN: '#2a302d', white: '#eae8da', wood: '#6b3a22', woodD: '#3e2418',
    winD: '#1a2426', winN: '#0c1214', shade: '#d8c070', shadeG: '#5a7a5a', teal: '#27433f', red: '#a8342a', blue: '#3a5a8a', grass: '#5a7a44', grassD: '#2f4a34', hay: '#b99a48', slate: '#3a4248',
  };
  const M = new Proxy({}, { get: (_, k) => mat(C[k] || k) }), Lm = new Proxy({}, { get: (_, k) => lit(C[k] || k) });
  const glow = hex => { const k = 'g' + hex; if (!cache.has(k)) cache.set(k, new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(1.6) })); return cache.get(k); };

  // ---------- 무대 짓는 도구 ----------
  const set = (i, fn, mir) => {
    const o = S[i], g = new THREE.Group(), B = new Builder(), sx = mir ? -1 : 1;
    const k = {
      i, o, g, B,
      b: (m, x0, x1, y0, y1, z0, z1) => B.box(m, o.x + Math.min(x0 * sx, x1 * sx), o.x + Math.max(x0 * sx, x1 * sx), y0, y1, o.z + Math.min(z0, z1), o.z + Math.max(z0, z1)),
      bt: (m, cx, cz, th, x0, x1, y0, y1, z0, z1) => B.box(m, x0, x1, y0, y1, z0, z1, rotT(o.x + cx * sx, o.z + cz, th * sx)),
      q: (m, a, b, c, d) => B.quad(m, ...[a, b, c, d].map(p => [o.x + p[0] * sx, p[1], o.z + p[2]])),
      t: (m, a, b, c) => B.tri(m, ...[a, b, c].map(p => [o.x + p[0] * sx, p[1], o.z + p[2]])),
      col: (x0, x1, z0, z1, top = 12, extra) => addCol({ x0: o.x + Math.min(x0 * sx, x1 * sx), x1: o.x + Math.max(x0 * sx, x1 * sx), z0: o.z + Math.min(z0, z1), z1: o.z + Math.max(z0, z1), top, ...extra }),
      mesh: (geo, m, x, y, z) => { const me = new THREE.Mesh(geo, m); me.position.set(o.x + x * sx, y, o.z + z); me.castShadow = !m.isMeshBasicMaterial; me.receiveShadow = true; g.add(me); return me; },
      seat: (id, x, z, th, y = 0.5) => { W.seats[id] = { id, x: o.x + x * sx, z: o.z + z, y, th: th * sx, kind: 'chair' }; },
      light: (x, y, z, hex, int, dist) => { (W.setLights[i] = W.setLights[i] || []).push([o.x + x * sx, y, o.z + z, hex, int, dist]); },
      anim: f => W.anim.push((dt, t) => { if (g.visible) f(dt, t); }),
    };
    k.solid = (m, x0, x1, y0, y1, z0, z1) => { k.b(m, x0, x1, y0, y1, z0, z1); k.col(x0, x1, z0, z1, y1, y0 > 0.5 ? { bottom: y0 } : null); };
    fn(k); B.build(g); g.visible = false; root.add(g); W.groups['s' + i] = g;
  };
  const ground = (k, m, R = 160) => k.b(m, -R, R, -0.6, -0.05, -R, R);
  // 벽면에 늘어선 창. axis 'x': x축을 따라 늘어서고 벽면은 z=at / 'z': z축을 따라 늘어서고 벽면은 x=at. dir: 바깥쪽(+1/-1)
  const wins = (k, axis, at, dir, a0, a1, y, n, w, h, o = {}) => {
    const step = (a1 - a0) / n, trim = o.trim || M.stone;
    for (let i = 0; i < n; i++) {
      const c = a0 + step * (i + 0.5), m = (o.pick && o.pick(i)) || o.m || M.winD, put = (mm, hw, y0, y1, d0, d1) => axis === 'x' ? k.b(mm, c - hw, c + hw, y0, y1, at + dir * d0, at + dir * d1) : k.b(mm, at + dir * d0, at + dir * d1, y0, y1, c - hw, c + hw);
      if (!o.noTrim) { put(trim, w / 2 + 0.14, y - 0.16, y, 0, 0.14); put(trim, w / 2 + 0.1, y + h, y + h + 0.14, 0, 0.1); }
      put(m, w / 2, y, y + h, 0, 0.05);
      const sh = o.shade && o.shade(i); if (sh) put(sh[0], w / 2, y + h * (1 - sh[1]), y + h, 0, 0.07);
      if (o.cross) { put(trim, 0.03, y, y + h, 0, 0.08); put(trim, w / 2, y + h * 0.5 - 0.03, y + h * 0.5 + 0.03, 0, 0.08); }
    }
  };
  // 건물 한 채: 상자 + 층마다 창 + 처마 돌림띠
  const block = (k, x0, x1, z0, z1, h, m, faces = '', o = {}) => {
    k.solid(m, x0, x1, 0, h, z0, z1);
    const fh = o.fh || 3.3, y0 = o.y0 ?? 1.3, bay = o.bay || 2.7, ww = o.ww || 1.15, wh = o.wh || 1.8, floors = o.floors ?? Math.max(1, Math.floor((h - y0 - 0.6) / fh) + (o.extra || 0));
    for (const f of faces.split(' ').filter(Boolean)) for (let fl = o.from || 0; fl < floors; fl++) {
      const y = y0 + fl * fh, wo = { m: o.win, trim: o.trim, pick: o.pick && (i => o.pick(i, fl, f)), shade: o.shade && (i => o.shade(i, fl, f)), cross: o.cross, noTrim: o.noTrim };
      if (f === 'z+') wins(k, 'x', z1, 1, x0 + 0.5, x1 - 0.5, y, Math.max(1, Math.round((x1 - x0 - 1) / bay)), ww, wh, wo);
      if (f === 'z-') wins(k, 'x', z0, -1, x0 + 0.5, x1 - 0.5, y, Math.max(1, Math.round((x1 - x0 - 1) / bay)), ww, wh, wo);
      if (f === 'x+') wins(k, 'z', x1, 1, z0 + 0.5, z1 - 0.5, y, Math.max(1, Math.round((z1 - z0 - 1) / bay)), ww, wh, wo);
      if (f === 'x-') wins(k, 'z', x0, -1, z0 + 0.5, z1 - 0.5, y, Math.max(1, Math.round((z1 - z0 - 1) / bay)), ww, wh, wo);
    }
    if (o.corn !== null) { const cm = o.corn || m; k.b(cm, x0 - 0.3, x1 + 0.3, h - 0.5, h, z0 - 0.3, z1 + 0.3); k.b(cm, x0 - 0.15, x1 + 0.15, h - 0.9, h - 0.5, z0 - 0.15, z1 + 0.15); }
  };
  // 방: 바닥·천장·벽 (스스로 빛나는 색면). 빼고 싶은 벽은 null
  const room = (k, x0, x1, z0, z1, y0, h, o) => {
    const t = 0.2;
    if (o.floor) k.b(o.floor, x0, x1, y0 - 0.2, y0 + 0.012, z0, z1);
    if (o.ceil) k.b(o.ceil, x0, x1, y0 + h, y0 + h + 0.2, z0, z1);
    if (o.back) { k.b(o.back, x0 - t, x1 + t, y0, y0 + h, z0 - t, z0); k.col(x0 - t, x1 + t, z0 - t, z0, y0 + h); }
    if (o.left) { k.b(o.left, x0 - t, x0, y0, y0 + h, z0, z1); k.col(x0 - t, x0, z0, z1, y0 + h); }
    if (o.right) { k.b(o.right, x1, x1 + t, y0, y0 + h, z0, z1); k.col(x1, x1 + t, z0, z1, y0 + h); }
    if (o.front) { k.b(o.front, x0 - t, x1 + t, y0, y0 + h, z1, z1 + t); k.col(x0 - t, x1 + t, z1, z1 + t, y0 + h, { nocam: true }); }
  };
  const cyl = (k, m, x, y0, z, rad, h, seg = 14, r2) => k.mesh(new THREE.CylinderGeometry(r2 ?? rad, rad, h, seg), m, x, y0 + h / 2, z);
  const ball = (k, m, x, y, z, rad, sx = 1, sy = 1, sz = 1) => { const me = k.mesh(new THREE.SphereGeometry(rad, 16, 12), m, x, y, z); me.scale.set(sx, sy, sz); return me; };
  const lamp = (k, x, z, h = 4.6, on = true, pm = M.greenD) => { k.b(pm, x - 0.07, x + 0.07, 0, h, z - 0.07, z + 0.07); k.b(pm, x - 0.16, x + 0.16, 0, 0.5, z - 0.16, z + 0.16); ball(k, on ? glow('#fff2c0') : M.cream, x, h + 0.22, z, 0.24); k.col(x - 0.1, x + 0.1, z - 0.1, z + 0.1, h); };
  const chair = (k, x, z, th, m, id, y0 = 0, arm = false) => {
    const w = arm ? 0.42 : 0.23, sh = arm ? 0.42 : 0.46;
    k.bt(m, x, z, th, -w, w, y0 + (arm ? 0.12 : sh - 0.06), y0 + sh, -w, w); k.bt(m, x, z, th, -w, w, y0 + sh, y0 + (arm ? 1.0 : 0.98), -w - 0.08, -w + 0.04);
    if (arm) for (const s of [-1, 1]) k.bt(m, x, z, th, s * w - 0.07, s * w + 0.07, y0 + 0.12, y0 + 0.66, -w, w);
    else for (const [a, b] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) k.bt(m, x, z, th, a - 0.025, a + 0.025, y0, y0 + sh - 0.06, b - 0.025, b + 0.025);
    k.col(x - w, x + w, z - w, z + w, y0 + sh + 0.04);
    if (id) k.seat(id, x, z, th, y0 + sh + 0.04);
  };
  const tree = (k, x, z, h, rad, m = M.grassD, tm = M.woodD) => { k.b(tm, x - 0.16, x + 0.16, 0, h, z - 0.16, z + 0.16); ball(k, m, x, h + rad * 0.5, z, rad, 1, 0.85, 1); k.col(x - 0.2, x + 0.2, z - 0.2, z + 0.2, h); };
  const hydrant = (k, x, z, m = M.red) => { cyl(k, m, x, 0, z, 0.14, 0.62, 10); ball(k, m, x, 0.66, z, 0.15); k.b(m, x - 0.24, x + 0.24, 0.36, 0.46, z - 0.06, z + 0.06); k.col(x - 0.15, x + 0.15, z - 0.15, z + 0.15, 0.7); };
  const NIGHT = (k) => ground(k, M.roadN);
  const texLoader = new THREE.TextureLoader(), figTex = {};
  // url 그림의 가로 [px0, px1] 구간(전체 폭 W)을 잘라, 높이 h(m)의 판으로 (x, y, z)에 세운다. face: 판이 바라볼 지점 [x, z]
  const card = (k, url, W, px0, px1, x, yc, z, h, aspect, face) => {
    const base = figTex[url] || (figTex[url] = texLoader.load(url)); base.colorSpace = THREE.SRGBColorSpace;
    const t = base.clone(); t.repeat.set((px1 - px0) / W, 1); t.offset.set(px0 / W, 0); t.needsUpdate = true; t.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.MeshLambertMaterial({ map: t, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: 0.3, color: 0xb8b8b8, alphaTest: 0.5, side: THREE.DoubleSide });
    const me = k.mesh(new THREE.PlaneGeometry(h * aspect, h), m, x, yc, z);
    me.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: 0.5 });
    me.customDistanceMaterial = new THREE.MeshDistanceMaterial({ map: t, alphaTest: 0.5 });
    if (face) me.rotation.y = Math.atan2(face[0] - x, face[1] - z);
    return me;
  };

  // ============ 0. 밤을 지새우는 사람들 ============
  // 원작: 어두운 길모퉁이의 식당. 긴 유리벽이 왼쪽에서 둥글게 휘어 돌고, 실내의 누런 불빛이 보도 위로 쏟아진다.
  // 왼쪽에 등을 보인 남자, 가운데 나란히 앉은 남녀, 그 오른쪽에 몸을 숙인 점원, 뒷벽의 커피 통 둘과 누런 문.
  set(0, k => {
    NIGHT(k);
    // 보도: 모퉁이에서 둥글게 돈다 (연석은 한 톤 어둡게)
    const walk = mat('#7d9482', 'stone'), curb = mat('#566a5e', 'stone');
    k.b(walk, -8, 30, 0, 0.14, -10.5, 3.3); k.b(walk, -11, -8, 0, 0.14, -10.5, 0.3); k.b(curb, -8, 30, 0, 0.13, 3.3, 3.42); k.b(curb, -11.12, -11, 0, 0.13, -10.5, 0.3);
    for (let i = 0; i < 8; i++) { const a0 = Math.PI / 2 + i * Math.PI / 16, a1 = a0 + Math.PI / 16, P0 = [-8 + 3 * Math.cos(a0), 0.3 + 3 * Math.sin(a0)], P1 = [-8 + 3 * Math.cos(a1), 0.3 + 3 * Math.sin(a1)], Q0 = [-8 + 3.12 * Math.cos(a0), 0.3 + 3.12 * Math.sin(a0)], Q1 = [-8 + 3.12 * Math.cos(a1), 0.3 + 3.12 * Math.sin(a1)];
      k.t(walk, [-8, 0.14, 0.3], [P0[0], 0.14, P0[1]], [P1[0], 0.14, P1[1]]); k.q(walk, [P0[0], 0, P0[1]], [P1[0], 0, P1[1]], [P1[0], 0.14, P1[1]], [P0[0], 0.14, P0[1]]); k.q(curb, [P0[0], 0.13, P0[1]], [P1[0], 0.13, P1[1]], [Q1[0], 0.13, Q1[1]], [Q0[0], 0.13, Q0[1]]); k.q(curb, [Q0[0], 0, Q0[1]], [Q1[0], 0, Q1[1]], [Q1[0], 0.13, Q1[1]], [Q0[0], 0.13, Q0[1]]); }
    k.col(-11, 30, -10.5, 3.3, 0.14);
    const y0 = 0.14, cx = -4, cz = -2.2, R = 2.2, out = [[12, 0], [cx, 0]];
    for (let i = 1; i <= 10; i++) { const a = (90 + i * 15.5) * Math.PI / 180; out.push([cx + R * Math.cos(a), cz + R * Math.sin(a)]); }
    out.push([1.5, -6.6], [12, -6.6]);
    const tile = mat('#3a6654', 'stone'), fas = mat('#2c5446', 'paint'), wallY = lit('#d2bf62', 'paint');
    const glass = new THREE.MeshBasicMaterial({ color: 0x9fc4b4, transparent: true, opacity: 0.07, depthWrite: false, side: THREE.DoubleSide });
    out.forEach((p, i) => {
      const q = out[i + 1]; if (!q) return; const last = i === out.length - 2;
      const Q = (m, ya, yb) => k.q(m, [p[0], ya, p[1]], [q[0], ya, q[1]], [q[0], yb, q[1]], [p[0], yb, p[1]]);
      if (last) Q(wallY, y0, 3.3); else { Q(tile, y0, 0.95); Q(glass, 0.95, 3.3); k.q(mat('#3a6252', 'stone'), [p[0], 0.95, p[1]], [q[0], 0.95, q[1]], [q[0], 1.0, q[1]], [p[0], 1.0, p[1]]); }
      Q(fas, 3.3, 4.12); if (!last) k.q(mat('#a89c68', 'paint'), [p[0], 3.3, p[1]], [q[0], 3.3, q[1]], [q[0], 3.37, q[1]], [p[0], 3.37, p[1]]);
    });
    // 유리에 비친 옅은 빛줄기
    { const c = document.createElement('canvas'); c.width = 64; c.height = 64; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 64, 64, 0); gr.addColorStop(0.2, 'rgba(255,255,255,0)'); gr.addColorStop(0.48, 'rgba(255,255,255,1)'); gr.addColorStop(0.56, 'rgba(255,255,255,0.25)'); gr.addColorStop(0.8, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
      const rm = new THREE.MeshBasicMaterial({ color: 0xcfe2d6, alphaMap: new THREE.CanvasTexture(c), transparent: true, opacity: 0.045, depthWrite: false });
      for (const [x, w] of [[-1.2, 3.4], [6.7, 3.0], [10.6, 2.2]]) { const pl = k.mesh(new THREE.PlaneGeometry(w, 2.3), rm, x, 2.13, 0.02); pl.castShadow = false; } }
    // 바닥·천장·지붕: 윤곽을 따라
    const cen = [6, -3.3], ring = out.concat([[12, 0]]);
    for (let i = 0; i < ring.length - 1; i++) { const a = ring[i], b = ring[i + 1]; for (const [yy, m] of [[y0 + 0.02, lit('#77805f', 'stone')], [3.3, lit('#cdc48a', 'paint')], [4.12, mat('#162a24', 'paint')]]) k.t(m, [cen[0], yy, cen[1]], [a[0], yy, a[1]], [b[0], yy, b[1]]); }
    k.b(fas, 12, 12.2, y0, 4.12, -6.6, 0); k.b(mat('#162a24'), 1.5, 12.2, y0, 4.12, -6.9, -6.6);
    for (const [x, z] of [[4.3, 0], [9.2, 0], [cx, 0], [out[11][0], out[11][1]]]) k.b(fas, x - 0.05, x + 0.05, 0.95, 3.3, z - 0.05, z + 0.05);
    k.col(-6.4, 12.2, -6.9, 0.12, 4.12);
    // 간판: 짙은 바탕에 누런 글씨 (읽히지 않는 붓글씨로)
    { const c = document.createElement('canvas'); c.width = 1024; c.height = 96; const g = c.getContext('2d'); g.fillStyle = '#1b3229'; g.fillRect(0, 0, 1024, 96); g.strokeStyle = '#cdbb72'; g.lineWidth = 3; g.strokeRect(8, 8, 1008, 80);
      g.lineCap = 'round'; g.lineWidth = 10; let x = 70; let sd = 5; const rr = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 9; i++) { const w = 46 + rr() * 26; g.beginPath(); g.moveTo(x, 66 - rr() * 8); g.bezierCurveTo(x + w * 0.2, 20 + rr() * 14, x + w * 0.7, 74 - rr() * 10, x + w, 30 + rr() * 20); g.stroke(); if (rr() < 0.5) { g.beginPath(); g.moveTo(x + w * 0.3, 48); g.lineTo(x + w * 0.8, 46); g.stroke(); } x += w + 18 + (i === 3 ? 60 : 0); }
      const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const sm = new THREE.MeshLambertMaterial({ map: tx, emissive: 0xffffff, emissiveMap: tx, emissiveIntensity: 0.12 });
      const pl = k.mesh(new THREE.PlaneGeometry(8.6, 0.62), sm, 5.4, 3.75, 0.03); pl.castShadow = false; }
    // 체리색 나무 카운터 (가운데가 빈 긴 고리), 둥근 의자
    const cw = lit('#7c3c22', 'wood'), ct = lit('#a2603a', 'wood');
    for (const [x0, x1, z0, z1] of [[-3.2, 10.4, -2.0, -1.4], [-0.6, 10.4, -4.6, -4.0], [-3.2, -2.6, -3.4, -2.0], [9.8, 10.4, -4.0, -2.0]]) { k.b(cw, x0, x1, y0, 1.08, z0, z1); k.b(ct, x0 - 0.07, x1 + 0.07, 1.08, 1.14, z0 - 0.07, z1 + 0.07); }
    k.q(cw, [-3.2, y0, -3.4], [-0.6, y0, -4.6], [-0.6, 1.08, -4.6], [-3.2, 1.08, -3.4]); k.q(ct, [-3.27, 1.14, -3.4], [-0.6, 1.14, -4.67], [-0.6, 1.14, -4.0], [-2.6, 1.14, -3.1]);
    for (const [x, z] of [[-2, -0.85], [0.8, -0.85], [2.2, -0.85], [3.6, -0.85], [5, -0.85], [6.4, -0.85], [7.8, -0.85], [1.4, -5.25], [2.5, -5.25], [3.6, -5.25], [4.7, -5.25], [5.8, -5.25], [7, -5.25]]) { cyl(k, lit('#57492f', 'wood'), x, y0, z, 0.045, 0.6, 8); cyl(k, lit('#8f4d2b', 'wood'), x, y0 + 0.6, z, 0.18, 0.07, 16); }
    { const F = 'assets/diner_figs.png', cam = [-5.2, 9];
      card(k, F, 1344, 0, 280, -0.6, 0.045 + 0.95, -0.85, 1.9, 280 / 576, cam);          // 등을 보인 남자 (의자째)
      card(k, F, 1344, 280, 660, 3.5, 1.02 + 0.45, -5.0, 0.9, 380 / 576, cam);           // 중절모의 남자
      card(k, F, 1344, 660, 1010, 4.55, 1.02 + 0.45, -5.0, 0.9, 350 / 576, cam);         // 붉은 옷의 여인
      card(k, F, 1344, 1010, 1344, 6.6, 0.9 + 0.5, -3.1, 1.0, 334 / 576, cam); }         // 흰 옷의 점원
    // 뒷벽: 커피 통 둘, 선반, 누런 문
    k.b(cw, 6.6, 9.2, y0, 1.1, -6.55, -5.9); for (const x of [7.4, 8.3]) { cyl(k, lit('#aeb0a2', 'paint'), x, 1.1, -6.2, 0.24, 0.8, 16); cyl(k, lit('#85877b', 'paint'), x, 1.9, -6.2, 0.1, 0.16, 10); cyl(k, lit('#6a6c62'), x, 1.32, -5.95, 0.03, 0.06, 6); }
    k.b(lit('#b9893c', 'wood'), 10.3, 11.5, y0, 2.5, -6.58, -6.52); k.b(lit('#d9cf8e'), 10.6, 11.2, 1.45, 2.2, -6.52, -6.5);
    for (const [x, z] of [[-0.3, -1.6], [3.9, -4.4], [4.5, -4.35], [6.0, -1.7], [2.0, -4.3]]) cyl(k, lit('#e6e3d4'), x, 1.14, z, 0.045, 0.075, 8);
    for (const [x, z] of [[1.6, -1.7], [7.2, -4.3]]) { k.b(lit('#b9bbb0'), x - 0.07, x + 0.07, 1.14, 1.3, z - 0.05, z + 0.05); cyl(k, lit('#d8d6c8'), x + 0.2, 1.14, z, 0.025, 0.1, 6); cyl(k, lit('#d8d6c8'), x + 0.28, 1.14, z + 0.04, 0.025, 0.1, 6); }
    k.light(3.4, 3.05, -3.0, '#f0edba', 170, 40); k.light(8.6, 3.05, -3.2, '#f0edba', 60, 22); k.light(-3, 3.0, -2.2, '#e6edc4', 55, 24);
    // 길 건너: 아래층은 텅 빈 진열창이 늘어선 짙은 가게들, 위층은 붉은 벽돌과 초록 차양 내린 창
    k.b(lit('#52685c', 'stone'), -60, 40, 0, 0.14, -34, -19.5);
    const brick = lit('#7a3428', 'stone'), shop = lit('#2a4c40', 'wood'), pane = mat('#0f1a17');
    k.solid(brick, -52, 30, 4.3, 10.4, -32, -20); k.b(mat('#3a2620', 'stone'), -52.3, 30.3, 9.9, 10.4, -32.3, -19.7);
    wins(k, 'x', -20, 1, -51, 29, 5.6, 22, 1.25, 2.3, { m: pane, trim: lit('#5a4034', 'stone'), shade: i => (i * 5 + 1) % 4 ? [lit('#3f6a4c'), [0.35, 0.5, 0.65][i % 3]] : null });
    k.solid(shop, -52, 30, 0.14, 4.3, -32, -20); for (let x = -51; x < 29; x += 7.2) { k.b(pane, x + 0.5, x + 4.6, 0.95, 3.5, -20, -19.94); k.b(pane, x + 5.2, x + 6.5, 0.3, 3.3, -20, -19.94); k.b(lit('#3a6252', 'wood'), x + 0.3, x + 6.7, 3.6, 3.75, -20, -19.9); }
    k.solid(mat('#13201c'), 16, 60, 0, 13, -40, -9);
  });

  // ============ 1. 오토맷 ============
  // 원작: 밤의 간이식당. 화면을 가득 채운 검은 창에 천장의 등이 두 줄로 비쳐 멀어지고, 그 아래 둥근 대리석 탁자에
  // 초록 외투와 노란 모자의 여인이 혼자 찻잔을 내려다본다. 오른쪽 아래에는 등을 보인 빈 의자, 창턱에는 과일 그릇, 왼쪽에는 방열기.
  set(1, k => {
    ground(k, M.dark);
    const wall = lit('#a8915a', 'paint');
    room(k, -5.2, 5.2, -5, 3.6, 0, 3.7, { floor: lit('#6a5238', 'wood'), ceil: lit('#d8cfa6', 'paint'), back: wall, left: lit('#9a8552', 'paint'), right: lit('#a08a56', 'paint'), front: lit('#8a7648', 'paint') });
    // 검은 창과 누런 창턱
    k.b(lum('#0a0d10'), -4.8, 4.8, 1.02, 3.5, -5.02, -4.97); k.b(lit('#6c5a36', 'wood'), -4.95, 4.95, 0.9, 1.02, -5.02, -4.72); k.b(lit('#6c5a36', 'wood'), -4.95, 4.95, 3.5, 3.62, -5.02, -4.92);
    for (const x of [-4.86, 4.8]) k.b(lit('#6c5a36', 'wood'), x, x + 0.08, 1.02, 3.5, -5.02, -4.92);
    // 창에 비친 두 줄의 등: 멀어질수록 작아지고 가운데로 모인다
    for (let i = 0; i < 7; i++) { const f = i / 6; for (const [xa, xb, ya, yb] of [[1.5, -0.7, 3.32, 2.62], [3.1, 0.1, 3.28, 2.58]]) { const d = k.mesh(new THREE.CircleGeometry(0.11 - f * 0.065, 18), glow('#e9dc98'), xa + (xb - xa) * f, ya + (yb - ya) * f, -4.95); d.castShadow = false; } }
    for (const x of [-2.6, 0.2, 3]) for (const z of [-3.2, -0.6, 2]) { ball(k, glow('#f6ecc0'), x, 3.6, z, 0.17, 1, 0.55, 1); cyl(k, lit('#6c5a36'), x, 3.62, z, 0.2, 0.08, 12); }
    // 둥근 대리석 탁자와 두 의자
    cyl(k, lit('#dedacd', 'stone'), 0.2, 0.73, -1.9, 0.56, 0.05, 28); cyl(k, lit('#2e241c', 'wood'), 0.2, 0.05, -1.9, 0.05, 0.68, 8); cyl(k, lit('#2e241c', 'wood'), 0.2, 0, -1.9, 0.3, 0.05, 14); k.col(-0.1, 0.5, -2.2, -1.6, 0.8);
    chair(k, 0.2, -2.86, 0.2, lit('#3f2617', 'wood'));
    card(k, 'assets/automat_fig.png', 880, 0, 880, 0.2, -0.02 + 0.72, -2.62, 1.44, 880 / 1168, [0.55, 2.0]); chair(k, 1.02, -1.02, Math.PI + 0.45, lit('#3f2617', 'wood'));
    cyl(k, lit('#eeebdd'), 0.34, 0.78, -2.02, 0.085, 0.012, 14); cyl(k, lit('#eeebdd'), -0.08, 0.78, -1.72, 0.1, 0.012, 14);
    // 창턱의 과일 그릇, 왼쪽의 방열기, 오른쪽 벽의 문
    ball(k, lit('#b9a468', 'paint'), 2.3, 1.12, -4.84, 0.24, 1, 0.45, 1); for (const [a, b, c] of [[2.2, '#b9422e', 0.09], [2.38, '#c9973a', 0.085], [2.3, '#a8382a', 0.085]]) ball(k, lit(b), a, 1.24, -4.84 + (a - 2.3) * 0.3, c);
    for (let i = 0; i < 9; i++) k.b(lit('#4e493f', 'stone'), -4.6 + i * 0.15, -4.5 + i * 0.15, 0.1, 0.78, -4.9, -4.7); k.b(lit('#4e493f', 'stone'), -4.62, -3.28, 0.78, 0.82, -4.92, -4.68);
    k.b(lit('#7a6038', 'wood'), 5.16, 5.2, 0, 2.5, -1.2, 0.2); k.b(lit('#c9a04c'), 5.12, 5.16, 1.0, 1.08, -0.9, -0.82);
    k.light(0.2, 3.35, -1.7, '#fff0c4', 30, 13); k.light(-2.6, 3.3, -3.4, '#fff0c4', 10, 9);
  });

  // ============ 2. 밤의 창문 ============
  set(2, k => {
    NIGHT(k); k.b(M.walkN, -40, 40, 0, 0.14, -2, 3);
    const d = M.greenN, y0 = 4.0, y1 = 7.3;
    // 어두운 건물의 모퉁이, 불 켜진 세 개의 창
    k.solid(d, -16, 16, 0, y0, -12, -2); k.b(d, -16, 16, y1, 15, -12, -2); k.b(M.stoneN, -16.3, 16.3, 14.5, 15, -12.3, -1.7);
    for (const [a, b] of [[-16, -4.6], [-1.9, -1.3], [1.3, 1.9], [4.6, 16]]) k.b(d, a, b, y0, y1, -2.4, -2);
    k.b(d, -16, -4.6, y0, y1, -12, -2.4); k.b(d, 4.6, 16, y0, y1, -12, -2.4);
    k.b(M.stoneN, -5, 5, y0 - 0.2, y0, -2.4, -1.75); k.b(M.stoneN, -5, 5, y1, y1 + 0.2, -2.4, -1.8);
    k.b(lit('#b7c79c'), -4.6, 4.6, y0, y1, -7.2, -7); k.b(lit('#8f4a30'), -4.6, 4.6, y0 - 0.05, y0, -7, -2.4); k.b(lit('#d6dcb4'), -4.6, 4.6, y1 - 0.05, y1, -7, -2.4);
    k.b(lit('#a9b98e'), -4.6, -4.54, y0, y1, -7, -2.42); k.b(lit('#a9b98e'), 4.54, 4.6, y0, y1, -7, -2.42);
    k.col(-16, 16, -12, -2, y0); k.col(-4.6, 4.6, -7, -2.4, y0, { nocam: true });
    k.b(lit('#e8e6dc'), 1.6, 4.4, y0, y0 + 0.55, -6.9, -4.6); k.b(lit('#f4f2ea'), 3.4, 4.4, y0 + 0.55, y0 + 0.75, -6.9, -6.2); k.b(lit('#5a4030'), 1.6, 4.4, y0, y0 + 1.2, -7, -6.9);
    for (let i = 0; i < 6; i++) k.b(lit('#8a8a7a'), -1.0 + i * 0.16, -0.9 + i * 0.16, y0 + 0.1, y0 + 0.8, -2.9, -2.7);
    k.b(lit('#d8482a'), 2.5, 3.1, y0 + 1.5, y0 + 1.95, -3.2, -2.7); k.b(lit('#3a2c20'), 2.78, 2.82, y0, y0 + 1.5, -2.97, -2.93);         // 붉은 갓의 등
    // 바람에 창밖으로 날리는 흰 커튼
    const cu = k.mesh(new THREE.PlaneGeometry(1.5, 2.6, 6, 1), lit('#eef0e4'), -3.6, y0 + 1.7, -1.7); cu.rotation.y = 0.5; cu.castShadow = false;
    k.anim((dt, t) => { const p = cu.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setZ(i, Math.sin(t * 1.3 + x * 2.2) * 0.16 * (x + 0.75)); } p.needsUpdate = true; cu.rotation.y = 0.5 + Math.sin(t * 0.7) * 0.12; });
    k.light(0, 6.6, -4.6, '#f2f0c0', 30, 13); k.light(2.8, 5.6, -2.2, '#ff8a50', 9, 9);
    block(k, -44, -18, -14, -2, 12, M.greenN, 'z+', { win: M.winN, trim: M.stoneN, corn: M.stoneN }); block(k, 18, 44, -14, -2, 17, M.brickN, 'z+', { win: M.winN, trim: M.stoneN, corn: M.stoneN });
    lamp(k, -9, 1.2, 4.6, false);
  });

  // ============ 3. 뉴욕의 영화관 ============
  set(3, k => {
    ground(k, M.dark);
    room(k, -10, 4.4, -15, 5, 0, 7, { floor: lit('#3a1c1c'), ceil: lit('#2a1a18'), back: lit('#24181a'), left: lit('#2c1c1c'), right: lit('#7a3a20'), front: lit('#2a1a1a') });
    // 스크린: 어둠 속에서 홀로 밝은 흑백 화면
    k.b(lum('#c9cac2'), -9.2, -2, 2.2, 6.2, -14.98, -14.9); k.b(lum('#8a8c86'), -9.2, -5.5, 2.2, 3.8, -14.9, -14.88); k.b(lum('#e6e6de'), -4.6, -2.6, 3.6, 5.6, -14.9, -14.88);
    k.b(lit('#5a1c1c'), -9.8, -9.2, 0, 6.6, -14.9, -14.4); k.b(lit('#5a1c1c'), -2, -1.4, 0, 6.6, -14.9, -14.4); k.b(lit('#6a4a22'), -9.8, -1.4, 6.2, 6.7, -14.9, -14.4);
    for (let z = -11.4; z <= -1.2; z += 1.15) for (let x = -9.2; x < -2.2; x += 0.78) { k.b(lit('#5c1f1f'), x, x + 0.66, 0, 1.05, z - 0.1, z); k.b(lit('#4a1818'), x, x + 0.66, 0.42, 0.5, z, z + 0.5); }
    k.col(-9.3, -2.1, -11.6, -0.6, 1.1);
    k.seat('ny0', -5.3 + 0.33, -6.8 + 0.25, Math.PI, 0.5); k.seat('ny1', -7.6 + 0.3, -3.35 + 0.25, Math.PI, 0.5);
    // 객석과 복도를 가르는 기둥과 벽, 붉은 커튼, 벽등 아래의 안내원 자리
    k.solid(lit('#6a4c26'), -1.35, -0.75, 0, 7, -4.2, -3.6); k.b(lit('#7e5c2e'), -1.45, -0.65, 0, 0.5, -4.3, -3.5); k.b(lit('#7e5c2e'), -1.45, -0.65, 5.8, 7, -4.3, -3.5);
    k.solid(lit('#3a2020'), -1.4, -0.7, 0, 7, -15, -4.2);
    for (let i = 0; i < 5; i++) k.b(lit(i % 2 ? '#8a2a22' : '#9c3228'), 2.2 + i * 0.44, 2.66 + i * 0.44, 0, 4.4, -5.1, -4.9);
    k.b(lit('#b8843a'), 2.1, 4.4, 4.4, 4.8, -5.2, -4.8); k.b(lit('#6e4424'), -0.8, 2.1, 0, 7, -5.2, -5); k.q(lit('#9a5e2c'), [0.6, 0, -4.98], [2.1, 0, -4.98], [2.1, 4.6, -4.98], [1.2, 3.6, -4.98]); k.col(-0.8, 4.4, -5.2, -4.9, 7);
    for (let i = 0; i < 4; i++) k.b(lit('#5a2a20'), 2.2, 4.4, i * 0.2, i * 0.2 + 0.2, -5.9 - i * 0.3, -5.6 - i * 0.3);
    k.b(lit('#6a3a22'), 4.3, 4.4, 2.3, 2.5, -2.4, -1.4); for (const z of [-2.25, -1.9, -1.55]) { k.b(lit('#3a2418'), 4.2, 4.3, 2.5, 2.9, z - 0.02, z + 0.02); ball(k, glow('#ffe9a8'), 4.18, 3.05, z, 0.14, 1, 1.1, 1); }
    k.b(lit('#5a2020'), -0.8, 4.4, 0, 0.02, -4.9, 5); k.b(lit('#7a5a2a'), -0.8, 4.4, 0.02, 0.03, -0.3, -0.1);
    k.light(3.4, 3.0, -1.9, '#ffc070', 22, 9); k.light(-5.6, 4.2, -12, '#c8d0d8', 16, 16);
  });

  // ============ 4. 드러그 스토어 ============
  set(4, k => {
    NIGHT(k); k.b(M.walkN, -30, 9.6, 0, 0.14, -14, 2.6); k.b(M.walkN, 7, 9.6, 0, 0.14, -40, -14);
    const d = M.greenN, y0 = 0.14;
    k.b(d, -9, 7, 4.1, 13, -13, -2); k.b(M.stoneN, -9.3, 7.3, 12.5, 13, -13.3, -1.7); wins(k, 'x', -2, 1, -8.5, 6.5, 5.4, 5, 1.2, 2, { m: M.winN, trim: M.stoneN }); wins(k, 'x', -2, 1, -8.5, 6.5, 8.9, 5, 1.2, 2, { m: M.winN, trim: M.stoneN });
    wins(k, 'z', 7, 1, -12.5, -2.5, 5.4, 4, 1.2, 2, { m: M.winN, trim: M.stoneN, pick: i => i === 1 ? lit('#b9a05a') : null });
    // 불 켜진 진열창: 붉고 푸른 약병과 드리운 천
    k.b(M.green, -9, 3, y0, 0.8, -2.2, -2); k.b(M.greenD, -9, -8.6, y0, 4.1, -2.2, -2); k.b(M.greenD, 2.6, 3, y0, 4.1, -2.2, -2); k.b(M.greenD, -9, 3, 3.0, 3.1, -2.2, -2);
    k.b(lit('#f3eab4'), -8.6, 2.6, 0.8, 3.0, -3.5, -3.4); k.b(lit('#e8dca0'), -8.6, 2.6, 0.8, 0.86, -3.4, -2.2); k.b(lit('#f6f0c8'), -8.6, 2.6, 2.96, 3.0, -3.4, -2.2);
    for (let i = 0; i < 7; i++) k.b(lit(['#b83a2a', '#f0ece0', '#3a5a9a'][i % 3]), -8.4 + i * 1.6, -7.2 + i * 1.6, 2.2, 2.96, -2.5, -2.46);
    for (const [x, c, rr] of [[-6.8, '#c83a2a', 0.3], [-5.2, '#3a62a8', 0.3], [-2.2, '#c83a2a', 0.26], [0.4, '#3a62a8', 0.34], [1.6, '#d8a030', 0.2]]) { ball(k, lit(c), x, 1.25, -2.8, rr, 1, 1.15, 1); cyl(k, lit(c), x, 1.5, -2.8, 0.07, 0.3, 8); }
    for (const x of [-7.8, -4, -3.2, -0.8]) k.b(lit('#e8e0c0'), x, x + 0.5, 0.86, 1.3 + (x % 2 ? 0.2 : 0), -3.2, -2.9);
    // 글자가 적힌 밝은 간판 띠
    k.b(lit('#f1e8b0'), -9, 3, 3.1, 4.1, -2.06, -2); for (let i = 0; i < 17; i++) if (i !== 7 && i !== 8) k.b(lit('#2a3a34'), -8.5 + i * 0.66, -8.06 + i * 0.66, 3.36, 3.86, -2, -1.97);
    // 모퉁이의 들어간 출입구와 가는 쇠기둥
    k.b(lit('#cfc68a'), 3, 7, y0, 4.1, -4.4, -4.3); k.b(lit('#7a8a70'), 3, 7, y0, y0 + 0.02, -4.3, -2); k.b(lit('#5a3a24'), 4.2, 5.8, y0, 2.6, -4.3, -4.22); k.b(lit('#f3eab4'), 4.5, 5.5, 1.0, 2.3, -4.22, -4.18);
    k.b(lit('#d8cf96'), 3, 7, 4.04, 4.1, -4.3, -2); cyl(k, M.greenD, 6.8, y0, -2.2, 0.07, 3.96, 8);
    k.col(-9, 3, -13, -2, 13); k.col(3, 7, -13, -4.3, 13); k.col(6.7, 6.9, -2.3, -2.1, 4);
    k.light(-3, 2.4, 0.6, '#fff0b8', 34, 15); k.light(5, 3.2, -2.6, '#fff0b8', 14, 9);
    block(k, -40, -11, -14, -2, 11, M.brickN, 'z+', { win: M.winN, trim: M.stoneN, corn: M.stoneN }); block(k, 16, 44, -30, -4, 14, M.greenN, 'x- z+', { win: M.winN, trim: M.stoneN, corn: M.stoneN });
    lamp(k, 8.6, 1.4, 4.4, false);
  });

  // ============ 5. 뉴욕의 사무실 ============
  // 원작: 천장 가까이에서 비스듬히 내려다본 좁은 사무실. 왼쪽 뒤 서류함 앞의 푸른 옷 여인, 가운데 큰 책상의 남자,
  // 오른쪽 벽의 열린 창과 벽에 비친 네모난 가로등 빛, 왼쪽 아래의 타자기 책상, 초록 양탄자 위의 종이 한 장.
  set(5, k => {
    ground(k, M.dark);
    const wall = lit('#d6d2b8');
    room(k, -4.4, 4.4, -4, 4.6, 0, 4.4, { floor: lit('#3c6447'), ceil: lit('#cfcbb2'), back: wall, left: lit('#c8c4aa'), right: lit('#cdc9ae'), front: lit('#b8b49c') });
    k.b(lit('#3a2c22'), -4.4, 4.4, 0, 0.16, -4, -3.95); k.b(lit('#3a2c22'), -4.4, -4.35, 0, 0.16, -4, 4.6); k.b(lit('#3a2c22'), 4.35, 4.4, 0, 0.16, -4, 4.6);
    // 창으로 든 가로등 빛이 뒷벽에 만든 밝은 네모
    k.q(lit('#f4f0d8'), [0.5, 0.75, -3.9], [3.5, 0.4, -3.9], [3.5, 2.9, -3.9], [0.5, 3.2, -3.9]);
    // 오른쪽 벽의 창: 반쯤 올린 차양과 흔들리는 끈, 바깥은 밤
    k.b(lum('#0e151c'), 4.36, 4.42, 0.95, 3.1, -2.4, -0.3); k.b(lit('#e2d8a6'), 4.3, 4.36, 2.3, 3.1, -2.4, -0.3); k.b(lit('#7a6a44'), 4.24, 4.42, 0.82, 0.95, -2.5, -0.2); k.b(lit('#7a6a44'), 4.3, 4.42, 0.95, 3.2, -2.5, -2.4); k.b(lit('#7a6a44'), 4.3, 4.42, 0.95, 3.2, -0.3, -0.2);
    k.b(lit('#2a2620'), 4.3, 4.32, 1.55, 2.3, -1.37, -1.35); ball(k, lit('#2a2620'), 4.31, 1.5, -1.36, 0.045);
    // 뒷벽 왼쪽의 짙은 초록 서류함: 서랍 하나가 열려 있다
    k.solid(lit('#2f4a3a'), -2.5, -1.45, 0, 1.78, -3.95, -3.2); for (const y of [0.45, 0.89, 1.33]) k.b(lit('#22382c'), -2.46, -1.49, y - 0.02, y, -3.2, -3.18); for (const y of [0.22, 0.66, 1.56]) k.b(lit('#b8a058'), -2.08, -1.86, y, y + 0.05, -3.2, -3.16);
    k.b(lit('#2f4a3a'), -2.46, -1.49, 0.91, 1.31, -3.2, -2.72); k.b(lit('#e8e4d0'), -2.4, -1.55, 1.2, 1.3, -3.15, -2.78);
    // 가운데의 큰 책상: 초록 갓의 등, 서류, 전화기
    k.solid(lit('#5e3620'), 0.3, 3.2, 0, 0.8, -2.35, -1.05); k.b(lit('#74462a'), 0.2, 3.3, 0.8, 0.87, -2.45, -0.95); k.b(lit('#3a2216'), 0.36, 3.14, 0.1, 0.72, -1.05, -1.02);
    k.b(lit('#f0ecdc'), 1.0, 1.75, 0.87, 0.89, -1.9, -1.35); k.b(lit('#f0ecdc'), 2.0, 2.45, 0.87, 0.89, -1.5, -1.15); k.b(lit('#1c1a18'), 0.5, 0.85, 0.87, 0.99, -2.2, -1.9);
    cyl(k, lit('#3a2c20'), 2.75, 0.87, -1.35, 0.025, 0.36, 6); ball(k, lit('#3a7a52'), 2.75, 1.3, -1.35, 0.2, 1.3, 0.55, 0.9); ball(k, glow('#f4f0b8'), 2.75, 1.22, -1.35, 0.1, 1.2, 0.3, 0.8);
    chair(k, 1.75, -3.05, -0.25, lit('#3a2418'), 'of0');
    // 앞쪽 왼편의 타자기 책상과 의자
    k.solid(lit('#583420'), -2.6, -1.2, 0, 0.72, 0.5, 1.35); k.b(lit('#6a4028'), -2.66, -1.14, 0.72, 0.77, 0.44, 1.41); k.b(lit('#161616'), -2.15, -1.6, 0.77, 0.98, 0.7, 1.15); k.b(lit('#f0ecdc'), -2.08, -1.67, 0.98, 1.2, 0.76, 0.78);
    chair(k, -1.85, 2.0, Math.PI + 0.2, lit('#4a2c1c'));
    // 왼쪽 벽의 문, 기대어 둔 우산, 양탄자에 떨어진 종이
    k.b(lit('#6a4426'), -4.38, -4.32, 0, 2.7, 0.2, 1.4); k.b(lit('#c4ccc0'), -4.32, -4.29, 1.2, 2.4, 0.4, 1.2); k.b(lit('#3a2c20'), -4.3, -4.26, 1.0, 1.08, 1.22, 1.3);
    k.q(lit('#1c1c20'), [-4.2, 0, -1.2], [-4.12, 0, -1.2], [-4.3, 1.05, -1.5], [-4.34, 1.05, -1.5]);
    k.q(lit('#f0ecdc'), [-0.5, 0.02, -0.5], [-0.05, 0.02, -0.3], [-0.2, 0.02, 0.05], [-0.65, 0.02, -0.15]);
    k.light(0.6, 4.0, -0.9, '#fff0cc', 30, 13); k.light(2.75, 1.3, -1.15, '#e8f0b8', 3, 4);
  });

  // ============ 6. 호텔 방 ============
  set(6, k => {
    ground(k, M.dark);
    room(k, -2.6, 2.6, -4, 3.4, 0, 3.4, { floor: lit('#5c7a5c'), ceil: lit('#e8e4cc'), back: lit('#d2d2a2'), left: lit('#f0ead0'), right: lit('#dcc462'), front: lit('#bdb890') });
    k.b(lum('#0c1216'), 0.4, 1.9, 1.0, 2.9, -4.02, -3.96); k.b(lit('#e0c860'), 0.4, 1.9, 2.0, 2.9, -3.96, -3.93); k.b(lit('#f2eed8'), 0.28, 2.02, 0.88, 1.0, -4.02, -3.86); k.b(lit('#2a2420'), 1.13, 1.17, 1.6, 2.0, -3.93, -3.9);
    // 침대: 흰 시트의 큰 덩어리, 짙은 머리판
    k.b(lit('#f2efe4'), -2.5, -0.3, 0.3, 0.62, -3.5, 0.6); k.b(lit('#3a2c22'), -2.5, -0.3, 0, 0.3, -3.5, 0.6); k.b(lit('#3a241a'), -2.56, -0.24, 0, 1.25, -3.7, -3.5); k.b(lit('#3a241a'), -2.56, -0.24, 0, 0.8, 0.6, 0.7);
    k.b(lit('#f8f6ee'), -2.3, -1.3, 0.62, 0.78, -3.4, -2.8); k.col(-2.5, -0.3, -3.6, 0.7, 0.66); k.seat('hr0', -0.52, -1.3, Math.PI / 2, 0.66);
    chair(k, 1.75, 1.1, -2.2, lit('#2f5a44'), null, 0, true); k.b(lit('#b0483a'), 1.5, 2.0, 0.44, 0.52, 0.9, 1.3);
    k.solid(lit('#4a2c1c'), 1.7, 2.5, 0, 1.15, -3.2, -1.8); k.b(lit('#5a3622'), 1.65, 2.55, 1.15, 1.2, -3.25, -1.75); k.b(lit('#1c1a18'), 1.95, 2.25, 1.2, 1.36, -2.7, -2.3);
    k.solid(lit('#7a5630'), 0.1, 0.9, 0, 0.5, 0.5, 0.75); k.solid(lit('#5a4028'), 0.2, 0.75, 0, 0.36, 1.0, 1.3); k.b(lit('#1c1a18'), -0.1, 0.02, 0, 0.1, -0.5, -0.24); k.b(lit('#1c1a18'), 0.08, 0.2, 0, 0.1, -0.44, -0.18);
    k.light(-0.2, 3.0, -0.8, '#fff6d8', 20, 10);
  });

  // ============ 7. 밤의 그림자 ============
  set(7, k => {
    NIGHT(k);
    k.b(mat('#a8b0a0'), -30, 30, 0, 0.14, -4, 6); k.b(mat('#a8b0a0'), 2, 12, 0, 0.14, -40, -4);
    // 모퉁이 가게: 큰 진열창과 차양
    k.solid(M.greenN, 4, 30, 0, 12, -30, -4); k.b(M.stoneN, 3.7, 30.3, 11.5, 12, -30.3, -3.7);
    k.b(M.winN, 6, 14, 0.8, 3.2, -4, -3.94); k.b(M.winN, 4, 3.94, 0.8, 3.2, -14, -6); k.b(mat('#3a4a44'), 6, 14, 3.2, 3.5, -4.02, -3.3);
    k.q(mat('#4a5a52'), [5.6, 3.5, -4], [14.4, 3.5, -4], [14.4, 2.9, -2.6], [5.6, 2.9, -2.6]); wins(k, 'x', -4, 1, 5, 29, 5.4, 7, 1.2, 2, { m: M.winN, trim: M.stoneN }); wins(k, 'z', 4, -1, -28, -5, 5.4, 7, 1.2, 2, { m: M.winN, trim: M.stoneN });
    hydrant(k, 2.6, -2.8, mat('#3a3a38'));
    // 화면 밖 가로등이 던진 기둥의 긴 그림자
    cyl(k, M.dark, 3.3, 0, -1.7, 0.1, 7, 8); k.col(3.2, 3.4, -1.8, -1.6, 7);
    // 내려다보는 자리 (맞은편 건물 위층)
    k.col(-9, -1, 13, 17, 9, { nocam: true }); k.b(M.greenN, -9, -1, 8.6, 9, 13, 17);
    block(k, -40, -12, -30, -6, 10, M.brickN, 'z+ x+', { win: M.winN, trim: M.stoneN, corn: M.stoneN });
  });

  // ============ 8. 밤의 기차 (철길의 노을) ============
  set(8, k => {
    ground(k, mat('#1f2e22'), 400);
    // 가로지르는 철길: 자갈 둑, 침목, 노을빛을 받아 반짝이는 두 줄의 레일
    k.q(mat('#3a3a34'), [-200, 0.02, 2.6], [200, 0.02, 2.6], [200, 0.5, 1.6], [-200, 0.5, 1.6]); k.b(mat('#45443c'), -200, 200, 0, 0.5, -1.4, 1.6); k.q(mat('#3a3a34'), [-200, 0.5, -1.4], [200, 0.5, -1.4], [200, 0.02, -2.4], [-200, 0.02, -2.4]);
    for (let x = -80; x < 80; x += 0.7) k.b(mat('#2a221c'), x, x + 0.28, 0.5, 0.56, -0.9, 1.1);
    for (const z of [-0.55, 0.75]) { k.b(mat('#5a5a5a'), -200, 200, 0.56, 0.68, z - 0.04, z + 0.04); k.b(lum('#e8a058'), -200, 200, 0.68, 0.69, z - 0.03, z + 0.03); }
    k.col(-200, 200, -1.4, 1.6, 0.5);
    // 신호소: 노을을 등진 검은 실루엣
    const d = mat('#141a18');
    k.solid(d, -11.5, -7.5, 0, 6.2, -6.5, -3.5); k.b(d, -12, -7, 6.2, 6.45, -7, -3);
    k.q(mat('#1c2422'), [-12.2, 6.45, -7.2], [-6.8, 6.45, -7.2], [-8.6, 8.2, -5.5], [-10.4, 8.2, -5.5]); k.q(mat('#1c2422'), [-12.2, 6.45, -2.8], [-6.8, 6.45, -2.8], [-8.6, 8.2, -4.5], [-10.4, 8.2, -4.5]);
    k.q(mat('#1c2422'), [-12.2, 6.45, -7.2], [-12.2, 6.45, -2.8], [-10.4, 8.2, -4.5], [-10.4, 8.2, -5.5]); k.q(mat('#1c2422'), [-6.8, 6.45, -7.2], [-6.8, 6.45, -2.8], [-8.6, 8.2, -4.5], [-8.6, 8.2, -5.5]); k.b(d, -10.4, -8.6, 8.2, 8.25, -5.5, -4.5);
    k.b(d, -9.9, -9.4, 8.2, 9.6, -5.3, -4.8);
    for (const x of [-10.9, -9.5, -8.1]) k.b(lit('#3a4a3c'), x - 0.45, x + 0.45, 4.2, 5.6, -3.5, -3.46);
    k.b(lit('#2a342c'), -10, -9, 0.2, 2.2, -3.5, -3.46); for (let i = 0; i < 5; i++) k.b(d, -7.5, -6.2 + i * 0.01, i * 0.5, i * 0.5 + 0.1, -4.2 + i * 0.01, -3.6);
    cyl(k, d, -4.6, 0, -3.6, 0.08, 7.4, 6); k.b(d, -5.6, -3.6, 6.6, 6.72, -3.66, -3.54); cyl(k, d, 9, 0, -4.4, 0.07, 5.6, 6);
    k.b(d, -13.6, -12.4, 0, 1.3, -5.2, -4.2); cyl(k, d, -13, 1.3, -4.7, 0.5, 0.9, 10);
    // 낮게 굽이치는 검푸른 언덕
    for (const [x, z, sx, sy, c] of [[-90, -90, 150, 9, '#182a22'], [70, -110, 170, 12, '#16261f'], [10, -150, 240, 16, '#1c3028'], [-160, -130, 120, 14, '#16261f'], [170, -80, 90, 8, '#182a22']]) ball(k, mat(c), x, 0, z, 1, sx, sy, 30);
  });

  // ============ 9. 주유소 ============
  set(9, k => {
    ground(k, mat('#2a3a2c'), 300);
    // 숲으로 휘어 들어가는 길과 마른 풀
    k.b(mat('#6a6458'), -14, -4, 0, 0.03, -120, 60); k.b(mat('#7a7262'), -4, 14, 0, 0.04, -9, 8); k.b(mat('#b08a3c'), -18, -14, 0, 0.5, -120, 60); k.b(mat('#a8823a'), -4, -2.6, 0, 0.3, -120, -9);
    for (let i = 0; i < 420; i++) { const x = -18.5 + r() * 4.5, z = -70 + r() * 110, h = 0.5 + r() * 0.7; k.b(mat(r() < 0.5 ? '#c09a44' : '#a8782e'), x, x + 0.06, 0, h, z, z + 0.06); }
    // 흰 판잣집 주유소와 붉은 지붕, 불 켜진 창
    const wh = mat('#dedccc');
    k.solid(wh, 7, 13.5, 0, 3.2, -7.5, -1.5); k.q(mat('#9a3428'), [6.6, 3.2, -1.1], [13.9, 3.2, -1.1], [13.9, 4.9, -4.5], [6.6, 4.9, -4.5]); k.q(mat('#7a2a22'), [6.6, 3.2, -7.9], [13.9, 3.2, -7.9], [13.9, 4.9, -4.5], [6.6, 4.9, -4.5]);
    k.t(wh, [7, 3.2, -1.5], [7, 3.2, -7.5], [7, 4.8, -4.5]); k.t(wh, [13.5, 3.2, -1.5], [13.5, 3.2, -7.5], [13.5, 4.8, -4.5]);
    k.b(lum('#f4eab0'), 8, 10.4, 1.0, 2.5, -1.5, -1.44); k.b(wh, 9.17, 9.23, 1.0, 2.5, -1.44, -1.4); k.b(lum('#f4eab0'), 6.94, 7, 1.0, 2.5, -5.6, -3.4); k.b(lum('#e8dca0'), 11.2, 12.4, 0.1, 2.5, -1.5, -1.44);
    k.b(mat('#b03a2c'), 6.4, 14, 3.1, 3.3, -1.2, -1.0); cyl(k, mat('#8a2c24'), 10.2, 4.9, -4.5, 0.3, 1.0, 8);
    // 붉은 주유기 셋: 흰 유리 구슬을 인 채 불빛 아래 서 있다
    for (const x of [-0.5, 1.6, 3.7]) { k.solid(mat('#b8322a'), x - 0.3, x + 0.3, 0.14, 1.9, 0.2, 0.75); k.b(mat('#8a2620'), x - 0.34, x + 0.34, 1.9, 2.0, 0.16, 0.79); k.b(lum('#f0ecd8'), x - 0.2, x + 0.2, 1.1, 1.6, 0.75, 0.77); ball(k, glow('#fff6dc'), x, 2.3, 0.48, 0.3, 1, 1.05, 0.5); cyl(k, mat('#3a3a38'), x + 0.36, 0.4, 0.48, 0.03, 1.2, 6); }
    k.b(mat('#9a9484'), -1.4, 4.6, 0, 0.14, -0.1, 1.05);
    // 높은 간판 기둥과 둥근 간판
    cyl(k, mat('#e4e2d4'), -1.6, 0, -1.6, 0.07, 6.2, 8); k.b(mat('#e4e2d4'), -1.6, -0.3, 6.0, 6.08, -1.64, -1.56); const sg = k.mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.08, 24), lum('#f4f0e0'), -0.3, 5.2, -1.6); sg.rotation.x = Math.PI / 2; sg.castShadow = false;
    k.b(lit('#c8382a'), -0.7, 0.1, 5.05, 5.35, -1.55, -1.5); k.col(-1.7, -1.5, -1.7, -1.5, 6);
    // 어둠이 고이는 숲
    for (let i = 0; i < 46; i++) { const side = i % 2, x = side ? -24 - r() * 30 : -14 + r() * 60, z = side ? -60 + r() * 100 : -16 - r() * 40; tree(k, x, z, 3 + r() * 3, 3.5 + r() * 3, mat(['#16261e', '#1c3026', '#12201a'][i % 3])); }
    k.solid(mat('#12201a'), -60, 60, 0, 9, -70, -52); k.b(mat('#12201a'), -70, -40, 0, 9, -70, 60);
    k.light(1.6, 3.4, 1.8, '#fff2c8', 40, 14); k.light(9, 2.4, 0.2, '#ffe9a8', 16, 10);
  });

  // ============ 10. 맨해튼 브리지 루프 ============
  set(10, k => {
    ground(k, mat('#7a7c74'), 220); k.b(M.walk, -120, 120, 0, 0.14, -4, 4.4); k.col(-120, 120, -4, 4.4, 0.14);
    // 길게 가로지르는 돌 옹벽과 그 위의 고가 선로
    k.solid(mat('#a8a698'), -120, 120, 0, 3.6, -7, -4); k.b(mat('#8e8c7e'), -120, 120, 3.6, 3.9, -7.2, -3.8); for (let x = -118; x < 120; x += 6) k.b(mat('#96948a'), x, x + 0.4, 0, 3.6, -4, -3.9);
    for (let x = -120; x < 120; x += 1.6) k.b(M.greenD, x, x + 0.08, 3.9, 5.0, -4.1, -4.02); k.b(M.greenD, -120, 120, 5.0, 5.1, -4.12, -4.0);
    k.b(M.greenD, 3, 3.16, 3.9, 10.4, -5.2, -5.04); k.b(M.greenD, 3, 4.6, 10.2, 10.36, -5.2, -5.04); ball(k, M.cream, 4.6, 10.0, -5.12, 0.26);
    for (const x of [-30, 34]) k.b(M.greenD, x, x + 0.14, 3.9, 9, -6, -5.86);
    // 뒤쪽의 낡은 공동주택들, 물탱크, 굴뚝
    const cols = ['#8c3b2a', '#9a6a3c', '#6e2c22', '#a8825a', '#7a4a3a', '#8a8474', '#93402e'];
    let x = -110, i = 0; while (x < 110) { const w = 12 + r() * 12, h = 11 + r() * 12; block(k, x, x + w, -24, -12, h, mat(cols[i % cols.length]), 'z+', { y0: 5.2, win: M.winD, shade: (a, f) => (a + f + i) % 3 === 0 ? [M.shade, 0.5] : null, bay: 2.4 }); if (i % 3 === 1) { cyl(k, mat('#5a4030'), x + w * 0.5, h + 1.4, -18, 1.4, 2.6, 12); cyl(k, mat('#4a3428'), x + w * 0.5, h + 4, -18, 1.5, 0.3, 12, 0.2); for (const a of [-1, 1]) k.b(mat('#3a2a22'), x + w * 0.5 + a - 0.06, x + w * 0.5 + a + 0.06, h, h + 1.4, -18.06, -17.94); } x += w + (i % 4 === 2 ? 3 : 0.3); i++; }
    k.solid(mat('#5a3a30'), -52, -49.4, 0, 30, -30, -27.4); k.solid(mat('#38424a'), 60, 68, 0, 40, -60, -52);
    k.b(mat('#d8c890'), -24, -12, 5.6, 9.2, -11.9, -11.8); k.b(mat('#3a4a44'), -24.2, -11.8, 5.4, 5.6, -11.95, -11.75);       // 광고판
    lamp(k, -16, 3.2, 4.8, false); hydrant(k, 12, 3.4);
  });

  // ============ 11. 밤의 거리 (도시) ============
  set(11, k => {
    ground(k, mat('#8a8a80'), 260);
    // 공원 모퉁이: 잔디와 길, 나무
    k.b(mat('#6a8450'), -60, -8, 0, 0.1, 2, 60); k.q(mat('#c4bfa2'), [-60, 0.12, 14], [-8, 0.12, 30], [-8, 0.12, 34], [-60, 0.12, 18]); k.q(mat('#c4bfa2'), [-34, 0.12, 2], [-30, 0.12, 2], [-18, 0.12, 60], [-22, 0.12, 60]);
    for (let i = 0; i < 16; i++) tree(k, -56 + r() * 44, 5 + r() * 50, 3 + r() * 2, 2.6 + r() * 2, mat(i % 2 ? '#3f5a3a' : '#4a6a42'));
    k.b(M.walk, -64, 70, 0, 0.14, -3, 2);
    // 망사르드 지붕을 인 크림색 큰 건물
    block(k, -30, -6, -24, -4, 20, mat('#d9cfa4'), 'z+ x+ x-', { bay: 2.6, win: M.winD, trim: mat('#b8ae88'), corn: mat('#b8ae88') });
    const sl = mat('#3a4248'); k.q(sl, [-30.3, 20, -3.7], [-5.7, 20, -3.7], [-7.5, 25, -6.5], [-28.5, 25, -6.5]); k.q(sl, [-5.7, 20, -3.7], [-5.7, 20, -24.3], [-7.5, 25, -21.5], [-7.5, 25, -6.5]); k.q(sl, [-30.3, 20, -3.7], [-30.3, 20, -24.3], [-28.5, 25, -21.5], [-28.5, 25, -6.5]); k.q(sl, [-30.3, 20, -24.3], [-5.7, 20, -24.3], [-7.5, 25, -21.5], [-28.5, 25, -21.5]);
    k.b(mat('#2c3238'), -28.5, -7.5, 25, 25.2, -21.5, -6.5); for (let x = -27; x < -8; x += 3.4) { k.b(mat('#d9cfa4'), x, x + 1.4, 21, 23.2, -4.9, -4.3); k.b(M.winD, x + 0.25, x + 1.15, 21.3, 22.8, -4.3, -4.26); } for (const x of [-25, -17, -11]) k.b(mat('#8c3b2a'), x, x + 1.2, 25, 28, -15, -13.8);
    // 붉은 연립주택의 줄과 평평한 지붕들
    let x = -2, i = 0; while (x < 64) { const w = 7 + r() * 3; block(k, x, x + w, -22, -4, 12 + (i % 3), mat(['#8c3b2a', '#93402e', '#7a3426', '#9a4a34'][i % 4]), 'z+', { bay: 2.3, win: M.winD, trim: mat('#c9c0a0'), corn: mat('#6e2c22') }); k.b(mat('#6e2c22'), x + 1, x + 2, 12 + (i % 3), 14 + (i % 3), -18, -17); x += w + 0.1; i++; }
    for (const [x0, x1, z0, z1, h, c] of [[-62, -36, -24, -4, 14, '#9a6a3c'], [-62, -34, -58, -32, 18, '#8a8474'], [-28, -2, -60, -32, 15, '#8c3b2a'], [4, 34, -58, -30, 22, '#a8825a'], [40, 70, -60, -30, 16, '#7a4a3a'], [-20, 20, -96, -68, 28, '#8a8474'], [28, 64, -100, -68, 24, '#9a6a3c'], [-70, -30, -100, -66, 20, '#7a4a3a']]) block(k, x0, x1, z0, z1, h, mat(c), 'z+ x+', { win: M.winD, bay: 3 });
    // 내려다보는 높은 자리
    k.col(-12, 12, 34, 42, 24, { nocam: true }); k.b(mat('#8a8474'), -12, 12, 23.6, 24, 34, 42);
    for (let i = 0; i < 26; i++) { const px = -50 + r() * 100, pz = -2.4 + r() * 4; k.b(mat(r() < 0.5 ? '#1c1c20' : '#3a3038'), px, px + 0.4, 0.14, 1.75, pz, pz + 0.3); }
  });

  // ============ 12. 코너 살롱 ============
  set(12, k => {
    ground(k, mat('#8c8c84'), 220); k.b(M.walk, -40, 10.5, 0, 0.14, -16, 3.2); k.b(M.walk, 7.5, 10.5, 0, 0.14, -60, -16);
    // 모퉁이의 붉은 벽돌 건물, 아래층은 짙은 초록의 술집
    block(k, -9, 7.5, -15, -2, 13.4, M.brick, 'z+ x+', { y0: 5.2, floors: 2, fh: 3.6, bay: 2.8, wh: 2.1, win: M.winD, trim: mat('#c9c0a0'), shade: (i, f) => (i + f) % 2 ? [M.shade, 0.4] : [mat('#e8e4d4'), 0.3], corn: M.brickD });
    k.b(M.greenD, -9.06, 7.56, 0.14, 4.2, -2.06, -1.94); k.b(M.greenD, 7.44, 7.56, 0.14, 4.2, -15, -2);
    for (const [a, b] of [[-8.2, -4.4], [-3.6, 0.2], [2.4, 6.2]]) { k.b(mat('#2a3a34'), a, b, 1.0, 3.3, -1.94, -1.9); k.b(mat('#c9a04c'), a, b, 2.5, 2.56, -1.9, -1.88); }
    k.b(mat('#3a2418'), 0.7, 1.9, 0.14, 3.0, -1.94, -1.9); k.b(mat('#c9a04c'), -8.6, 7, 3.5, 4.0, -1.94, -1.9); for (let i = 0; i < 12; i++) if (i !== 5) k.b(M.greenD, -7.8 + i * 1.2, -7.1 + i * 1.2, 3.62, 3.88, -1.9, -1.88);
    for (const [a, b] of [[-13.5, -10.2], [-8.6, -5], [-3.8, -2.6]]) k.b(mat('#2a3a34'), 7.56, 7.6, 1.0, 3.3, a, b);
    lamp(k, -11.5, 1.6, 5, false); hydrant(k, 9, 0.6); cyl(k, mat('#3a2c20'), 9.4, 0, -3.2, 0.12, 9, 8); k.b(mat('#3a2c20'), 8.2, 10.6, 8.2, 8.34, -3.26, -3.14);
    // 뒤편의 공장 굴뚝과 회색 건물들
    block(k, -38, -11, -16, -3, 10, mat('#7a4a3a'), 'z+', { win: M.winD }); block(k, 16, 44, -30, -6, 9, mat('#8a8474'), 'x- z+', { win: M.winD }); block(k, 12, 40, -70, -40, 16, mat('#6a6a64'), 'x- z+', { win: M.winD });
    const sm = new THREE.SpriteMaterial({ map: cloudTex(), color: 0xd8d4cc, transparent: true, opacity: 0.6, depthWrite: false }), puffs = [];
    for (const [x, z, h] of [[24, -52, 34], [34, -58, 28], [-26, -40, 30]]) { k.solid(mat('#5a3a30'), x - 1.2, x + 1.2, 0, h, z - 1.2, z + 1.2); for (let i = 0; i < 7; i++) { const sp = new THREE.Sprite(sm); k.g.add(sp); puffs.push({ sp, x: k.o.x + x, z: k.o.z + z, h, o: i / 7 }); } }
    k.anim((dt, t) => { for (const p of puffs) { const q = (t * 0.03 + p.o) % 1; p.sp.position.set(p.x - q * 26, p.h + 2 + q * 9, p.z); const s = 5 + q * 16; p.sp.scale.set(s, s * 0.7, 1); } });
  });

  // ============ 13. 밤의 방 (뉴욕의 방) ============
  set(13, k => {
    NIGHT(k); k.b(M.walkN, -30, 30, 0, 0.14, 0, 4);
    const d = mat('#232826'), f0 = 1.1, y1 = 4.3;
    // 어두운 석조 건물, 그 한가운데 밝게 열린 창
    k.b(d, -20, 20, 0, f0, -8, 0); k.b(d, -20, 20, y1, 14, -8, 0); k.b(d, -20, -2.8, f0, y1, -8, 0); k.b(d, 2.8, 20, f0, y1, -8, 0); k.col(-20, 20, -8, 0, f0); k.col(-20, -2.8, -8, 0, 14); k.col(2.8, 20, -8, 0, 14);
    k.b(M.stoneN, -3.2, 3.2, f0 - 0.25, f0, -0.1, 0.35); k.b(M.stoneN, -3.2, 3.2, y1, y1 + 0.3, -0.1, 0.3); for (const x of [-3.05, 2.75]) k.b(M.stoneN, x, x + 0.3, f0, y1, 0, 0.25);
    k.b(lit('#cbc47c'), -2.8, 2.8, f0, y1, -5.2, -5); k.b(lit('#bdb672'), -2.8, -2.74, f0, y1, -5, -0.02); k.b(lit('#bdb672'), 2.74, 2.8, f0, y1, -5, -0.02); k.b(lit('#6a5a3a'), -2.8, 2.8, f0 - 0.05, f0, -5, 0); k.b(lit('#e4dfb8'), -2.8, 2.8, y1 - 0.05, y1, -5, 0);
    k.col(-2.8, 2.8, -5.2, -5, 14); k.col(-2.8, 2.8, -5, -0.05, f0, { nocam: true });
    k.b(lit('#7a4a2a'), -0.55, 0.55, f0, f0 + 2.4, -5, -4.94); k.b(lit('#5a3620'), -0.4, 0.4, f0 + 0.3, f0 + 2.1, -4.94, -4.92);
    k.b(lit('#3a2a20'), -2.3, -1.3, f0 + 1.5, f0 + 2.3, -5, -4.95); k.b(lit('#7a8a6a'), -2.2, -1.4, f0 + 1.6, f0 + 2.2, -4.95, -4.93); k.b(lit('#3a2a20'), 1.3, 2.2, f0 + 1.6, f0 + 2.3, -5, -4.95); k.b(lit('#8a6a4a'), 1.4, 2.1, f0 + 1.7, f0 + 2.2, -4.95, -4.93);
    chair(k, -1.7, -2.3, Math.PI / 2, lit('#7a2e26'), 'rn0', f0, true);
    cyl(k, lit('#e8e4d4'), 0, f0 + 0.7, -2.6, 0.5, 0.05, 20); cyl(k, lit('#4a3020'), 0, f0, -2.6, 0.06, 0.7, 8);
    k.b(lit('#3a2418'), 2.0, 2.7, f0, f0 + 1.3, -3.6, -1.9); k.b(lit('#f0ece0'), 1.82, 2.0, f0 + 0.72, f0 + 0.78, -3.5, -2.0); k.b(lit('#2a1a12'), 1.8, 2.0, f0 + 0.6, f0 + 0.72, -3.6, -1.9); k.b(lit('#f0ece0'), 2.0, 2.04, f0 + 0.95, f0 + 1.25, -3.0, -2.5);
    cyl(k, lit('#3a2418'), 1.3, f0, -2.75, 0.18, 0.46, 12); k.seat('rn1', 1.3, -2.75, Math.PI / 2, f0 + 0.5);
    k.light(0, 3.9, -2.4, '#fff2b8', 24, 12);
  });

  // ============ 14. 케이프 코드의 저녁 ============
  set(14, k => {
    ground(k, mat('#7a7438'), 300);
    // 흰 빅토리아풍 집: 돌출 창, 장식 있는 문, 문간의 계단
    const wh = mat('#e6e4d6'), tr = mat('#f4f2e8'), gz = mat('#27343a');
    k.solid(wh, 3, 16, 0, 6.4, -12, -2); k.q(mat('#4a4a4a'), [2.6, 6.4, -1.6], [16.4, 6.4, -1.6], [16.4, 9.4, -7], [2.6, 9.4, -7]); k.q(mat('#3c3c3c'), [2.6, 6.4, -12.4], [16.4, 6.4, -12.4], [16.4, 9.4, -7], [2.6, 9.4, -7]);
    k.t(wh, [3, 6.4, -2], [3, 6.4, -12], [3, 9.3, -7]); k.t(wh, [16, 6.4, -2], [16, 6.4, -12], [16, 9.3, -7]);
    k.solid(wh, 8.4, 11.6, 0, 3.4, -2, -0.9); k.b(tr, 8.2, 11.8, 3.4, 3.7, -2, -0.7); for (const x of [8.75, 10, 11.25]) { k.b(gz, x - 0.42, x + 0.42, 1.0, 2.9, -0.9, -0.86); k.b(tr, x - 0.5, x + 0.5, 2.9, 3.05, -0.9, -0.82); }
    k.b(mat('#5a4a3a'), 4.6, 5.9, 0.4, 2.9, -2, -1.95); k.b(tr, 4.4, 6.1, 2.9, 3.1, -2, -1.8); k.t(tr, [4.3, 3.1, -1.9], [6.2, 3.1, -1.9], [5.25, 3.7, -1.9]); for (const x of [4.4, 5.98]) k.b(tr, x, x + 0.14, 0.4, 2.9, -2, -1.84);
    k.solid(mat('#b8b4a4'), 4.2, 6.3, 0, 0.4, -2, -1.1); k.seat('cc0', 5.0, -1.3, 0.5, 0.42);
    wins(k, 'x', -2, 1, 12.2, 15.6, 1.1, 2, 0.95, 1.9, { m: gz, trim: tr }); wins(k, 'x', -2, 1, 3.6, 15.6, 4.1, 4, 0.95, 1.6, { m: gz, trim: tr }); wins(k, 'z', 3, -1, -11, -3, 1.1, 3, 0.95, 1.9, { m: gz, trim: tr });
    k.b(mat('#8c3b2a'), 12.6, 13.4, 9.3, 10.8, -7.6, -6.8);
    // 키 큰 마른 풀밭
    for (let i = 0; i < 5200; i++) { const x = -40 + r() * 46, z = -6 + r() * 26, h = 0.3 + r() * 0.55, w = 0.035, lx = (r() - 0.5) * 0.2, lz = (r() - 0.5) * 0.2, m = mat(['#c2a04a', '#a8843a', '#d0b060', '#8a7a34', '#b89a4e'][(r() * 5) | 0]); if (x > 2.6 && z < -0.8) continue; k.t(m, [x - w, 0, z], [x + w, 0, z], [x + lx, h, z + lz]); k.t(m, [x, 0, z - w], [x, 0, z + w], [x + lx, h, z + lz]); }
    // 풀밭에 선 콜리: 무언가를 듣는 듯 숲 쪽을 본다
    const tan = mat('#a8743a'), wf = mat('#d8d2c0');
    ball(k, tan, 0.3, 0.62, 2.45, 0.22, 2.3, 1.0, 0.95); ball(k, wf, -0.2, 0.62, 2.45, 0.22, 1.1, 1.15, 1.0);                 // 몸통과 흰 가슴털
    ball(k, tan, -0.5, 0.92, 2.45, 0.14, 1.0, 1.0, 0.9); { const sn = k.mesh(new THREE.ConeGeometry(0.07, 0.26, 10), wf, -0.72, 0.88, 2.45); sn.rotation.z = Math.PI / 2; }
    for (const z of [2.38, 2.52]) { const e = k.mesh(new THREE.ConeGeometry(0.04, 0.12, 6), tan, -0.46, 1.08, z); e.rotation.z = -0.2; }
    for (const [x, z] of [[-0.12, 2.36], [-0.12, 2.54], [0.68, 2.36], [0.68, 2.54]]) cyl(k, wf, x, 0, z, 0.04, 0.5, 8);
    { const tl = k.mesh(new THREE.ConeGeometry(0.09, 0.6, 8), tan, 1.02, 0.5, 2.45); tl.rotation.z = -2.2; }
    // 집을 삼킬 듯 다가오는 검푸른 숲
    for (let i = 0; i < 70; i++) { const x = -70 + r() * 62, z = -50 + r() * 44; if (x > -10 && z > -6) continue; tree(k, x, z, 4 + r() * 3, 3.2 + r() * 2.6, mat(['#1f3a36', '#24423c', '#19302c', '#2a4a40'][i % 4]), mat('#3a3630')); }
    for (let i = 0; i < 18; i++) tree(k, -10 + r() * 60, -60 + r() * 40, 5 + r() * 3, 4 + r() * 3, mat('#1f3a36'), mat('#3a3630'));
    k.solid(mat('#19302c'), -90, 90, 0, 8, -66, -58);
  });

  // ============ 15. 밤의 다리 (고가 열차의 밤) ============
  set(15, k => {
    ground(k, M.dark);
    const wl = lit('#b9b07c'), wd = lit('#7a6a3a');
    k.b(lit('#5a3a22'), -1.5, 1.5, -0.1, 0, -10, 4); k.b(lit('#e6dfb4'), -1.5, 1.5, 2.5, 2.6, -10, 4);
    for (const s of [-1, 1]) {
      k.b(wl, s * 1.5, s * 1.6, 0, 1.15, -10, 4); k.b(wl, s * 1.5, s * 1.6, 2.1, 2.5, -10, 4); k.col(s * 1.5, s * 1.62, -10, 4, 2.6);
      for (let z = -10; z < 4; z += 1.4) { k.b(wl, s * 1.5, s * 1.6, 1.15, 2.1, z, z + 0.22); k.b(lum('#0b1014'), s * 1.56, s * 1.6, 1.15, 2.1, z + 0.22, z + 1.4); k.b(lit('#4a6a52'), s * 1.5, s * 1.54, 1.75, 2.1, z + 0.22, z + 1.4); }
      // 벽을 따라 길게 놓인 등나무 의자
      k.b(lit('#c9a650'), s * 0.92, s * 1.5, 0.38, 0.47, -9.6, 3.2); k.b(lit('#b8943f'), s * 1.36, s * 1.5, 0.47, 1.1, -9.6, 3.2); k.b(wd, s * 0.95, s * 1.5, 0, 0.38, -9.6, 3.2); k.col(s * 0.92, s * 1.5, -9.6, 3.2, 0.5);
      for (let z = -8; z < 3; z += 2.2) { k.b(lit('#8a8a80'), s * 0.6, s * 0.63, 0, 2.5, z, z + 0.03); k.b(lit('#3a2c20'), s * 0.5, s * 0.53, 1.9, 2.2, z + 1.1, z + 1.14); }
    }
    k.b(wl, -1.5, 1.5, 0, 2.5, -10.1, -10); k.b(lit('#3a2c20'), -0.4, 0.4, 0, 2.05, -10, -9.95); k.b(lit('#0b1014'), -0.28, 0.28, 1.1, 1.9, -9.95, -9.93); k.col(-1.5, 1.5, -10.1, -10, 2.6);
    k.b(wl, -1.5, 1.5, 0, 2.5, 4, 4.1); k.col(-1.5, 1.5, 4, 4.1, 2.6, { nocam: true });
    for (let z = -8.5; z < 3.5; z += 2.4) ball(k, glow('#fff0c0'), 0, 2.44, z, 0.1);
    k.seat('el0', -1.14, -5.0, Math.PI / 2, 0.5); k.seat('el1', -1.14, -5.6, Math.PI / 2, 0.5);
    // 창밖으로 스쳐 가는 도시의 불빛
    const dots = []; for (let i = 0; i < 26; i++) { const s = i % 2 ? 1 : -1, m = k.mesh(new THREE.BoxGeometry(0.02, 0.1 + r() * 0.25, 0.14 + r() * 0.4), glow(i % 3 ? '#f2d890' : '#d8e0e8'), s * 1.62, 1.3 + r() * 0.7, 0); m.castShadow = false; dots.push({ m, o: r(), v: 0.5 + r() * 0.6 }); }
    k.anim((dt, t) => { for (const d of dots) d.m.position.z = k.o.z - 10 + ((t * d.v * 3 + d.o * 14) % 14); });
    k.light(0, 2.2, -4, '#fff0c0', 14, 9); k.light(0, 2.2, 1, '#fff0c0', 8, 7);
  });

  // ============ 16. 조용한 거리 (일요일 이른 아침) ============
  set(16, k => {
    ground(k, mat('#7c8488'), 220); k.b(mat('#d6cfa4'), -120, 120, 0, 0.16, -3, 3.6); k.col(-120, 120, -3, 3.6, 0.16);
    // 길게 이어진 붉은 벽돌 2층 건물
    k.solid(M.brick, -60, 60, 0, 8.6, -14, -3); k.b(mat('#c9a04c'), -60.3, 60.3, 8.0, 8.6, -14.3, -2.6); k.b(mat('#a8823a'), -60.2, 60.2, 7.5, 8.0, -14.2, -2.8); for (let x = -60; x < 60; x += 1.1) k.b(mat('#8a6a2c'), x, x + 0.4, 7.2, 7.5, -3, -2.86);
    k.b(mat('#3a4a42'), -60, 60, 3.9, 4.25, -3, -2.9);
    // 2층의 창: 저마다 다른 높이로 내린 노랑·흰 차양
    wins(k, 'x', -3, 1, -59, 59, 4.9, 30, 1.25, 2.0, { m: M.winD, trim: mat('#d8d0b0'), shade: i => [[M.shade, 0.55], [mat('#e8e4d4'), 0.35], null, [M.shade, 0.3], [mat('#e8e4d4'), 0.7], [mat('#7a8a6a'), 0.5]][(i * 7 + 3) % 6] });
    // 1층의 가게들: 짙은 초록·검정·붉은 나무 틀, 어두운 진열창
    const fr = [mat('#2c5a48'), mat('#1c2a26'), mat('#8a4a34'), mat('#3a5a50'), mat('#5a3a2a')];
    for (let i = 0, x = -60; x < 60; i++, x += 8) { const m = fr[i % fr.length]; k.b(m, x + 0.15, x + 7.85, 0.16, 3.9, -3, -2.9); k.b(M.winD, x + 0.6, x + 4.6, 1.0, 3.2, -2.9, -2.86); k.b(mat('#1a1e1e'), x + 5.2, x + 6.6, 0.16, 3.0, -2.9, -2.86); k.b(M.winD, x + 5.4, x + 6.4, 1.2, 2.7, -2.86, -2.84); k.b(M.winD, x + 5.2, x + 6.6, 3.1, 3.6, -2.9, -2.86); k.b(m, x + 2.55, x + 2.65, 1.0, 3.2, -2.86, -2.82);
      if (i % 3 === 1) k.q(mat(i % 2 ? '#c9b060' : '#5a7a8a'), [x + 0.4, 3.7, -2.9], [x + 4.8, 3.7, -2.9], [x + 4.8, 2.8, -1.7], [x + 0.4, 2.8, -1.7]); }
    // 이발소 기둥과 소화전: 긴 아침 그림자
    cyl(k, mat('#f0ece0'), -6, 0.16, 1.2, 0.16, 1.5, 14); for (let i = 0; i < 4; i++) cyl(k, mat(i % 2 ? '#b8322a' : '#3a5a9a'), -6, 0.3 + i * 0.36, 1.2, 0.165, 0.16, 14); ball(k, mat('#f0ece0'), -6, 1.74, 1.2, 0.17); cyl(k, mat('#3a3a38'), -6, 0.16, 1.2, 0.2, 0.14, 12); k.col(-6.2, -5.8, 1.0, 1.4, 1.8);
    hydrant(k, 7, 1.6, mat('#3f5a4a'));
    k.solid(mat('#2a2e30'), 48, 80, 0, 26, -44, -16);                 // 오른쪽 위로 솟은 어두운 높은 건물
  });

  // ============ 17. 호텔 로비 ============
  set(17, k => {
    ground(k, M.dark);
    room(k, -6, 6, -8, 4.4, 0, 4.2, { floor: lit('#8a6a40'), ceil: lit('#ece6c4'), back: lit('#e4dbb2'), left: lit('#d8cfa6'), right: lit('#dcd3aa'), front: lit('#c9c098') });
    k.b(lit('#2f6a4c'), -1.6, 3.4, 0.0, 0.02, -8, 4.4); k.b(lit('#c9a04c'), -1.7, -1.6, 0.0, 0.025, -8, 4.4); k.b(lit('#c9a04c'), 3.4, 3.5, 0.0, 0.025, -8, 4.4);
    // 짙은 나무 벽판과 접수대, 초록 갓의 등
    k.b(lit('#4a2c1c'), -6, 6, 0, 1.3, -7.98, -7.9); k.solid(lit('#5a3420'), 1.6, 5.6, 0, 1.2, -7.2, -6.2); k.b(lit('#6a4028'), 1.5, 5.7, 1.2, 1.27, -7.3, -6.1); cyl(k, lit('#3a2c20'), 4.6, 1.27, -6.7, 0.03, 0.4, 6); ball(k, lit('#3f7a54'), 4.6, 1.72, -6.7, 0.2, 1, 0.6, 1);
    k.b(lit('#3a2418'), 2.0, 5.2, 1.3, 3.2, -7.9, -7.86); for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) k.b(lit('#6a4a2c'), 2.1 + i * 0.78, 2.78 + i * 0.78, 1.4 + j * 0.6, 1.9 + j * 0.6, -7.86, -7.84);
    k.b(lit('#3a2418'), -4.6, -3.2, 0, 2.7, -7.9, -7.84); k.b(lit('#1a1a1c'), -4.4, -3.4, 0.1, 2.5, -7.84, -7.82);
    // 세로 홈이 진 크림색 기둥, 왼쪽 벽의 풍경화
    for (const [x, z] of [[-1.9, -4.4], [3.7, -4.4]]) { cyl(k, lit('#efe8c8'), x, 0.3, z, 0.3, 3.6, 16); k.b(lit('#e0d8b4'), x - 0.4, x + 0.4, 0, 0.3, z - 0.4, z + 0.4); k.b(lit('#e0d8b4'), x - 0.42, x + 0.42, 3.9, 4.2, z - 0.42, z + 0.42); k.col(x - 0.3, x + 0.3, z - 0.3, z + 0.3, 4.2); }
    k.b(lit('#b8943a'), -5.98, -5.92, 1.5, 2.8, -3.6, -1.6); k.b(lit('#4a6a5a'), -5.92, -5.9, 1.62, 2.68, -3.48, -1.72); k.b(lit('#8a9a6a'), -5.9, -5.89, 1.62, 2.0, -3.48, -1.72);
    chair(k, -2.9, -2.6, 1.1, lit('#3a5a7a'), 'hl0', 0, true); chair(k, 2.5, -1.9, -1.2, lit('#7a3a2a'), 'hl1', 0, true); chair(k, -4.6, 0.6, Math.PI / 2, lit('#3a5a7a'), null, 0, true);
    k.light(0, 3.8, -2.4, '#fff4d0', 30, 14);
  });

  // ============ 18. 야간의 창가 (여름 저녁) ============
  set(18, k => {
    ground(k, mat('#1c2a1e')); const y0 = 0.45;
    // 밤의 현관: 천장등 하나가 흰 판벽과 두 사람을 차갑게 비춘다
    k.solid(mat('#8a8a7c'), -7, 6, 0, y0, -3, 0.4); k.b(lit('#a8a898'), -7, 6, y0, y0 + 0.02, -3, 0.4);
    k.b(lit('#e9e8d8'), -7, 6, y0, 3.5, -3.2, -3); k.col(-7, 6, -3.2, -3, 9); for (let y = y0 + 0.2; y < 3.5; y += 0.22) k.b(lit('#d4d3c2'), -7, 6, y, y + 0.02, -3, -2.98);
    k.b(lit('#f2f0d8'), -7.2, 6.2, 3.5, 3.62, -3, 0.6); k.b(mat('#2a2c28'), -7.4, 6.4, 3.62, 3.9, -3.2, 0.8); k.solid(mat('#3a3c38'), -8, 7, 3.9, 9, -11, -3);
    for (const x of [-7, -1.4, 6]) { k.b(lit('#f0efdf'), x - 0.1, x + 0.1, y0, 3.5, 0.2, 0.4); k.col(x - 0.1, x + 0.1, 0.2, 0.4, 3.5); }
    k.b(lit('#e6e5d4'), 5.85, 6, y0, y0 + 1.05, -3, 0.4); k.col(5.85, 6, -3, 0.4, y0 + 1.1);
    // 문(커튼 친 유리)과 차양 내린 창
    k.b(lit('#5a5a50'), -4.7, -3.3, y0, 2.9, -3, -2.95); k.b(lit('#f2ecc0'), -4.45, -3.55, 1.5, 2.6, -2.95, -2.93); k.b(lit('#d8d2a8'), -4.0, -3.98, 1.5, 2.6, -2.93, -2.92);
    k.b(lit('#f0efdf'), 0.5, 2.3, 1.2, 2.9, -3, -2.95); k.b(lit('#e0c860'), 0.65, 2.15, 1.35, 2.75, -2.95, -2.93); k.b(lit('#3a3428'), 0.65, 2.15, 1.35, 1.7, -2.93, -2.92);
    ball(k, glow('#ffffff'), 2.6, 3.42, -1.2, 0.16, 1, 0.5, 1);
    for (let i = 0; i < 3; i++) k.solid(mat('#8a8a7c'), -3, -0.2, 0, y0 - 0.15 * (i + 1), 0.4 + i * 0.3, 0.7 + i * 0.3);
    k.light(2.6, 3.0, -0.9, '#f4f8e8', 9, 9);
    for (let i = 0; i < 16; i++) tree(k, -40 + r() * 80, 12 + r() * 30, 4 + r() * 2, 3 + r() * 2.4, mat('#101c14')); for (let i = 0; i < 400; i++) { const x = -20 + r() * 40, z = 0.8 + r() * 14; k.b(mat('#24382a'), x, x + 0.05, 0, 0.15 + r() * 0.25, z, z + 0.05); }
  });

  // ============ 19. 어둠 속의 집 (해 질 녘의 집) ============
  set(19, k => {
    ground(k, mat('#2a3028'), 260);
    // 석회석 아파트의 꼭대기 층: 불 켜진 창과 꺼진 창
    const st = mat('#a8a48e'), sd = mat('#8a8672');
    k.solid(st, -22, 8, 0, 18, -14, -2);
    wins(k, 'x', -2, 1, -21, 7, 13.2, 9, 1.5, 2.6, { m: M.winD, trim: sd, pick: i => [null, lum('#d8bc62'), null, null, lum('#c8a850'), lum('#e0c878'), null, lum('#b89848'), null][i], shade: i => [[mat('#6a7a5a'), 0.5], [lum('#dccd88'), 0.4], null, [mat('#b8b08a'), 0.7], null, [lum('#e2d69c'), 0.3], [mat('#6a7a5a'), 0.3], null, [mat('#b8b08a'), 0.5]][i] });
    wins(k, 'x', -2, 1, -21, 7, 8.6, 9, 1.5, 2.6, { m: M.winD, trim: sd, pick: i => i === 3 ? lum('#b89848') : null });
    k.b(lit('#3a2c2a'), -4.6, -4.1, 13.2, 14.5, -1.96, -1.93); ball(k, lit('#3a2c2a'), -4.35, 14.7, -1.94, 0.2);                               // 창가의 사람 그림자
    k.b(sd, -22.5, 8.5, 17.2, 18, -14.5, -1.4); k.b(st, -22.3, 8.3, 16.6, 17.2, -14.3, -1.7); for (let x = -22; x < 8; x += 0.7) k.b(sd, x, x + 0.3, 16.2, 16.6, -2, -1.75); k.b(sd, -22.2, 8.2, 12.4, 12.7, -2, -1.8);
    for (const x of [-18, -8, 2]) k.b(mat('#6e2c22'), x, x + 1.6, 18, 20.4, -9, -7.6);
    wins(k, 'z', 8, 1, -13, -3, 13.2, 3, 1.5, 2.6, { m: M.winD, trim: sd, pick: i => i === 1 ? lum('#c8a850') : null });
    // 오른쪽: 공원으로 오르는 계단과 불 켜진 가로등
    for (let i = 0; i < 12; i++) k.solid(mat('#8a8672'), 12 + i * 0.9, 12.9 + i * 0.9, 0, 0.4 + i * 0.62, -12, -4);
    k.solid(mat('#3a4a34'), 22.8, 80, 0, 7.8, -60, 10); k.b(mat('#7a7664'), 11.6, 12, 0, 1.2, -12, -4);
    cyl(k, M.greenD, 17, 3.4, -3.4, 0.07, 5.2, 8); ball(k, glow('#fff0b0'), 17, 8.9, -3.4, 0.32);
    // 지붕 너머로 솟은 검은 숲
    for (let i = 0; i < 60; i++) { const x = -70 + r() * 150, z = -20 - r() * 50; tree(k, x, z, 12 + r() * 6, 6 + r() * 4, mat(['#18261c', '#1c2e22', '#142018'][i % 3]), mat('#1a1a18')); }
    for (let i = 0; i < 14; i++) tree(k, 26 + r() * 50, -40 + r() * 46, 11 + r() * 4, 4 + r() * 3, mat('#1c2e22'), mat('#1a1a18'));
    // 마주 보는 자리 (길 건너 건물의 위층)
    k.col(-10, 6, 16, 22, 11, { nocam: true }); k.b(mat('#3a3c38'), -10, 6, 10.6, 11, 16, 22);
    k.light(17, 8.4, -3.0, '#fff0b0', 40, 16);
  });

  return W;
}
