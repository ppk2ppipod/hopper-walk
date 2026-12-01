// 호퍼의 밤 — 소리
// 잠들기 위한 앱이라, 귀에 걸리는 소리는 쓰지 않는다: 일정하게 깔리는 웅 소리, 두두두 이어지는 소리(타자기·열차·영사기·발소리),
// 위잉 하고 지나가는 소리(차·고가 열차·기적·풀벌레). 남은 현장음은 옅은 바람과 아주 가끔 나는 작은 소리뿐이다.
// 음악: 새벽 두 시의 느린 재즈 발라드. 낮게 걷는 콘트라베이스, 드문드문 놓이는 피아노 화음, 브러시로 쓰는 스네어, 멀리서 들려오는 약음기 낀 트럼펫.
// 현장음: 그림마다 다르다 — 식당의 형광등과 찻잔, 영사기, 타자기, 벽시계, 고가 열차의 덜컹임, 풀벌레, 먼 종소리 … (새소리는 없다)
const PROFILES = {
  //            도시의 웅웅  바람   잎새   웅성   형광등  풀벌레  영사기  열차    [소리, 평균 간격(초), 고정 간격?]
  diner:     { hum: 0,    wind: 0,    leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [['cup', 28]] },
  cafe:      { hum: 0,    wind: 0,    leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [['cup', 32], ['chair', 60]] },
  nightcity: { hum: 0,    wind: .012, leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [] },
  theatre:   { hum: 0,    wind: 0,    leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,    train: 0,  ev: [] },
  office:    { hum: 0,    wind: 0,    leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [['paper', 34]] },
  room:      { hum: 0,    wind: 0,    leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [['paper', 40]] },
  railroad:  { hum: 0,    wind: .030, leaf: .008, crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [] },
  country:   { hum: 0,    wind: .020, leaf: .020, crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [] },
  cityday:   { hum: 0,    wind: .010, leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [] },
  nightroom: { hum: 0,    wind: .008, leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [['pianoKey', 22], ['paper', 36]] },
  eltrain:   { hum: 0,    wind: 0,    leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,    ev: [] },
  morning:   { hum: 0,    wind: .012, leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [['bellFar', 90]] },
  lobby:     { hum: 0,    wind: 0,    leaf: 0,    crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [['paper', 34], ['ding', 80], ['chair', 70]] },
  duskcity:  { hum: 0,    wind: .014, leaf: .008, crowd: 0,    buzz: 0,    cricket: 0,    proj: 0,   train: 0,   ev: [] },
};
// 화음: [베이스 음, 피아노 화음(뿌리음을 뺀 재즈 보이싱), 선율이 고를 음들]
const BARS = [
  [38, [53, 57, 60, 64], [69, 72, 74, 76, 77]], [43, [53, 59, 64], [71, 74, 76, 77, 79]], [36, [52, 55, 59, 62], [67, 71, 72, 74, 76]], [33, [55, 58, 61, 64], [69, 70, 73, 76, 79]],
  [38, [53, 57, 60, 64], [69, 72, 74, 76, 77]], [43, [53, 59, 64], [71, 74, 76, 77, 79]], [36, [52, 55, 59, 62], [67, 71, 72, 74, 76]], [36, [52, 57, 59, 62], [67, 69, 71, 74]],
  [41, [52, 57, 60], [69, 72, 76, 77, 79]], [35, [57, 62, 65], [69, 71, 74, 77]], [40, [56, 62, 67], [68, 71, 74, 76, 79]], [33, [55, 59, 60, 64], [69, 72, 74, 76]],
];
const hz = m => 440 * Math.pow(2, (m - 69) / 12), BEAT = 1.08;

