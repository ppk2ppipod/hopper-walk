import * as THREE from 'three';
import { makeHuman } from './human.js';
import { S } from './world.js';

// 호퍼의 그림 속 사람들. 서로 가까이 있어도 말이 없고, 저마다 제 생각에 잠겨 있다.
const P = (name, look, beh, lines, extra = {}) => ({ name, look, day: beh, night: beh, lines: { day: lines, night: lines }, ...extra });
const A = (i, x, z) => [S[i].x + x, S[i].z + z];
const stand = (i, x, z, face, y) => ({ kind: 'stand', at: A(i, x, z), face, y });
const seat = id => ({ kind: 'seat', seat: id });
const suit = (c = '#2a2e36', hc = '#3a3630') => ({ coat: c, pants: c, shirt: '#c4bda6', hat: 'fedora', hatColor: hc, hair: '#2a2420', skin: '#e2b490' });
export const NPC_DEFS = [
  // 0. 밤을 지새우는 사람들
  P('등을 보인 남자', suit('#2c3238', '#3a3a3c'), seat('nh0'), ['…', '커피가 식었군. 한 잔 더 시킬까.'], { pose: { sx: 0.2, hx: -0.14, ar: -0.25, er: -0.6, al: -0.25, el: -0.6 } }),
  P('중절모의 남자', suit('#2a3040', '#35363c'), seat('nh1'), ['늦었지. 그래도 아직 집에 갈 마음은 없어.', '…'], { pose: { sx: 0.12, ar: -0.25, er: -0.6, al: -0.2, el: -0.5, hx: -0.06 } }),
  P('붉은 옷의 여인', { dress: '#b8322a', hair: '#b85a2a', skin: '#f0c8a8' }, seat('nh2'), ['이 시간엔 여기만 불이 켜져 있어요.', '…'], { pose: { sx: 0.1, ar: -0.35, er: -0.95, al: -0.15, el: -0.45, hx: -0.2 } }),
  P('흰 옷의 점원', { coat: '#c9c2ac', pants: '#b4ad98', shirt: '#c9c2ac', hat: 'cap', hatColor: '#d2ccb8', hair: '#a8782e', skin: '#cf9a76' }, stand(0, 6.5, -3.15, -2.2, 0.14), ['뭘로 드릴까요? 커피는 방금 내렸습니다.', '이 시간 손님들은 다들 말이 없으세요.'], { pose: { ptilt: 0.3, sx: 0.34, hx: 0.28, ar: -0.75, er: -0.55, al: -0.7, el: -0.5 } }),
  // 1. 오토맷
  P('초록 외투의 여인', { dress: '#2f4a38', hat: 'cloche', hatColor: '#c8a23c', hair: '#4a3020', skin: '#e2bea0' }, seat('au0'), ['…', '커피 한 잔이면 한참 앉아 있을 수 있거든요.'], { pose: { sx: 0.1, hx: -0.3, ar: -0.22, er: -0.75, al: 0.1, el: 0.25 } }),
  // 2. 밤의 창문
  P('창 안의 여인', { dress: '#e8a8a0', hair: '#b8703a', skin: '#f0c8a8' }, stand(2, 0.7, -4.7, Math.PI, 4), ['…']),
  // 3. 뉴욕의 영화관
  P('안내원', { dress: '#2c4a8a', hair: '#8a5a22', skin: '#e8c0a0' }, stand(3, 3.9, -1.9, -1.2), ['…영화요? 수백 번은 봤어요.', '불이 켜질 때까지 여기 서 있는 게 제 일이에요.']),
  P('관객', suit('#22262c', '#2a2c30'), seat('ny0'), ['쉿.']),
  P('관객', { dress: '#3a3040', hat: 'bonnet', hatColor: '#2a2430', hair: '#3a2a20', skin: '#e8c0a0' }, seat('ny1'), ['…']),
  // 5. 뉴욕의 사무실
  P('책상의 남자', { coat: '#3a3c40', pants: '#2c2e32', shirt: '#c4bda6', hair: '#2a2420', skin: '#e2b490' }, seat('of0'), ['이 서류만 보고 가지.', '…']),
  P('서류함 앞의 여인', { dress: '#2c4a9a', hair: '#2a1c18', skin: '#f0c8a8' }, stand(5, -0.95, -3.0, 1.75), ['찾으시는 서류가 이것인가요?', '…벌써 열 시네요.']),
  // 6. 호텔 방
  P('침대 가의 여인', { dress: '#e8a090', hair: '#3a2a20', skin: '#f0c8a8' }, seat('hr0'), ['…', '내일 아침 기차 시간을 보고 있었어요.']),
  // 7. 밤의 그림자
  P('밤길의 남자', suit('#1c1e22', '#24262a'), { kind: 'patrol', path: [A(7, -14, 1.8), A(7, 1.6, 0.4)], wait: 4, slow: 0.7 }, ['…']),
  // 9. 주유소
  P('주유소 주인', { coat: '#3a3a44', pants: '#3a3a44', shirt: '#c4bda6', hair: '#6a5a4a', skin: '#e2b490' }, stand(9, 4.5, 1.25, -1.9), ['오늘은 차가 한 대도 안 지나가네요.', '해 지면 금방 어두워집니다. 숲이 바로 저기라.']),
  // 10. 맨해튼 브리지 루프
  P('홀로 걷는 남자', suit('#2a2c30', '#2e3034'), { kind: 'patrol', path: [A(10, -13, 2.2), A(10, 3, 2.2)], wait: 6, slow: 0.6 }, ['…']),
  // 11. 도시
  P('행인', suit('#1c1c20'), { kind: 'patrol', path: [A(11, -24, 0), A(11, 22, 0.6)], wait: 3 }, ['…']),
  P('행인', { dress: '#3a3038', hat: 'bonnet', hatColor: '#2a2430', hair: '#3a2a20', skin: '#e8c0a0' }, { kind: 'patrol', path: [A(11, 30, -1), A(11, -12, -1.4)], wait: 3 }, ['…']),
  // 12. 코너 살롱
  P('모퉁이의 남자', suit('#1e2024', '#26282c'), stand(12, -3, 0.2, 0.3), ['문 열려면 아직 멀었소.', '…']),
  P('모퉁이의 남자', suit('#2a2420', '#2a2622'), stand(12, -1.9, 0.5, -0.8), ['…']),
  P('모퉁이의 남자', suit('#22262c', '#2c2e32'), stand(12, 0.2, 0.9, 2.6), ['공장 굴뚝 연기 좀 보시오. 오늘도 바람이 서쪽이군.']),
  P('모퉁이의 여인', { dress: '#3a2a30', hat: 'bonnet', hatColor: '#2a2026', hair: '#3a2a20', skin: '#e8c0a0' }, stand(12, 3.6, 0.3, -2.4), ['…']),
  P('지나는 사람', suit('#2e2e34'), { kind: 'patrol', path: [A(12, -16, 1.8), A(12, 6.5, 1.6)], wait: 4, slow: 0.8 }, ['…']),
  // 13. 뉴욕의 방
  P('신문 읽는 남자', { coat: '#2a2c30', pants: '#2a2c30', shirt: '#c4bda6', hair: '#2a2420', skin: '#e2b490' }, seat('rn0'), ['…']),
  P('피아노 앞의 여인', { dress: '#b8322a', hair: '#2a1c18', skin: '#f0c8a8' }, seat('rn1'), ['…']),
  // 14. 케이프 코드의 저녁
  P('문간의 남자', { coat: '#c4bda6', pants: '#3a4a5a', shirt: '#c4bda6', hair: '#6a5a4a', skin: '#e2b490' }, seat('cc0'), ['이리 온. …저 녀석, 숲에서 무슨 소리를 들었나 봐요.', '…']),
  P('팔짱 낀 여인', { dress: '#1f4a44', hair: '#7a5a3a', skin: '#e8c0a0' }, stand(14, 6.7, -1.5, -1.3), ['…', '해가 짧아졌어요. 곧 가을이에요.']),
  // 15. 고가 열차의 밤
  P('열차의 남자', suit('#26282e', '#2c2e32'), seat('el0'), ['…']),
  P('열차의 여인', { dress: '#3a3a46', hat: 'bonnet', hatColor: '#4a3a40', hair: '#3a2a20', skin: '#f0c8a8' }, seat('el1'), ['…']),
  // 17. 호텔 로비
  P('앉아 있는 부인', { dress: '#a8322a', hat: 'bonnet', hatColor: '#2a3a5a', hair: '#c8c4b8', skin: '#eac8a8' }, seat('hl0'), ['차가 올 때가 됐는데…', '…']),
  P('서 있는 노신사', { coat: '#2a2c34', coatLong: true, pants: '#2a2c34', shirt: '#c4bda6', hair: '#c8c4b8', skin: '#e2b490' }, stand(17, -3.7, -3.3, 1.0), ['…', '시계만 자꾸 보게 되는군.']),
  P('책 읽는 여인', { dress: '#3a5a9a', hair: '#e0c070', skin: '#f2d0b4' }, seat('hl1'), ['…']),
  P('접수대의 직원', { coat: '#2a2a2e', pants: '#2a2a2e', shirt: '#c4bda6', hair: '#3a2c22', skin: '#e2b490' }, stand(17, 3.4, -7.6, 0), ['방 열쇠는 여기 있습니다.']),
  // 18. 여름 저녁
  P('현관의 소녀', { dress: '#e8a0a0', hair: '#b8703a', skin: '#f0c8a8' }, stand(18, 2.2, -1.3, 1.4, 0.45), ['…', '더워서 잠이 안 와요.']),
  P('현관의 청년', { coat: '#c4bda6', pants: '#3a4a6a', shirt: '#c4bda6', hair: '#5a4028', skin: '#e2b490' }, stand(18, 3.3, -1.2, -1.5, 0.45), ['…그래서 말인데.', '…']),
];

