// Die Zauberwesen: laden, zeichnen, bewegen. Gebaut werden sie in Welt/skripte/wesen.
import * as THREE from 'three';
import * as S from '../stoffe.js';
import { umriss } from './toon.js';
import { ARTEN } from './daten.js';

let J, B; const geos = {}, gesichter = {};
export async function ladeWesen() { const [j, b] = await Promise.all([fetch('daten/wesen.json').then(r => r.json()), fetch('daten/wesen.bin').then(r => r.arrayBuffer())]); J = j; B = b; }
export const mass = n => J[n];

function geometrie(n) {
  if (geos[n]) return geos[n]; const d = J[n], A = (T, o, l) => new T(B, o, l), G = (p, q, i, w, t, N, F) => {
    const g = new THREE.BufferGeometry(), P = new Float32Array(N * 3), r = A(Int16Array, p, N * 3), k = d.s / 32767; for (let x = 0; x < P.length; x++) P[x] = r[x] * k;
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(A(Int8Array, q, N * 3), v => v / 127), 3)); g.setAttribute('skinIndex', new THREE.BufferAttribute(A(Uint8Array, i, N * 4), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(A(Uint8Array, w, N * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(A(Uint16Array, t, F * 3), 1)); return g; };
  const k = G(d.p, d.q, d.i, d.w, d.t, d.n, d.f), c = A(Uint8Array, d.c, d.n * 4), rgb = new Float32Array(d.n * 3), gl = new Float32Array(d.n), f = new THREE.Color(); for (let x = 0; x < d.n; x++) { f.setRGB(c[x * 4] / 255, c[x * 4 + 1] / 255, c[x * 4 + 2] / 255, THREE.SRGBColorSpace); rgb.set([f.r, f.g, f.b], x * 3); gl[x] = c[x * 4 + 3] / 255; }
  k.setAttribute('color', new THREE.BufferAttribute(rgb, 3)); k.setAttribute('glut', new THREE.BufferAttribute(gl, 1));
  const a = G(d.ap, d.aq, d.ai, d.aw, d.at, d.an, d.af); a.setAttribute('uv', new THREE.BufferAttribute(A(Uint8Array, d.au, d.an * 2), 2, true)); a.setAttribute('feld', new THREE.BufferAttribute(Float32Array.from(A(Int8Array, d.am, d.an * 2)), 2));
  const kugel = new THREE.Sphere(new THREE.Vector3(0, d.hoch / 2, 0), Math.max(d.hoch, d.breit * 1.6, -d.lang[0], d.lang[1])); k.boundingSphere = kugel; a.boundingSphere = kugel; return geos[n] = { k, a, kugel };
}

// ---- Gesichter: 12 Felder. Augen: offen, halb, zu, froh, Schmerz, besiegt. Muender: 6 laecheln, 7 offen, 8 Zaehne, 9 klein
export const AUGE = { offen: 0, halb: 1, zu: 2, froh: 3, schmerz: 4, ko: 5 }, MUND = { ruhig: 6, offen: 7, zaehne: 8, klein: 9 };
export function gesicht(n) {
  if (gesichter[n]) return gesichter[n]; const Q = 192, c = document.createElement('canvas'); c.width = Q * 4; c.height = Q * 3; const x = c.getContext('2d'), a = ARTEN[n].auge, T = '#231530', ink = a.strich || T;
  const feld = (i, f) => { x.save(); x.translate((i % 4 + .5) * Q, (Math.floor(i / 4) + .5) * Q); x.scale(Q / 200, Q / 200); x.lineCap = x.lineJoin = 'round'; f(); x.restore(); }, oval = (X, Y, a_, b_, f) => { x.beginPath(); x.ellipse(X, Y, a_, b_, 0, 0, 7); x.fillStyle = f; x.fill(); };
  const offen = (deckel = 0) => {
    x.save(); x.beginPath(); x.ellipse(0, 4, 76, 86, 0, 0, 7); x.fillStyle = T; x.fill(); x.clip(); oval(0, 10, 68, 80, a.weiss || '#ffffff'); const g = x.createLinearGradient(0, -60, 0, 80); g.addColorStop(0, a.tief); g.addColorStop(1, a.f); oval(-4, 12, 54, 68, T); oval(-4, 13, 49, 63, g); oval(-4, 8, 28, 40, '#160c20'); const h = x.createRadialGradient(-4, 62, 2, -4, 62, 42); h.addColorStop(0, 'rgba(255,255,255,.55)'); h.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = h; x.fillRect(-60, 20, 120, 70);
    oval(-18, -24, 21, 26, '#fff'); oval(18, 36, 10, 12, 'rgba(255,255,255,.9)'); if (deckel || a.streng) { x.fillStyle = a.lid; x.beginPath(); const d = deckel ? -84 + deckel * 150 : -84; x.moveTo(-100, -110); x.lineTo(100, -110); x.lineTo(100, a.streng ? Math.max(d, -78) : d); x.lineTo(-100, a.streng ? Math.max(d, -34) : d); x.fill(); x.strokeStyle = T; x.lineWidth = 13; x.beginPath(); x.moveTo(100, a.streng ? Math.max(d, -78) : d); x.lineTo(-100, a.streng ? Math.max(d, -34) : d); x.stroke(); } x.restore();
    if (!a.streng) { x.strokeStyle = T; x.lineWidth = 15; x.beginPath(); x.ellipse(0, 4, 78, 88, 0, Math.PI * 1.14, Math.PI * 1.86); x.stroke(); } };
  const strich = (w, ...p) => { x.strokeStyle = ink; x.lineWidth = w; x.beginPath(); x.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 4) x.quadraticCurveTo(p[i], p[i + 1], p[i + 2], p[i + 3]); x.stroke(); };
  feld(0, () => offen()); feld(1, () => offen(.45)); feld(2, () => strich(17, -66, 6, 0, 50, 66, 6)); feld(3, () => strich(19, -66, 34, 0, -58, 66, 34)); feld(4, () => { x.strokeStyle = ink; x.lineWidth = 19; x.beginPath(); x.moveTo(-54, -46); x.lineTo(46, 4); x.lineTo(-54, 54); x.stroke(); }); feld(5, () => { x.strokeStyle = ink; x.lineWidth = 19; x.beginPath(); x.moveTo(-50, -50); x.lineTo(50, 50); x.moveTo(50, -50); x.lineTo(-50, 50); x.stroke(); });
  const m = a.mund || ink; feld(6, () => { x.strokeStyle = m; x.lineWidth = 17; x.beginPath(); x.moveTo(-74, -22); x.quadraticCurveTo(-38, 46, 0, 0); x.quadraticCurveTo(38, 46, 74, -22); x.stroke(); });
  feld(7, () => { x.beginPath(); x.moveTo(-72, -46); x.quadraticCurveTo(0, -20, 72, -46); x.quadraticCurveTo(62, 78, 0, 80); x.quadraticCurveTo(-62, 78, -72, -46); x.closePath(); x.fillStyle = '#6a1830'; x.fill(); x.save(); x.clip(); oval(0, 74, 46, 40, '#ff7f8f'); x.restore(); x.strokeStyle = T; x.lineWidth = 13; x.stroke(); });
  feld(8, () => { x.beginPath(); x.roundRect(-72, -34, 144, 68, 28); x.fillStyle = '#fff'; x.fill(); x.strokeStyle = T; x.lineWidth = 13; x.stroke(); x.lineWidth = 8; x.beginPath(); x.moveTo(-66, 0); x.lineTo(66, 0); for (const k of [-34, 0, 34]) { x.moveTo(k, -30); x.lineTo(k, 30); } x.stroke(); }); feld(9, () => { oval(0, 0, 26, 32, '#6a1830'); x.strokeStyle = T; x.lineWidth = 12; x.stroke(); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return gesichter[n] = t;
}
let koerperM; const stoffe = () => koerperM ||= S.mitHimmel(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .72, side: THREE.DoubleSide }), s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float glut; varying float vGl;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGl=glut;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vGl;').replace('#include <emissivemap_fragment>', 'float rand_=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.); totalEmissiveRadiance+=diffuseColor.rgb*(vGl*.62+rand_*.32);');
});
const gesichtStoff = n => { const u = { uA: { value: 0 }, uM: { value: 6 } }, m = S.mitHimmel(new THREE.MeshBasicMaterial({ map: gesicht(n), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 feld; uniform float uA,uM;').replace('#include <uv_vertex>', '#include <uv_vertex>\n{ float f_=feld.x<.5?uA:uM; vMapUv=vec2((mod(f_,4.)+.01+uv.x*.98)/4.,1.-(floor(f_/4.)+1.-(.01+uv.y*.98))/3.); }'); }); m.customProgramCacheKey = () => 'gesicht'; return [m, u]; };

const zu = (a, b, k) => a + (b - a) * k, puls = (t, a, b, c, d) => t < a ? 0 : t < b ? (t - a) / (b - a) : t < c ? 1 : t < d ? 1 - (t - c) / (d - c) : 0, W = (a, b, k) => { let d = (b - a) % 6.28318; if (d > 3.14159) d -= 6.28318; if (d < -3.14159) d += 6.28318; return a + d * k; };
export class Tier {
  constructor(n, { linie = true, mal = 1 } = {}) {
    const d = J[n], g = geometrie(n), a = ARTEN[n]; this.art = n; this.mal = mal; this.hoch = d.hoch * mal; this.lang = Math.max(d.lang[1], -d.lang[0]) * mal; this.dick = Math.min(Math.max(d.breit, d.lang[1]) * mal, .9); this.flug = (a.flug || 0) * mal; this.o = new THREE.Group(); this.innen = new THREE.Group(); this.o.add(this.innen); this.p = this.o.position; this.ry = 0;
    this.b = {}; const K = d.k.map(([name]) => { const b = new THREE.Bone(); b.name = name; this.b[name] = b; return b; }); d.k.forEach(([, x, y, z, e], i) => { const q = e >= 0 ? d.k[e] : null; K[i].position.set(x - (q ? q[1] : 0), y - (q ? q[2] : 0), z - (q ? q[3] : 0)); K[i].userData.y = K[i].position.y; (q ? K[e] : this.innen).add(K[i]); });
    this.innen.scale.setScalar(mal); this.o.updateMatrixWorld(true); const sk = new THREE.Skeleton(K); const [gm, u] = gesichtStoff(n); this.u = u; this.gm = gm;
    const k = this.netz = new THREE.SkinnedMesh(g.k, stoffe()), f = new THREE.SkinnedMesh(g.a, gm); for (const m of [k, f]) { this.innen.add(m); m.boundingSphere = g.kugel; m.updateMatrixWorld(true); m.bind(sk); } if (a.kopf) this.b.kopf.scale.setScalar(a.kopf); k.castShadow = k.receiveShadow = true; f.renderOrder = 2; if (linie) this.linie = umriss(k); this.sk = sk;
    this.t = Math.random() * 20; this.ph = 0; this.geh = 0; this.blinz = 1 + Math.random() * 3; this.akt = null; this.laune = null; this.y = 0; this.vier = !!this.b.beinHL; this.bein = d.k.find(q => q[0] === 'beinVL')?.[2] || .2;
  }
  mache(n, dauer) { this.akt = { n, t: 0, d: dauer || { angriff: .75, zauber: 1.0, treffer: .55, ko: 1.1, jubel: 1.5, ruf: 1.1 }[n] }; }
  bewege(dt, tempo = 0) {
    this.t += dt; const t = this.t, b = this.b, A = this.akt; this.geh = zu(this.geh, Math.min(tempo / 1.2, 1), 1 - Math.exp(-dt * 8)); this.ph += tempo * dt / Math.max(this.bein * this.mal, .1) * 1.1; const g = this.geh, s = Math.sin(this.ph), c = Math.cos(this.ph), a = Math.sin(t * 2.1), fl = this.flug > 0;
    let sy = 1 + a * .018, vor = 0, hoch = 0, nick = 0, roll = 0, dy = 0, auge = 0, mund = 6, arm = 0, kn = 0, schwung = Math.sin(t * 2.6) * .16, wild = 0;
    if (A) {
      A.t += dt; const q = A.t / A.d; if (q >= 1 && A.n !== 'ko') this.akt = null; else if (A.n === 'angriff') { const z = puls(q, 0, .25, .3, .42), v = puls(q, .3, .48, .55, 1); vor = (-z * .28 + v * 1) * Math.min(this.hoch, 1.1); hoch = v * .12; nick = z * -.25 + v * .3; sy *= 1 - z * .12 + v * .06; auge = 0; mund = q > .3 ? 7 : 8; arm = v * 1.3; wild = v; }
      else if (A.n === 'zauber' || A.n === 'ruf') { const z = puls(q, 0, .3, .7, 1); nick = -z * .24; sy *= 1 + z * .07 + Math.sin(q * 50) * .012 * z; hoch = z * .06; mund = 7; arm = z * 1.5; wild = z; kn = -z * .2; }
      else if (A.n === 'treffer') { const z = puls(q, 0, .12, .3, 1); vor = -z * .30; roll = Math.sin(q * 34) * .16 * z; nick = -z * .2; auge = 4; mund = 8; }
      else if (A.n === 'ko') { const z = Math.min(q, 1), e = z * z * (3 - 2 * z); roll = e * 1.35; dy = -e * (this.flug + .02); sy *= 1 - e * .1; auge = 5; mund = 9; schwung = 0; }
      else if (A.n === 'jubel') { hoch = Math.abs(Math.sin(q * Math.PI * 3)) * .32 * Math.min(this.hoch, 1); roll = Math.sin(q * Math.PI * 6) * .08; auge = 3; mund = 7; arm = 1.2; wild = .8; sy *= 1 + Math.sin(q * Math.PI * 6) * .04; }
    } else if (this.laune) { auge = AUGE[this.laune.auge] ?? 0; mund = MUND[this.laune.mund] ?? 6; }
    if (!auge && (this.blinz -= dt) < .14) { auge = this.blinz > .09 || this.blinz < .04 ? 1 : 2; if (this.blinz < 0) this.blinz = 1.6 + Math.random() * 3.6; } this.u.uA.value = auge; this.u.uM.value = mund;
    const I = this.innen; I.scale.set(this.mal * (2 - sy), this.mal * sy, this.mal * (2 - sy)); I.position.set(0, this.flug + dy + hoch + (fl ? Math.sin(t * 1.9) * .06 : Math.abs(s) * g * this.bein * .22 * this.mal), vor); I.rotation.set(nick * .6 + (fl ? g * .22 : 0), 0, roll + (this.vier || fl ? 0 : s * g * .09)); if (A?.n === 'ko') I.position.x = -Math.sin(roll) * 0;
    b.kopf && b.kopf.rotation.set(nick * .5 + kn + a * .03 + (this.vier ? c * g * .05 : 0), Math.sin(t * .43) * .16 * (1 - g), Math.sin(t * .7) * .05); b.hals && b.hals.rotation.set(-a * .03 + s * g * .05, Math.sin(t * .37) * .08, 0); if (b.kiefer) b.kiefer.rotation.x = mund === 7 ? .42 : mund === 8 ? .12 : 0;
    const h = .75 * g; for (const [n, v] of [['beinVL', s], ['beinVR', -s], ['beinHL', -s], ['beinHR', s]]) if (b[n]) { b[n].rotation.x = fl ? .3 + v * .1 : -v * h - (A?.n === 'angriff' ? nick : 0); b[n].position.y = b[n].userData.y + (fl ? 0 : Math.max(-Math.cos(this.ph + (v === s ? 0 : Math.PI)), 0) * g * this.bein * .22); }
    if (b.schwanz1) { b.schwanz1.rotation.set(-.05 + a * .05 - wild * .25, schwung * (1 + g), 0); b.schwanz2 && b.schwanz2.rotation.set(a * .07 - wild * .15, Math.sin(t * 2.6 - .9) * .22 * (1 + g * .6), 0); }
    for (const v of ['L', 'R']) { const m = v === 'L' ? 1 : -1; if (b['ohr' + v]) b['ohr' + v].rotation.set(a * .03 - g * .15, 0, m * (Math.sin(t * 1.7 + 1) * .05 + (auge >= 4 ? -.35 : 0) + Math.abs(s) * g * .1)); if (b['arm' + v]) b['arm' + v].rotation.set(-arm * .8 - m * s * g * .6, 0, m * (.05 + a * .06 + arm * .5)); if (b['hand' + v]) b['hand' + v].rotation.x = -arm * .4;
      if (b['fluegel' + v]) { const F = ARTEN[this.art].fluegel || 'an', q = F === 'schwirr' ? Math.sin(t * 46) * .6 : F === 'falter' ? Math.sin(t * 6 + wild * 4) * .55 + .1 : F === 'drache' ? Math.sin(t * 2.4) * .22 + wild * .4 : Math.abs(Math.sin(t * 16)) * (wild * .9 + g * .18); b['fluegel' + v].rotation.set(0, F === 'falter' || F === 'schwirr' ? -m * q : 0, F === 'falter' || F === 'schwirr' ? 0 : m * q * (F === 'drache' ? 1 : 1.2)); } }
    this.o.rotation.y = this.ry;
  }
  dreheZu(ry, dt, k = 6) { this.ry = W(this.ry, ry, 1 - Math.exp(-dt * k)); }
  weg() { this.o.removeFromParent(); this.gm.dispose(); this.sk.dispose(); }
}