export class Sound {
  constructor() { this.ctx = null; this.muted = false; this.t = 0; this.evT = {}; this.amb = null; this.vol = { master: 0.9, music: 1, amb: 1 }; }
  // 음량: master(전체) · music(음악) · amb(현장음), 각각 0~1.5
  setVol(k, v) { this.vol[k] = v; if (!this.ctx) return; const t = this.ctx.currentTime; if (k === 'master') this.master.gain.setTargetAtTime(this.muted ? 0 : v, t, 0.08); if (k === 'amb') this.fx.gain.setTargetAtTime(v, t, 0.08); }
  start() {
    if (this.ctx) { this.ctx.resume(); return; }
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
    const c = this.ctx = new C();
    this.master = c.createGain(); this.master.gain.value = this.muted ? 0 : this.vol.master; this.master.connect(c.destination);
    const len = c.sampleRate * 3, buf = c.createBuffer(1, len, c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    this.noise = buf;
    const rv = c.createConvolver(), il = c.sampleRate * 2.8, ib = c.createBuffer(2, il, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const x = ib.getChannelData(ch); for (let i = 0; i < il; i++) x[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / il, 3.0); }
    rv.buffer = ib; const wet = c.createGain(); wet.gain.value = 0.45; const rvHp = c.createBiquadFilter(); rvHp.type = 'highpass'; rvHp.frequency.value = 220; rv.connect(rvHp).connect(wet).connect(this.master); this.rev = rv;
    this.fx = c.createGain(); this.fx.gain.value = this.vol.amb; this.fx.connect(this.master); const fxSend = c.createGain(); fxSend.gain.value = 0.3; this.fx.connect(fxSend).connect(rv);
    const loop = (type, freq, q) => { const s = c.createBufferSource(); s.buffer = buf; s.loop = true; const f = c.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; const g = c.createGain(); g.gain.value = 0; s.connect(f).connect(g).connect(this.fx); s.start(0, Math.random() * 2); return { g, f }; };
    this.L = { hum: loop('lowpass', 130, 0.7), wind: loop('lowpass', 380, 0.5), leaf: loop('highpass', 3400, 0.3), crowd: loop('bandpass', 480, 0.7), train: loop('bandpass', 420, 0.8) };
    // 형광등의 낮은 웅 소리
    { const o = c.createOscillator(), o2 = c.createOscillator(), g = c.createGain(), f = c.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = 120; o2.type = 'sine'; o2.frequency.value = 60; f.type = 'lowpass'; f.frequency.value = 900; g.gain.value = 0; o.connect(f); o2.connect(f); f.connect(g).connect(this.fx); o.start(); o2.start(); this.L.buzz = { g }; }
    // 풀벌레: 가늘게 떨리는 높은 소리
    { const o = c.createOscillator(), a1 = c.createGain(), a2 = c.createGain(), g = c.createGain(), l1 = c.createOscillator(), l2 = c.createOscillator(), g1 = c.createGain(), g2 = c.createGain(); o.frequency.value = 4300; a1.gain.value = 0.5; a2.gain.value = 0.6; l1.type = 'square'; l1.frequency.value = 27; g1.gain.value = 0.5; l2.frequency.value = 0.7; g2.gain.value = 0.4; l1.connect(g1).connect(a1.gain); l2.connect(g2).connect(a2.gain); g.gain.value = 0; o.connect(a1).connect(a2).connect(g).connect(this.fx); o.start(); l1.start(); l2.start(); this.L.cricket = { g }; }
    // 영사기: 필름이 돌아가는 잘게 떨리는 소리
    { const s = c.createBufferSource(); s.buffer = buf; s.loop = true; const f = c.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 1600; f.Q.value = 1.2; const a = c.createGain(); a.gain.value = 0.5; const l = c.createOscillator(); l.type = 'square'; l.frequency.value = 24; const lg = c.createGain(); lg.gain.value = 0.5; l.connect(lg).connect(a.gain); const g = c.createGain(); g.gain.value = 0; s.connect(f).connect(a).connect(g).connect(this.fx); s.start(); l.start(); this.L.proj = { g }; }
    this.cur = {}; for (const n in this.L) this.cur[n] = 0;
    // 음악: 옆방에서 들려오는 듯 살짝 어둡게
    this.music = c.createGain(); this.music.gain.value = 0;
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 3400; lp.Q.value = 0.3;
    this.musicIn = c.createGain(); this.musicIn.connect(lp); lp.connect(this.music); const mSend = c.createGain(); mSend.gain.value = 0.7; lp.connect(mSend).connect(rv);
    this.bassIn = c.createGain(); this.bassIn.connect(this.music);   // 베이스는 잔향을 거치지 않는다 (낮은 음이 번져 웅웅거리지 않게)
    this.music.connect(this.master);
    this.nextBar = c.currentTime + 1.5; this.bar = 0; this.rest = 0;
  }
  setMuted(m) { this.muted = m; if (this.master) this.master.gain.setTargetAtTime(m ? 0 : this.vol.master, this.ctx.currentTime, 0.1); }

  // ---------- 악기 ----------
  _env(t, a, vol, dur, dest) { const g = this.ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + a); g.gain.exponentialRampToValueAtTime(0.0004, t + dur); g.connect(dest); return g; }
  _osc(type, f, t, dur, dest, v = 1, det = 0) { const c = this.ctx, o = c.createOscillator(); o.type = type; o.frequency.value = f; o.detune.value = det; if (v === 1) o.connect(dest); else { const og = c.createGain(); og.gain.value = v; o.connect(og).connect(dest); } o.start(t); o.stop(t + dur + 0.05); return o; }
  _piano(m, t, vol, dest = this.musicIn) { const f = hz(m), g = this._env(t, 0.012, vol, 4.2, dest); this._osc('sine', f, t, 4.2, g, 1); this._osc('sine', f * 2, t, 2.2, g, 0.22); this._osc('triangle', f, t, 1.2, g, 0.18, 4); }
  _bass(m, t, vol, dur = 0.9) { const f = hz(m), g = this._env(t, 0.02, vol * 0.6, dur, this.bassIn); this._osc('sine', f, t, dur, g, 1); this._osc('triangle', f, t, dur * 0.6, g, 0.35); this._osc('sine', f * 2, t, dur * 0.3, g, 0.12); }
  _brush(t, vol, long) { const c = this.ctx, s = c.createBufferSource(); s.buffer = this.noise; const f = c.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = long ? 3600 : 5200; f.Q.value = 0.7; const g = c.createGain(), d = long ? 0.55 : 0.12; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + (long ? 0.22 : 0.01)); g.gain.exponentialRampToValueAtTime(0.0004, t + d); s.connect(f).connect(g).connect(this.musicIn); s.start(t, Math.random() * 2); s.stop(t + d + 0.05); }
  _horn(m, t, dur, vol) {      // 약음기를 낀 트럼펫: 코맹맹이 같은 좁은 음색, 음 끝에서 떨린다
    const c = this.ctx, f = hz(m), g = c.createGain(), bp = c.createBiquadFilter(), bp2 = c.createBiquadFilter();
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.09); g.gain.linearRampToValueAtTime(vol * 0.75, t + dur * 0.6); g.gain.linearRampToValueAtTime(0, t + dur + 0.2);
    bp.type = 'bandpass'; bp.frequency.value = 1500; bp.Q.value = 3.2; bp2.type = 'peaking'; bp2.frequency.value = 2600; bp2.gain.value = 6; bp2.Q.value = 2;
    bp.connect(bp2).connect(g).connect(this.musicIn);
    const o = this._osc('sawtooth', f, t, dur + 0.25, bp, 1); o.frequency.setValueAtTime(f * 0.985, t); o.frequency.linearRampToValueAtTime(f, t + 0.08);
    const vib = c.createOscillator(), vg = c.createGain(); vib.frequency.value = 5.2; vg.gain.setValueAtTime(0, t); vg.gain.setValueAtTime(0, t + dur * 0.45); vg.gain.linearRampToValueAtTime(7, t + dur); vib.connect(vg).connect(o.detune); vib.start(t); vib.stop(t + dur + 0.3);
  }
  _music() {
    const c = this.ctx;
    if (this.nextBar < c.currentTime - 1) this.nextBar = c.currentTime + 0.3;
    while (this.nextBar < c.currentTime + 0.5) {
      const [bass, chord, mel] = BARS[this.bar % BARS.length], nx = BARS[(this.bar + 1) % BARS.length][0], t = this.nextBar, R = Math.random;
      // 베이스: 첫 박과 셋째 박, 넷째 박에는 가끔 다음 화음으로 걸어 들어간다
      this._bass(bass, t, 0.11); this._bass(bass + 7, t + BEAT * 2, 0.085, 0.8);
      if (R() < 0.45) this._bass(nx + (R() < 0.5 ? 1 : -1), t + BEAT * 3 + BEAT * 0.02, 0.07, 0.6);
      // 피아노: 화음을 살짝 흩어 누르고, 가끔 한 번 더 짚는다
      chord.forEach((m, i) => this._piano(m, t + 0.05 + i * 0.035 + R() * 0.02, 0.030 + R() * 0.008));
      if (R() < 0.4) chord.slice(1).forEach((m, i) => this._piano(m, t + BEAT * (R() < 0.5 ? 2.66 : 1.66) + i * 0.02, 0.018));
      // 브러시: 둘째·넷째 박을 쓸고, 스윙으로 가볍게 친다
      for (let b = 0; b < 4; b++) { this._brush(t + b * BEAT, b % 2 ? 0.014 : 0.008, true); if (b % 2) this._brush(t + b * BEAT + BEAT * 0.66, 0.007, false); }
      // 트럼펫: 대개는 쉬고, 불 때는 몇 음만 길게
      if (this.rest > 0) this.rest--; else if (R() < 0.5) {
        let ft = t + BEAT * (R() < 0.5 ? 0.66 : 1.33), k = (R() * mel.length) | 0; const n = 2 + ((R() * 3) | 0);
        for (let i = 0; i < n; i++) { const last = i === n - 1, dd = last ? BEAT * (1.4 + R() * 1.2) : BEAT * (R() < 0.5 ? 0.66 : 1.0); this._horn(mel[k] - 12, ft, dd * 0.94, 0.036); ft += dd; k = Math.max(0, Math.min(mel.length - 1, k + [-2, -1, -1, 1, 1][(R() * 5) | 0])); if (ft > t + BEAT * 4.4) break; }
        this.rest = 1 + ((R() * 2) | 0);
      }
      this.nextBar += BEAT * 4; this.bar++;
    }
  }

  // ---------- 현장음 조각 ----------
  _tone(f0, f1, t, dur, vol, type = 'sine', dest = this.fx) { const c = this.ctx, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + Math.min(0.03, dur * 0.3)); g.gain.exponentialRampToValueAtTime(0.0004, t + dur); o.connect(g).connect(dest); o.start(t); o.stop(t + dur + 0.05); return o; }
  _burst(t, dur, vol, type, freq, q = 1, attack = 0.01) { const c = this.ctx, s = c.createBufferSource(); s.buffer = this.noise; const f = c.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; const g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + attack); g.gain.exponentialRampToValueAtTime(0.0004, t + dur); s.connect(f).connect(g).connect(this.fx); s.start(t, Math.random() * 2); s.stop(t + dur + 0.05); return f; }
  _bellTone(f, t, vol, dur) { for (const [r, v] of [[0.5, 0.5], [1, 1], [1.19, 0.5], [1.5, 0.4], [2, 0.35], [2.74, 0.2]]) { const g = this._env(t, 0.008, vol * v, dur / Math.sqrt(r), this.fx); this._osc('sine', f * r, t, dur, g); } }
  ev(name) {
    const c = this.ctx, t = c.currentTime + 0.05, R = Math.random;
    switch (name) {
      case 'cup': this._tone(2100 + R() * 500, 2000, t, 0.25, 0.012); this._tone(3300, 3200, t + 0.005, 0.18, 0.006); this._burst(t, 0.03, 0.01, 'highpass', 3000, 0.5, 0.002); break;
      case 'spoon': for (let i = 0; i < 3; i++) this._tone(3000 + R() * 600, 2900, t + i * 0.16, 0.12, 0.006); break;
      case 'chair': this._burst(t, 0.3, 0.014, 'bandpass', 240, 3, 0.05); break;
      case 'car': { const f = this._burst(t, 5, 0.03, 'lowpass', 180, 0.8, 2.2); f.frequency.linearRampToValueAtTime(520, t + 2.2); f.frequency.linearRampToValueAtTime(160, t + 5); break; }
      case 'carFar': this._burst(t, 6, 0.012, 'lowpass', 220, 0.8, 3); break;
      case 'el': { const f = this._burst(t, 7, 0.035, 'lowpass', 150, 1, 3); f.frequency.linearRampToValueAtTime(300, t + 3); for (let i = 0; i < 12; i++) this._burst(t + 1.2 + i * 0.36, 0.07, 0.012 * Math.sin((i + 1) / 13 * Math.PI), 'bandpass', 900, 3, 0.004); break; }
      case 'steps': { const n = 5 + (R() * 6 | 0), v = 0.006 + R() * 0.008; for (let i = 0; i < n; i++) this._burst(t + i * 0.56, 0.06, v * (1 - i / n * 0.5), 'bandpass', 1500, 2, 0.004); break; }
      case 'siren': { const o = this._tone(520, 520, t, 7, 0.006, 'triangle'); for (let i = 0; i < 7; i++) { o.frequency.linearRampToValueAtTime(760, t + i + 0.5); o.frequency.linearRampToValueAtTime(520, t + i + 1); } break; }
      case 'horn': this._tone(392, 390, t, 0.5, 0.010, 'square'); this._tone(494, 492, t, 0.5, 0.008, 'square'); break;
      case 'film': { const m = [57, 60, 64, 65, 69][(R() * 5) | 0]; for (const d of [0, 7, 16]) { const g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.008, t + 1.5); g.gain.linearRampToValueAtTime(0, t + 5); const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 900; f.connect(g).connect(this.fx); this._osc('sawtooth', hz(m + d), t, 5, f, 1, R() * 10 - 5); } break; }
      case 'cough': this._burst(t, 0.14, 0.012, 'bandpass', 700, 1.5, 0.01); this._burst(t + 0.22, 0.12, 0.009, 'bandpass', 620, 1.5, 0.01); break;
      case 'type': { let s = t; for (let i = 0, n = 6 + (R() * 14 | 0); i < n; i++) { this._burst(s, 0.035, 0.009, 'bandpass', 2400 + R() * 900, 4, 0.002); s += 0.11 + R() * 0.16; } if (R() < 0.5) { this._tone(2400, 2380, s + 0.1, 0.6, 0.010); this._burst(s + 0.35, 0.35, 0.012, 'bandpass', 900, 1.2, 0.05); } break; }
      case 'paper': this._burst(t, 0.35, 0.010, 'highpass', 2600, 0.5, 0.08); if (R() < 0.5) this._burst(t + 0.4, 0.25, 0.008, 'highpass', 3200, 0.5, 0.05); break;
      case 'tick': this._burst(t, 0.025, 0.010, 'bandpass', (this._tk = !this._tk) ? 2100 : 1700, 6, 0.002); break;
      case 'ding': this._bellTone(1568, t, 0.008, 1.6); break;
      case 'pianoKey': this._piano([64, 67, 69, 72, 76][(R() * 5) | 0], t, 0.03, this.fx); if (R() < 0.3) this._piano(60, t + 0.5, 0.02, this.fx); break;
      case 'clack': for (const d of [0, 0.11]) { this._burst(t + d, 0.06, 0.022, 'bandpass', 520, 2.5, 0.004); this._burst(t + d, 0.04, 0.008, 'bandpass', 2200, 3, 0.003); } break;
      case 'screech': { const o = this._tone(2600, 2200, t, 1.6, 0.004, 'sawtooth'); o.frequency.linearRampToValueAtTime(3000, t + 0.8); break; }
      case 'whistleFar': for (const f of [311, 370, 466]) this._tone(f, f * 0.99, t, 3.2, 0.006, 'triangle'); break;
      case 'bird': for (let i = 0, n = 2 + (R() * 3 | 0); i < n; i++) { const f = 2400 + R() * 1400; this._tone(f, f * 1.3, t + i * 0.13, 0.08, 0.010); } break;
      case 'sparrow': for (let i = 0, n = 1 + (R() * 4 | 0); i < n; i++) { const f = 3200 + R() * 1200; this._tone(f, f * 0.8, t + i * 0.11, 0.06, 0.009); } break;
      case 'pigeon': for (let i = 0; i < 3; i++) this._tone(330, 290, t + i * 0.42, 0.3, 0.008); break;
      case 'whip': this._tone(1500, 1900, t, 0.16, 0.009); this._tone(1700, 1300, t + 0.22, 0.14, 0.008); this._tone(1500, 2400, t + 0.42, 0.22, 0.010); break;
      case 'dogFar': for (let i = 0, n = 2 + (R() * 2 | 0); i < n; i++) { this._tone(420, 300, t + i * 0.45, 0.16, 0.008, 'sawtooth'); this._burst(t + i * 0.45, 0.14, 0.006, 'bandpass', 900, 2); } break;
      case 'bellFar': for (let i = 0; i < 4; i++) this._bellTone(262, t + i * 1.9, 0.012, 5); break;
    }
  }
  bell() { if (this.ctx) this.ev('bellFar'); }
  step(surface) {
    if (!this.ctx) return; const t = this.ctx.currentTime;
    const P = { stone: [1700, 1.6, 0.10, 0.07], wood: [700, 0.9, 0.10, 0.12], grass: [520, 0.8, 0.06, 0.08], carpet: [320, 0.6, 0.05, 0.09] }[surface] || [1700, 1.6, 0.10, 0.07];
    this._burst(t, P[3], P[2], 'bandpass', P[0], P[1], 0.004);
  }
  thud() { if (!this.ctx) return; this._tone(80, 55, this.ctx.currentTime, 0.18, 0.2); }
  pluck() { if (!this.ctx) return; const t = this.ctx.currentTime; this._piano(72, t, 0.05, this.fx); this._piano(76, t + 0.1, 0.04, this.fx); }
  update(dt, s) {
    if (!this.ctx) return;
    this.t += dt;
    const ct = this.ctx.currentTime, P = PROFILES[s.amb] || PROFILES.nightcity, t = this.t;
    if (s.amb !== this.amb) { this.amb = s.amb; this.evT = {}; for (const [n, every, fixed] of P.ev) this.evT[n] = t + (fixed ? every : 1.5 + Math.random() * every * 0.6); }
    const k = Math.min(1, dt * 0.9), mod = { hum: 0.85 + 0.15 * Math.sin(t * 0.21), wind: 0.75 + 0.35 * Math.sin(t * 0.23) + 0.2 * Math.sin(t * 0.61), leaf: 0.55 + 0.45 * Math.sin(t * 0.31 + 1) * Math.sin(t * 0.13), crowd: 0.7 + 0.3 * Math.sin(t * 0.9) * Math.sin(t * 0.21 + 1), buzz: 1, cricket: 1, proj: 1, train: 0.8 + 0.2 * Math.sin(t * 1.7) };
    for (const n in this.L) { this.cur[n] += ((P[n] || 0) - this.cur[n]) * k; this.L[n].g.gain.setTargetAtTime(Math.max(0, this.cur[n] * mod[n]), ct, 0.25); }
    this.L.wind.f.frequency.setTargetAtTime(300 + 170 * Math.sin(t * 0.17), ct, 0.5);
    for (const [n, every, fixed] of P.ev) if (t > this.evT[n]) { this.ev(n); this.evT[n] = fixed ? this.evT[n] + every : t + every * (0.6 + Math.random() * 0.9); }
    this.music.gain.setTargetAtTime(0.7 * this.vol.music, ct, 0.3);
    this._music();
  }
}