const tmp = new THREE.Vector3();
export class NPCs {
  constructor(scene, world) {
    this.W = world; this.list = [];
    for (const d of NPC_DEFS) {
      const h = makeHuman(d.look);
      scene.add(h.root);
      const n = { def: d, h, name: d.name, pos: new THREE.Vector3(), yaw: 0, path: [], beh: null, mode: 'idle', wait: 0, visible: false, talking: false, speed: (d.speed || 1.35), stuck: 0, seat: null, pi: 0, pace: 0.85 + Math.random() * 0.3, leg: 1, cur: 0, hesT: 5 + Math.random() * 14, hold: 0, ph: Math.random() * 9 };
      h.root.visible = false;
      this.list.push(n);
    }
    this.isNight = null;
  }
  get(name) { return this.list.find(n => n.name === name); }
  homeOf(n) {
    const b = n.def.day || n.def.night; let x = 0, z = 0;
    if (b) { const p = this.spotOf(b, n, true); x = p[0]; z = p[1]; }
    let best = this.W.doors[0], bd = 1e9;
    for (const d of this.W.doors) { const dd = Math.hypot(d.x - x, d.z - z); if (dd < bd) { bd = dd; best = d; } }
    return best;
  }
  spotOf(b, n, noRand) {
    const W = this.W;
    switch (b.kind) {
      case 'wander': { const k = noRand ? b.nodes[0] : b.nodes[(Math.random() * b.nodes.length) | 0]; n && (n.node = k); return W.graph.nodes[k]; }
      case 'seat': { const s = W.seats[b.seat]; return [s.x, s.z]; }
      case 'work': { const [x0, x1, z0, z1] = b.area; return noRand ? [(x0 + x1) / 2, (z0 + z1) / 2] : [x0 + Math.random() * (x1 - x0), z0 + Math.random() * (z1 - z0)]; }
      case 'kneel': case 'stand': return b.at;
      case 'patrol': return b.path[0];
      case 'follow': { const t = this.get(b.who); return t ? [t.pos.x + 1, t.pos.z] : [0, 0]; }
    }
    return [0, 0];
  }
  releaseSeat(n) { if (n.seat) { n.seat.occupant = null; n.seat = null; } }
  setNight(isNight, instant) {
    if (this.isNight === isNight) return;
    this.isNight = isNight;
    for (const n of this.list) {
      const b = isNight ? n.def.night : n.def.day;
      n.talking = false;
      this.releaseSeat(n);
      n.home = n.home || this.homeOf(n);
      if (instant || !n.visible) {
        if (!b) { n.visible = false; n.beh = null; n.h.root.visible = false; continue; }
        n.beh = b; n.visible = true; n.h.root.visible = true;
        if (instant) {
          const p = this.spotOf(b, n);
          n.pos.set(p[0], 0, p[1]); n.path = []; this.arrive(n);
          if (b.kind === 'wander') n.wait = Math.random() * 3;
        } else {
          n.pos.set(n.home.x, 0, n.home.z); n.path = this.routeTo(n, b);
        }
      } else {
        if (!b) { n.beh = { kind: 'home' }; n.path = this.W.route(n.pos.x, n.pos.z, n.home.x, n.home.z).concat([[n.home.fx, n.home.fz]]); n.mode = 'walk'; }
        else { n.beh = b; n.path = this.routeTo(n, b); }
      }
    }
    // 따라다니는 NPC는 대상 옆으로
    for (const n of this.list) if (n.beh && n.beh.kind === 'follow' && instant) { const t = this.get(n.beh.who); if (t) n.pos.set(t.pos.x + 0.8, 0, t.pos.z + 0.3); }
  }
  routeTo(n, b) {
    if (b.kind === 'follow') return [];
    const p = this.spotOf(b, n);
    if (b.kind === 'seat') { const s = this.W.seats[b.seat]; return this.W.route(n.pos.x, n.pos.z, s.x + Math.sin(s.th) * 0.8, s.z + Math.cos(s.th) * 0.8).concat([[s.x, s.z]]); }
    return this.W.route(n.pos.x, n.pos.z, p[0], p[1]);
  }
  arrive(n) {
    const b = n.beh; if (!b) return;
    n.path = [];
    switch (b.kind) {
      case 'seat': { const s = this.W.seats[b.seat]; if (s.occupant && s.occupant !== n) { n.mode = 'idle'; n.wait = 3; n.beh = { kind: 'wander', nodes: PLAZA }; return; } s.occupant = n; n.seat = s; n.pos.set(s.x, 0, s.z); n.yaw = s.th; n.mode = 'sit'; n.seatH = s.y; break; }
      case 'kneel': n.pos.set(b.at[0], 0, b.at[1]); n.yaw = b.face; n.mode = 'kneel'; break;
      case 'stand': n.pos.set(b.at[0], 0, b.at[1]); n.yaw = b.face; n.mode = b.anim || 'idle'; break;
      case 'work': n.mode = 'work'; n.wait = 6 + Math.random() * 8; break;
      case 'wander': n.mode = 'idle'; n.wait = (b.pause ? b.pause[0] + Math.random() * (b.pause[1] - b.pause[0]) : 2 + Math.random() * 5) * (Math.random() < 0.2 ? 2.6 : 1.25); break;
      case 'patrol': n.mode = 'idle'; n.wait = (b.wait ?? 2) * (0.8 + Math.random() * 1.7); break;
      case 'home': n.visible = false; n.h.root.visible = false; n.beh = null; break;
    }
  }
  next(n) {
    const b = n.beh, W = this.W;
    if (b.kind === 'wander') {
      let nb = W.graph.adj[n.node].filter(k => b.nodes.includes(k));
      const fresh = nb.filter(k => k !== n.prev); if (fresh.length) nb = fresh;   // 왔던 길로 곧장 되돌아가지 않게
      n.prev = n.node;
      const k = nb.length ? nb[(Math.random() * nb.length) | 0] : b.nodes[0];
      n.node = k; n.path = [W.graph.nodes[k].slice()];
    } else if (b.kind === 'work') {
      const [x0, x1, z0, z1] = b.area;
      n.path = [[Math.max(x0, Math.min(x1, n.pos.x + (Math.random() - 0.5) * 12)), Math.max(z0, Math.min(z1, n.pos.z + (Math.random() - 0.5) * 12))]];
    } else if (b.kind === 'patrol') {
      n.pi = (n.pi + 1) % b.path.length; n.path = [b.path[n.pi]];
    }
    n.mode = 'walk'; n.leg = 0.8 + Math.random() * 0.4;   // 걸음마다 빠르기가 조금씩 다르게
  }
  update(dt, player) {
    const W = this.W;
    for (const n of this.list) {
      if (!n.visible) continue;
      const dxp = player.pos.x - n.pos.x, dzp = player.pos.z - n.pos.z, dp = Math.hypot(dxp, dzp);
      let lookYaw = 0;
      if (n.talking) {
        if (n.mode === 'walk') n.mode = 'idle';
        const want = Math.atan2(dxp, dzp);
        if (n.mode !== 'sit' && n.mode !== 'kneel') n.yaw = lerpAng(n.yaw, want, dt * 6);
        else lookYaw = angDiff(want, n.yaw);
      } else if (n.beh && n.beh.kind === 'follow') {
        const t = this.get(n.beh.who);
        if (t && t.visible) {
          const o = n.beh.off, c = Math.cos(t.yaw), s = Math.sin(t.yaw);
          const tx = t.pos.x + o[0] * c + o[1] * s, tz = t.pos.z - o[0] * s + o[1] * c;
          const d = Math.hypot(tx - n.pos.x, tz - n.pos.z);
          if (d > 0.25) { const sp = Math.min(d * 2, 2.2); n.pos.x += (tx - n.pos.x) / d * sp * dt; n.pos.z += (tz - n.pos.z) / d * sp * dt; n.yaw = lerpAng(n.yaw, Math.atan2(tx - n.pos.x, tz - n.pos.z), dt * 5); n.mode = 'walk'; n.curSpeed = sp; }
          else { n.mode = 'idle'; n.yaw = lerpAng(n.yaw, t.yaw, dt * 3); }
        }
      } else if (n.path.length) {
        const [tx, tz] = n.path[0];
        const d = Math.hypot(tx - n.pos.x, tz - n.pos.z);
        // 느긋한 걸음: 천천히 출발·정지, 사람마다·걸음마다 다른 빠르기, 가끔 멈춰 서서 둘러보기
        n.ph += dt;
        const kid = n.speed > 2, seatLeg = n.beh && n.beh.kind === 'seat';
        let want = n.speed * 0.62 * (n.beh && n.beh.slow || 1) * n.pace * n.leg * (0.9 + 0.1 * Math.sin(n.ph * 0.7));
        if (n.path.length === 1) want *= Math.min(1, 0.4 + d / 1.6);
        if (n.hold > 0) { n.hold -= dt; want = 0; lookYaw = Math.sin(n.ph * 0.8) * 0.75; }
        else if (!kid && !seatLeg && d > 2) { n.hesT -= dt; if (n.hesT <= 0) { n.hold = 1.5 + Math.random() * 3.5; n.hesT = 9 + Math.random() * 22; } }
        n.cur += (want - n.cur) * Math.min(1, dt * 1.6);
        const sp = n.cur;
        n.curSpeed = sp; n.mode = sp > 0.1 ? 'walk' : 'idle';
        if (d < 0.35) { n.path.shift(); n.stuck = 0; if (!n.path.length) this.arrive(n); }
        else {
          const ox = n.pos.x, oz = n.pos.z;
          n.pos.x += (tx - n.pos.x) / d * sp * dt; n.pos.z += (tz - n.pos.z) / d * sp * dt;
          if (!(n.beh && n.beh.kind === 'seat' && n.path.length === 1)) { const by = (n.beh && n.beh.y != null ? n.beh.y : 0) + 0.5; W.resolve(n.pos, 0.3, W.support(n.pos.x, n.pos.z, by) + 0.01); }
          // 플레이어 피하기
          if (dp < 0.75) { n.pos.x -= dxp / dp * (0.75 - dp); n.pos.z -= dzp / dp * (0.75 - dp); }
          n.yaw = lerpAng(n.yaw, Math.atan2(tx - ox, tz - oz), dt * 3.6);
          const moved = Math.hypot(n.pos.x - ox, n.pos.z - oz);
          n.stuck = moved < sp * dt * 0.3 ? n.stuck + dt : 0;
          if (n.stuck > 2.5) { n.pos.x = tx; n.pos.z = tz; n.stuck = 0; }
        }
      } else if (n.beh) {
        n.wait -= dt; n.cur = 0; n.ph += dt;
        if (n.mode === 'idle' && n.talking) lookYaw = angDiff(Math.atan2(dxp, dzp), n.yaw);   // 호퍼의 사람들은 보는 이를 쳐다보지 않는다
        else if (n.mode === 'idle') lookYaw = Math.sin(n.ph * 0.09) * 0.08;   // 서 있을 때도 천천히 주위를 둘러본다
        if (n.wait <= 0 && ['wander', 'work', 'patrol'].includes(n.beh.kind)) this.next(n);
      }
      const ground = n.mode === 'sit' ? 0 : W.support(n.pos.x, n.pos.z, (n.beh && n.beh.y != null ? n.beh.y : 0) + 0.5);
      n.pos.y = n.mode === 'sit' ? 0 : ground;
      n.h.root.position.set(n.pos.x, n.mode === 'sit' ? (n.seatH - 0.5) * 0 + 0 : ground, n.pos.z);
      if (n.mode === 'sit') { n.h.root.position.y = n.seatH - 0.5 - 0.02 + 0; }
      n.h.body.rotation.y = n.yaw;
      const mode = n.talking && n.mode === 'idle' ? 'talk' : n.mode;
      n.h.update(dt, { mode, speed: n.curSpeed || 1.3, lookYaw, seatH: 0.52, pose: n.def.pose });
    }
  }
}
function angDiff(a, b) { let d = a - b; while (d > Math.PI) d -= Math.PI * 2; while (d < -Math.PI) d += Math.PI * 2; return d; }
export function lerpAng(a, b, k) { return a + angDiff(b, a) * Math.min(1, k); }
export { angDiff };
