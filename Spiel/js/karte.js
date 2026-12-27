// Karten: Rheine aus geschwungenen Linien und die Innenraeume. Hier steht, was wo ist. 1 Einheit = 1 Meter.
import { rau, zufall, L as L_ } from './stoffe.js';
const klemm = (v, a, b) => Math.max(a, Math.min(b, v)), weich = (a, b, x) => { x = klemm((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
export const STUFE = 1.15;
// ---------------------------------------------------------------- Abstandsfeld: Abstand zu einer Form, innen negativ
const FEIN = 4, WEIT = 4;
export class Feld {
  constructor(b, h, v = WEIT) { this.b = b * FEIN + 1; this.h = h * FEIN + 1; this.d = new Float32Array(this.b * this.h).fill(v); }
  an(x, z) { const u = klemm(x * FEIN, 0, this.b - 1.001), v = klemm(z * FEIN, 0, this.h - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, n = j * this.b + i, d = this.d; return (d[n] * (1 - a) + d[n + 1] * a) * (1 - b) + (d[n + this.b] * (1 - a) + d[n + this.b + 1] * a) * b; }
  hang(x, z) { const e = .2, a = this.an(x + e, z) - this.an(x - e, z), b = this.an(x, z + e) - this.an(x, z - e), l = Math.hypot(a, b) || 1; return [a / l, b / l]; }
  // f(x, z) liefert einen Abstand, k = wie weich die Formen verschmelzen
  dazu(f, [x0, z0, x1, z1], k = .8, weg = false) { const I0 = klemm(Math.floor((x0 - WEIT) * FEIN), 0, this.b - 1), I1 = klemm(Math.ceil((x1 + WEIT) * FEIN), 0, this.b - 1), J0 = klemm(Math.floor((z0 - WEIT) * FEIN), 0, this.h - 1), J1 = klemm(Math.ceil((z1 + WEIT) * FEIN), 0, this.h - 1); for (let j = J0; j <= J1; j++) for (let i = I0; i <= I1; i++) { const n = j * this.b + i, a = weg ? -this.d[n] : this.d[n], b = f(i / FEIN, j / FEIN), q = Math.max(k - Math.abs(a - b), 0) / k, m = Math.min(a, b) - q * q * k * .25; this.d[n] = weg ? -m : m; } return this; }
  kreise(l, k = 1.6, weg = false, wellig = .22) { const T = new Feld(1, 1); T.b = this.b; T.h = this.h; T.d = new Float32Array(this.b * this.h).fill(WEIT * 2); for (const [x, z, r] of l) T.dazu((a, b) => Math.hypot(a - x, b - z) - r, [x - r, z - r, x + r, z + r], k); const xs = l.flatMap(([x, , r]) => [x - r, x + r]), zs = l.flatMap(([, z, r]) => [z - r, z + r]); return this.dazu((x, z) => T.d[Math.round(z * FEIN) * this.b + Math.round(x * FEIN)] + (rau(x * .9, z * .9) - .5) * wellig * 2, [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)], .5, weg); }
  eck(x0, z0, x1, z1, r = 3, wellig = .5, k = 1.2, weg = false) { const mx = (x0 + x1) / 2, mz = (z0 + z1) / 2, b = (x1 - x0) / 2 - r, t = (z1 - z0) / 2 - r; return this.dazu((x, z) => { const a = Math.abs(x - mx) - b, c = Math.abs(z - mz) - t; return Math.hypot(Math.max(a, 0), Math.max(c, 0)) + Math.min(Math.max(a, c), 0) - r + (rau(x * .55 + 9, z * .55) - .5) * wellig * 2; }, [x0, z0, x1, z1], k, weg); }
  // Geschwungenes Band durch Punkte [x, z, halbe Breite]
  band(p, breit = .9, k = .9, wellig = .13) {
    const q = [], n = p.length, at = i => p[klemm(i, 0, n - 1)]; for (let i = 0; i < n - 1; i++) { const l = Math.max(2, Math.ceil(Math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) / .6)); for (let j = 0; j < l + (i === n - 2); j++) { const t = j / l, [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)]; q.push([0, 1, 2].map(m => { const v = s => s[m] ?? breit; return .5 * (2 * v(b) + (v(c) - v(a)) * t + (2 * v(a) - 5 * v(b) + 4 * v(c) - v(d)) * t * t + (3 * v(b) - v(a) - 3 * v(c) + v(d)) * t ** 3); })); } }
    const T = new Float32Array(this.b * this.h).fill(WEIT * 2), g = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < q.length - 1; i++) { const [ax, az, ar] = q[i], [bx, bz, br] = q[i + 1], r = Math.max(ar, br) + WEIT, u = bx - ax, v = bz - az, l = u * u + v * v || 1e-6; for (const [a, b] of [[ax, az], [bx, bz]]) { g[0] = Math.min(g[0], a - ar); g[1] = Math.min(g[1], b - ar); g[2] = Math.max(g[2], a + ar); g[3] = Math.max(g[3], b + ar); }
      const i0 = klemm(Math.floor((Math.min(ax, bx) - r) * FEIN), 0, this.b - 1), i1 = klemm(Math.ceil((Math.max(ax, bx) + r) * FEIN), 0, this.b - 1), j0 = klemm(Math.floor((Math.min(az, bz) - r) * FEIN), 0, this.h - 1), j1 = klemm(Math.ceil((Math.max(az, bz) + r) * FEIN), 0, this.h - 1); for (let j = j0; j <= j1; j++) for (let m = i0; m <= i1; m++) { const x = m / FEIN, z = j / FEIN, t = klemm(((x - ax) * u + (z - az) * v) / l, 0, 1), d = Math.hypot(x - ax - u * t, z - az - v * t) - ar - (br - ar) * t; if (d < T[j * this.b + m]) T[j * this.b + m] = d; } }
    return this.dazu((x, z) => T[Math.round(z * FEIN) * this.b + Math.round(x * FEIN)] + (rau(x * 1.1, z * 1.1) - .5) * wellig * 2, g, k);
  }
}

// ---------------------------------------------------------------- Karte: Dinge, Leute, Tueren und alles, woran man anstoesst
export class Karte {
  constructor(name, b, h, o = {}) { Object.assign(this, { name, b, h, innen: false, titel: name }, o); this.obj = []; this.leute = []; this.tueren = []; this.huerden = []; this.gitter = new Map(); this.r = zufall(4711); }
  huerde(q) { const r = q.r || Math.hypot(q.b, q.t) / 2; for (let j = Math.floor((q.z - r - .5) / 2); j <= Math.floor((q.z + r + .5) / 2); j++) for (let i = Math.floor((q.x - r - .5) / 2); i <= Math.floor((q.x + r + .5) / 2); i++) { const k = i * 1000 + j; this.gitter.get(k)?.push(q) || this.gitter.set(k, [q]); } this.huerden.push(q); return q; }
  kreis(x, z, r, q = {}) { return this.huerde({ x, z, r, ...q }); }
  kasten(x, z, b, t, ry = 0, q = {}) { return this.huerde({ x, z, b, t, c: Math.cos(ry), s: Math.sin(ry), ...q }); }
  // ein Ding hinstellen: r = rund, b und t = eckig, ohne beides kann man durchlaufen
  setz(art, x, z, { r, b, t, ry = 0, ...o } = {}) { const q = { art, x, z, ry, ...o }; if (r) q.h = this.kreis(x, z, r, { o: q }); else if (b) q.h = this.kasten(x, z, b, t, ry, { o: q }); this.obj.push(q); return q; }
  person(name, x, z, ry = 0, o = {}) { const l = { name, x, z, ry, ...o }; l.h = this.kreis(x, z, .34, { l }); this.leute.push(l); return l; }
  tuer(x, z, zu, tx, tz, blick = 0, von = [0, -1]) { this.tueren.push({ x, z, zu, tx, tz, blick, von }); }
  nah(x, z) { return this.gitter.get(Math.floor(x / 2) * 1000 + Math.floor(z / 2)) || []; }
  hoehe() { return 0; } boden() { return ''; } gelaende() { return false; }
}
// Abstand von einem Punkt zu einer Huerde und die Richtung nach draussen
export function abstand(q, x, z) { let u = x - q.x, v = z - q.z; if (q.r) { const l = Math.hypot(u, v) || 1e-4; return [l - q.r, u / l, v / l]; } const a = u * q.c - v * q.s, b = u * q.s + v * q.c, X = klemm(a, -q.b / 2, q.b / 2), Z = klemm(b, -q.t / 2, q.t / 2); let p = a - X, r = b - Z, l = Math.hypot(p, r); if (l < 1e-5) { const e = q.b / 2 - Math.abs(a), f = q.t / 2 - Math.abs(b); p = e < f ? Math.sign(a) || 1 : 0; r = e < f ? 0 : Math.sign(b) || 1; l = -Math.min(e, f); } else { p /= l; r /= l; } return [l, p * q.c + r * q.s, -p * q.s + r * q.c]; }

// ---------------------------------------------------------------- Rheine
export const ORTE = [  // Name, Platz, Farbe des Leuchtsteins (ohne Farbe steht dort keiner)
  { ort: 'Marktplatz', x: 45.4, y: 48.4, farbe: '#ffd23f' }, { ort: 'Stadtkirche', x: 44, y: 40, farbe: '#7fa4ff', innen: 'kirche' }, { ort: 'Falkenhof', x: 36.5, y: 88.6, farbe: '#ff9a4a' },
  { ort: 'Nepomukbrücke', x: 69.4, y: 48.2, farbe: '#4fd6ff', oben: true }, { ort: 'Emsmühle', x: 74.6, y: 31, farbe: '#4fe0b0' }, { ort: 'Basilika', x: 82.4, y: 57.4, farbe: '#ff86c0' },
  { ort: 'Kloster Bentlage', x: 45.2, y: 20.4, farbe: '#c08cff' }, { ort: 'Saline', x: 12.5, y: 21, farbe: '#8ff0ff' }, { ort: 'Zauberbaum', x: 14, y: 42.2, farbe: '#6ff09a' }, { ort: 'Waldhügel', x: 14, y: 76.6, farbe: '#fff08a' },
  { ort: 'Weltentor', x: 8, y: 60 }, { ort: 'Nordwald', x: 82, y: 13 }, { ort: 'Südwald', x: 82, y: 84 },
];
const DACH = { rot: '#ec6a44', wein: '#c84a68', blau: '#4f86d6', tuerkis: '#3fae9c', lila: '#8468cc', gold: '#eda63c' }, HOLZ = { blau: '#4a8fd0', gruen: '#57a84f', rot: '#d1503f', lila: '#8a68c8', gelb: '#eab040' };
class Rheine extends Karte {
  constructor() {
    super('rheine', 96, 102, { titel: 'Rheine' }); const f = () => new Feld(96, 102); this.weg = f(); this.platz = f(); this.wasser = f(); this.salz = f(); this.stufen = [f(), f(), f()]; this.licht = f(); this.hoch = f(); this.rampen = []; this.bruecken = []; this.stege = []; this.baumplatz = [];
  }
  breite(x, z) { let w = .30; for (const [a, b, r] of this.rampen) w = Math.max(w, .30 + 3.1 * weich(r + 1.6, r, Math.hypot(x - a, z - b))); return w; }
  hoehe(x, z) { let h = 0, w = 0; for (const s of this.stufen) { const d = -s.an(x, z); if (d <= 0) continue; w ||= this.breite(x, z); const t = klemm(d / w, 0, 1); h += STUFE * (w > 1 ? t * t * (3 - 2 * t) : t); } return h; }
  fuss(x, z) { for (const b of this.bruecken) { const u = (x - b.x) * b.c - (z - b.z) * b.s, v = (x - b.x) * b.s + (z - b.z) * b.c; if (Math.abs(v) < 1.35 && Math.abs(u) < b.l / 2) return this.hoehe(x, z) + .62 * Math.cos(u / b.l * Math.PI) ** 1.2 + .03; } return this.aufSteg(x, z) ? .09 : this.hoehe(x, z); }
  aufSteg(x, z, r = 0) { return this.stege.some(([a, b, c, d]) => { const u = c - a, v = d - b, l = Math.hypot(u, v), p = ((x - a) * u + (z - b) * v) / l; return p > -.6 && p < l + .6 && Math.abs((x - a) * v - (z - b) * u) / l < .95 - r; }); }
  aufBruecke(x, z) { return this.bruecken.some(b => Math.abs((x - b.x) * b.c - (z - b.z) * b.s) < b.l / 2 + .4 && Math.abs((x - b.x) * b.s + (z - b.z) * b.c) < 1.35); }
  boden(x, z) { return this.aufBruecke(x, z) || this.aufSteg(x, z) ? 'holz' : this.hoch.an(x, z) < 0 ? 'gras' : this.weg.an(x, z) < 0 || this.platz.an(x, z) < 0 ? 'weg' : 'wiese'; }
  // Wasser und Klippen: schiebt den Punkt zurueck. alt = wo man vorher stand
  gelaende(p, r, alt) {
    let an = false; const d = this.wasser.an(p.x, p.z); if (d < r && !this.aufBruecke(p.x, p.z)) { if (this.aufSteg(p.x, p.z)) { if (d < 0 && !this.aufSteg(p.x, p.z, r)) { let n = null, m = 1e9; for (const [a, b, c, e] of this.stege) { const u = c - a, v = e - b, l = u * u + v * v, t = klemm(((p.x - a) * u + (p.z - b) * v) / l, 0, 1), q = [a + u * t, b + v * t], g = Math.hypot(p.x - q[0], p.z - q[1]); if (g < m) { m = g; n = q; } } const k = (.95 - r) / m; if (k < 1) { p.x = n[0] + (p.x - n[0]) * k; p.z = n[1] + (p.z - n[1]) * k; an = true; } } } else { const [a, b] = this.wasser.hang(p.x, p.z); p.x += a * (r - d); p.z += b * (r - d); an = true; } }
    for (const s of this.stufen) { const e = s.an(p.x, p.z); if (e > .34 || e < -.62 || this.breite(p.x, p.z) > 1) continue; const innen = s.an(alt.x, alt.z) < -.15, soll = innen ? -.62 : .34; if (innen ? e > soll : e < soll) { const [a, b] = s.hang(p.x, p.z); p.x += a * (soll - e); p.z += b * (soll - e); an = true; } }
    if (p.x < 2.6) { p.x = 2.6; an = true; } if (p.z < 2.6) { p.z = 2.6; an = true; } if (p.x > this.b - 2.6) { p.x = this.b - 2.6; an = true; } if (p.z > this.h - 2.6) { p.z = this.h - 2.6; an = true; } return an;
  }
  // Kante in Laufrichtung? Dann der Platz, auf dem man landet
  sprung(x, z, u, v) { for (const s of this.stufen) { const e = s.an(x, z); if (e > .5 || e < -.8 || this.breite(x, z) > 1) continue; const [a, b] = s.hang(x, z), innen = e < -.15, w = a * u + b * v; if (innen ? w < .55 : w > -.55) continue; const q = innen ? .62 - e : e + .95, n = innen ? 1 : -1; return { x: x + a * q * n, z: z + b * q * n }; } return null; }
  bruecke(x, z, l, ry = 0) { const c = Math.cos(ry), s = Math.sin(ry); this.bruecken.push({ x, z, l, c, s }); this.obj.push({ art: 'bruecke', x, z, ry, l }); for (const k of [-1.25, 1.25]) this.kasten(x + s * k, z + c * k, l + .5, .34, ry); }
  steg(a, b, c, d) { this.stege.push([a, b, c, d]); const l = Math.hypot(c - a, d - b), n = Math.round(l), ry = Math.atan2(c - a, d - b); for (let i = 0; i < n; i++) { const t = (i + .5) / n; this.obj.push({ art: 'steg', x: a + (c - a) * t, z: b + (d - b) * t, ry, s: 1, y: .02 }); } }
}
export function rheine() {
  const K = new Rheine(), r = K.r, { weg, platz, wasser, salz, licht, hoch, stufen } = K, reihe = (art, l, o = {}) => { for (const [x, z, ry = 0] of l) K.setz(art, x, z, { ry, ...o }); };
  // ---- Wasser
  wasser.band([[59.5, -6, 3], [61.5, 8, 2.7], [59.6, 16, 3.1], [61.6, 23, 2.8], [63.0, 30, 3.0], [60.8, 40, 2.9], [61.2, 46, 2.9], [60.9, 52, 2.9], [59.2, 60, 3.3], [62.2, 70, 2.9], [60.2, 77, 3.0], [60.2, 83, 2.8], [62.2, 91, 3.2], [60, 108, 3]], 3, 1.6, .2);
  wasser.kreise([[24.6, 27.4, 1.7], [23.4, 28.6, 1.2]]); wasser.band([[24.6, 27.4], [28, 28.6], [32, 27.3], [38.5, 28.2], [44, 30.2], [50, 29.0], [56, 30.4], [61, 29.4]], .95, 1.8, .14);
  wasser.kreise([[78.6, 58.6, 3.8], [83.6, 59.2, 4.6], [88.2, 58.0, 3.0], [81, 61.2, 2.6]], 2.4); wasser.kreise([[82.4, 57.6, 1.9], [81.6, 57.9, 1.4]], 1, true); wasser.kreise([[87.0, 60.2, 2.2]], 1.4);
  wasser.kreise([[84.4, 87.4, 2.6], [87.2, 86.0, 2.1], [82.6, 88.6, 1.5]], 2); wasser.kreise([[50.8, 70.2, 1.5], [52.2, 71.0, 1.1]], 1.4);
  // ---- Huegel
  stufen[0].kreise([[13.6, 79.4, 8.2], [17.4, 81.6, 6.6], [9.8, 82.2, 5.2], [14, 74.2, 6.6]], 2.4); stufen[1].kreise([[13.8, 78.4, 6.0], [16.8, 79.4, 4.6], [11.6, 76.6, 4.6]], 2); stufen[2].kreise([[13.6, 76.2, 3.9], [16.2, 75.8, 3.0]], 2);
  stufen[0].kreise([[9, 19, 5.4], [16, 18.4, 5.6], [10.4, 26, 6.0], [16.6, 26.4, 5.6], [13, 15.6, 4.6], [6.8, 15.8, 3], [20, 16.4, 3.4]], 3); stufen[0].kreise([[8.4, 41.4, 4.6], [11.4, 42.4, 4.0]], 2.4);
  stufen[0].kreise([[86, 24, 4.8], [89.4, 27, 4.0]], 2.4); stufen[1].kreise([[88, 24.4, 2.8]], 2); stufen[0].kreise([[86.4, 73.6, 4.6], [89.6, 71.6, 3.4]], 2.4);
  K.rampen.push([10.2, 86.6, 1.5], [20.6, 80.6, 1.3], [10.2, 78.6, 1.2], [18.4, 31.4, 1.6], [9.6, 46.2, 1.5], [81.8, 25.6, 1.4], [86.0, 25.8, 1.1], [82.2, 75.6, 1.4]);
  // ---- Platz und Wege
  platz.kreise([[40.5, 52.4, 6.6], [35.2, 49.6, 3.6], [45.6, 49.8, 3.8], [35.6, 55.2, 3.6], [45.4, 55.0, 3.6]], 2.6, false, .14); platz.kreise([[44, 45.8, 1.7]], 2, false, .1);
  const wege = [
    [[33, 50.6, 1.3], [31.0, 47], [30.0, 42], [30.8, 36], [30.4, 31], [31.2, 27.4], [33.4, 25.0], [36.6, 23.6], [38.4, 21.2], [38.0, 17], [38.2, 10.4]],
    [[31, 35.4], [35, 32.6], [38.4, 30.2], [38.7, 26.6], [38.4, 23.4]], [[34.4, 52.0, 1.2], [29.4, 51.6], [25, 50.4], [19.6, 51.2], [14, 50.2], [10.6, 48.8], [9.6, 45.6], [10.4, 42.6, .7]],
    [[30.6, 36.6], [25, 35.0], [19, 35.6], [12, 34.9], [6.4, 35.8]], [[18.8, 35.4], [18.4, 31.4], [16.6, 28.4, .7]],
    [[40.4, 57.6, 1.3], [40.0, 62], [40.2, 66], [39.6, 72], [40.2, 77.4], [37.4, 80.6], [34.2, 83.4], [33.4, 87.6], [36.2, 90.8], [41, 92.4], [47.4, 92.0]], [[34, 82.6], [31.4, 82.2]],
    [[8.2, 62.4, 1.3], [13, 64.6], [19, 64.8], [25, 65.8], [32, 65.4], [40, 65.9], [48, 65.6], [55.4, 66.2]], [[25.6, 65.8], [26.4, 71], [25.4, 78], [25.8, 85], [21, 89.4], [14, 90.2], [10.8, 88.6], [10.2, 86.2], [13.4, 85.6, .7], [17.6, 85.0, .7], [21.0, 82.4, .7], [20.0, 80.4, .7], [16.4, 81.4, .7], [12, 81.2, .7], [10.2, 79.2, .7], [11.4, 77.4, .6]],
    [[48, 51.4, 1.3], [52.6, 51.8], [57, 51.6], [65, 51.6], [70, 52.4], [77, 51.4], [83.4, 52.2], [86.6, 50.0], [90.4, 49.4]], [[78.5, 51.2, 1.3], [78.5, 48.6, 1.3]],
    [[67.6, 51.6], [67.0, 46], [68.4, 40], [68.0, 33.6], [72.4, 32.4], [73.4, 27], [72.2, 23.4], [66, 22.6], [57.4, 22.6], [50, 22.8], [44, 21.8], [38.6, 22.2]], [[72.8, 23.6], [77, 20.4], [79.4, 16], [82, 14.6, 1.6]], [[73.2, 25.6], [78, 26.4], [82, 25.6], [86.0, 25.4, .6], [88, 24.6, .6]],
    [[73, 52.2], [73.6, 58], [72.4, 66], [73.0, 74], [72.4, 80], [70, 82.4], [64.6, 82.6], [55.8, 82.6], [55.4, 77.6], [51.6, 74.2], [45, 73.6], [39.8, 73.4]], [[72.6, 80.4], [76.6, 83.6], [80, 84.4], [81.8, 83.4, 1.6]], [[73.2, 73.8], [78, 75.2], [82.2, 75.4], [86.4, 73.4, .6]], [[82.6, 52.4, .8], [82.8, 53.4, .8]], [[73.4, 64.6, .7], [77.6, 65.6, .7], [81.8, 65.2, .7]],
  ]; for (const w of wege) weg.band(w, 1.05, 1.0);
  K.bruecke(60.9, 51.6, 8.2, 0); K.bruecke(61.6, 22.6, 8.0, 0); K.bruecke(60.2, 82.6, 8.0, 0);
  K.steg(30.75, 29.2, 31.25, 25.9); K.steg(38.6, 29.9, 38.7, 26.7); K.steg(82.7, 53.2, 82.5, 56.4); K.steg(81.8, 65.2, 82.2, 58.6); K.steg(87.4, 53.6, 87.2, 57.0);
  // ---- Salz, Lichtungen
  salz.kreise([[7.6, 24.4, 3.2], [12.6, 25.4, 4.2], [17.4, 24.6, 3.4], [10, 28.6, 3.0], [15.6, 28.4, 2.4]], 2.2);
  for (const a of [[21, 36, 58, 70], [26, 28, 36, 40], [27, 62, 55, 95], [23, 2, 57, 27], [3, 11, 28, 37], [3, 36, 20, 68], [65, 36, 94, 67], [63, 22, 80, 40], [2, 69, 29, 97], [17, 46, 26, 56], [36, 26, 58, 36], [66, 66, 77, 78]]) licht.eck(...a, 5, 1.2, 3); licht.kreise([[82, 13, 4.6], [79, 17, 3]], 2); licht.kreise([[82, 84.6, 4.4], [85, 87, 5]], 2); licht.kreise([[87, 25, 6.4]]); licht.kreise([[87, 73, 6]]);

  // ---- Haeuser: x, z = Mitte. Die Tuer ist vorn in der Mitte.
  const haus = (x, z, o, zu, tx, tz) => { const { b = 4.6, t = 3.8, ry = 0 } = o, q = K.setz('haus', x, z, { b, t, ry, o: { ...o, r: r() } }), v = (a, c) => [x + a * Math.cos(ry) + c * Math.sin(ry), z - a * Math.sin(ry) + c * Math.cos(ry)], [dx, dz] = v(0, t / 2 + .5), [ex, ez] = v(0, t / 2 + 1.5); q.b = b; q.t = t; weg.band([[dx, dz - .3, .55], [ex, ez, .6], naechster(ex, ez)], .6, .7, .08); if (zu) K.tuer(dx, dz, zu, tx, tz, Math.PI, [-Math.sin(ry), -Math.cos(ry)]); else K.kreis(...v(0, t / 2 - .1), .4, { o: { art: 'tuer', x: dx, z: dz } }); q.vor = v(0, t / 2 + 1.0); return q; };
  const naechster = (x, z) => { let b = [x, z, .6], m = 1e9; for (let a = 0; a < 64; a++) for (let d = .4; d < 9; d += .2) { const X = x + Math.sin(a / 64 * 6.283) * d, Z = z + Math.cos(a / 64 * 6.283) * d; if (Math.min(weg.an(X, Z) + .5, platz.an(X, Z) + .3) < 0) { const e = d + (Math.cos(a / 64 * 6.283) < 0 ? 3 : 0); if (e < m) { m = e; b = [X, Z, .6]; } break; } } return b; };
  haus(26.0, 46.6, { front: 'giebel', b: 5.0, t: 4.2, stock: 2, farbe: '#fff0d2', dach: DACH.lila, laden: HOLZ.blau, tuer: '#4a8fd0', extra: 'zauber', ry: .10 }, 'zauberhaus', 5.5, 7.5); haus(25.4, 55.4, { farbe: '#ffd9a0', dach: DACH.rot, laden: HOLZ.gruen, tuer: '#57a84f', ry: .16 }, 'hanne', 4.5, 6.5);
  haus(34.8, 62.2, { b: 5.0, t: 3.6, farbe: '#dcf0c0', dach: DACH.gold, laden: HOLZ.rot, tuer: '#d1503f', extra: 'laden', ry: .03 }, 'laden', 4.5, 6.5); haus(46.0, 62.4, { b: 4.6, t: 3.6, wand: L_.ziegel, farbe: '#dc7a5c', dach: DACH.blau, fach: false, laden: HOLZ.gelb, tuer: '#4a8fd0', ry: -.04 }); haus(51.8, 62.4, { farbe: '#ffe9c4', dach: DACH.wein, laden: HOLZ.blau, ry: -.10 });
  haus(52.8, 47.4, { front: 'giebel', b: 4.4, t: 4.2, stock: 2, farbe: '#ffd2c0', dach: DACH.rot, laden: HOLZ.gruen, ry: -.10 }); haus(52.6, 56.6, { farbe: '#cfe6f4', dach: DACH.blau, laden: HOLZ.rot, tuer: '#eab040', ry: -.14 }); haus(24.4, 61.6, { wand: L_.ziegel, farbe: '#dc7a5c', dach: DACH.tuerkis, fach: false, laden: HOLZ.gelb, ry: .06 }); haus(25.2, 39.4, { front: 'giebel', b: 4.6, t: 4.0, farbe: '#ffe0d0', dach: DACH.wein, laden: HOLZ.lila, tuer: '#8a68c8', ry: .12 });
  haus(34.4, 69.6, { farbe: '#fff0cc', dach: DACH.rot, laden: HOLZ.gruen, ry: .06 }); haus(45.6, 70.0, { front: 'giebel', b: 4.6, t: 4.0, farbe: '#d8e2fa', dach: DACH.lila, laden: HOLZ.blau, ry: -.06 }); haus(30.4, 79.6, { b: 5.0, t: 3.8, wand: L_.quader, farbe: '#d6cadb', dach: DACH.blau, fach: false, extra: 'schmiede', tuer: '#8a5538', ry: .05 }, 'schmiede', 4.5, 6.5);
  haus(87.8, 40.0, { front: 'giebel', b: 4.6, t: 4.0, farbe: '#ffd9a0', dach: DACH.rot, laden: HOLZ.blau, ry: -.12 }); haus(89.8, 46.6, { farbe: '#fff0d2', dach: DACH.tuerkis, laden: HOLZ.rot, ry: -.10 }); haus(18.8, 60.9, { front: 'giebel', b: 4.2, t: 3.8, farbe: '#e2d4f8', dach: DACH.gold, laden: HOLZ.lila, tuer: '#8a68c8', ry: .10 }); haus(68.6, 62.0, { b: 4.4, farbe: '#d8f0d8', dach: DACH.wein, laden: HOLZ.gruen, tuer: '#4a8fd0', ry: -.12 }); haus(70.0, 72.6, { b: 4.2, t: 3.6, wand: L_.bretter, farbe: '#d79a68', dach: DACH.tuerkis, fach: false, laden: HOLZ.gelb, ry: -.06 });
  // ---- Grosse Bauten: das Bild steht in einem Stueck, die Huerden folgen der Form
  const gross = (art, x, z, kisten, o = {}) => { K.setz(art, x, z, o); for (const [a, c, b, t] of kisten) K.kasten(x + a, z + c, b, t, 0, { o: { art } }); };
  gross('dionysius', 45.4, 40.4, [[-6.6, 0, 4.5, 4.5], [1.4, 0, 12.2, 6.3], [1.0, 3.2, 2.7, 1.1], [8, 0, 3.4, 4]]); K.tuer(46.4, 44.6, 'kirche', 6.5, 13.4, Math.PI); weg.band([[46.4, 44.3, .7], [45.4, 46.6, 1]], .8);
  gross('basilika', 78.5, 42.6, [[-4.5, 2.6, 2.9, 2.9], [4.5, 2.6, 2.9, 2.9], [0, 0, 6.4, 8.2], [0, -1.2, 10.8, 5.6]]); K.kreis(78.5, 46.5, .7, { o: { art: 'tuer', text: 'Die Basilika ist zu. An der Tür hängt ein Zettel: „Probe des Kirchenchors. Bitte Ohren zuhalten.“' } });
  gross('falkenhof', 48.4, 82.8, [[-4.1, 0, 4.1, 11.7], [1.9, -3.9, 8.5, 4], [3.9, 3.9, 3.5, 3.5], [-1.2, 5.4, 1.7, .5], [1.65, 5.4, 1.3, .5]]); K.kreis(52.3, 88.4, .6, { o: { art: 'tuer', text: 'Das Tor vom Falkenhof ist zu. Seit elfhundert Jahren geht es nur sonntags auf.' } }); weg.band([[48.6, 91.6], [48.5, 88.4, .9], [49.0, 84.6, 1.6]], 1); weg.band([[49, 91.8], [52.3, 89.4]], .8);
  gross('bentlage', 39.0, 11.6, [[0, -4.2, 16.8, 4.6], [-1, -1.7, 3.2, 1.3], [-6.4, 1.6, 4.2, 8.3], [6.4, 1.6, 4.2, 8.3]]); K.tuer(38.0, 10.9, 'kloster', 7.5, 11.3, Math.PI);
  gross('gradierwerk', 13.2, 16.6, [[0, 0, 16.6, 3.3]]); gross('muehle', 68.7, 28.4, [[0, 0, 5, 6.5]]); K.tuer(68.7, 32.2, 'muehle', 5.5, 9.4, Math.PI); K.setz('muehlrad', 65.5, 28.6, { b: 1.2, t: 3.4 });
  K.setz('zauberbaum', 8.2, 40.6, { r: 1.7 }); K.setz('portal', 8, 60.0, { b: 6.4, t: 1.6 }); K.setz('brunnen', 40.5, 52.4, { r: 1.75 });
  // ---- Kleinigkeiten
  K.setz('stand1', 34.0, 47.7, { b: 2.5, t: 1.6, ry: .22 }); K.setz('stand2', 38.4, 46.9, { b: 2.5, t: 1.6, ry: .05 }); K.setz('stand3', 34.4, 57.2, { b: 2.5, t: 1.6, ry: .35 }); K.setz('stand1', 46.6, 56.6, { b: 2.5, t: 1.6, ry: -.35 });
  reihe('laterne', [[36.8, 51.6], [44.4, 51.6], [34.2, 59.3], [47.4, 59.0], [31.6, 53.4], [48.8, 49.2], [28.8, 44.4], [28.0, 52.8], [30.6, 63.8], [41.8, 64.2], [55.8, 53.3], [55.6, 50.0], [66.0, 53.2], [72.2, 50.8], [80.2, 53.6], [69.6, 34.6], [32.6, 34.0], [40.4, 24.4], [36.2, 19.4], [27.2, 88.2], [24.2, 67.2], [38.2, 89.8], [12.8, 62.8], [17.4, 66.4], [20.8, 49.8], [55.6, 24.2], [67.2, 24.2], [37.8, 71.4], [48.6, 72.0], [74.6, 60.6], [70.4, 80.6], [85.6, 52.2]], { r: .20 });
  reihe('bank', [[37.4, 54.4, .6], [43.6, 54.4, -.6], [71.2, 54.2, .1], [42.6, 24.0], [75.2, 63.2, 1.57], [16.4, 48.6], [28.4, 66.9, 3.14], [80, 82.0, .4]], { b: 1.9, t: .6 }); K.setz('bank', 12.4, 74.2, { b: 1.9, t: .6 });
  reihe('fass', [[32.2, 48.6], [32.8, 59.4], [38.7, 62.6], [38.7, 63.5], [27.4, 82.4], [65.8, 33.6], [23.2, 22.6], [28.9, 48.4], [71.6, 34.4], [72.4, 34.0], [90.8, 49.0]], { r: .38 }); reihe('kisten', [[36.2, 46.6, .3], [48.2, 57.4, -.4], [33.6, 80.4, .2], [71.6, 31.6], [22.2, 45.8, .5], [56.2, 55.6, .2]], { r: .62 });
  reihe('karren', [[29.6, 58.4, .5], [83.6, 47.4, -.3], [31.6, 86.2, 2.6]], { b: 1.8, t: 1.3 }); reihe('heu', [[28.4, 85.6, .3], [29.6, 86.4, 1.2], [65.8, 71.6, .4], [66.4, 73.0, -.3], [86.2, 36.4, .8]], { r: .52 });
  reihe('beet', [[32.8, 16.8], [32.8, 18.4], [29.8, 17.4], [44.4, 17.0], [22.4, 41.8, .1], [87.0, 43.6, -.1], [48.6, 69.6, -.1], [65.4, 64.6, .1]], { b: 2.2, t: 1.0 });
  reihe('stumpf', [[79.0, 11.6], [84.6, 10.8], [28.4, 72.6], [3.9, 52.6], [79.2, 87.0], [21.6, 95.0]], { r: .34 }); reihe('pilz', [[80.2, 10.0], [82.2, 9.2], [84.0, 10.0], [85.2, 12.0], [84.8, 14.6], [78.8, 13.4], [4.4, 45.8], [12.8, 38.9], [5.0, 48.0], [23.8, 75.2], [87.4, 82.0], [78.6, 81.0], [55.0, 12.0]]);
  reihe('fels', [[23.6, 26.0], [57.0, 27.6], [65.4, 44.6], [56.2, 72.4], [22.6, 33.2], [76.2, 63.6, 1], [89.8, 54.6, 2], [4.8, 70.4, 1], [27.4, 94.4], [70.4, 17.2], [88.4, 65.2]], { r: .62 }); reihe('salzfels', [[5.4, 22.4], [10.6, 23.2], [15.2, 22.4], [18.8, 23.6], [8.0, 27.4, 1], [13.2, 29.0, 2], [17.4, 27.4, 1], [11.2, 30.8, 2]], { r: .48 });
  K.setz('boot', 58.6, 57.2, { ry: 1.35 }); K.setz('boot', 78.2, 60.0, { ry: .5 }); K.setz('boot', 62.6, 74.2, { ry: 1.8 }); reihe('seerose', [[77.0, 57.6], [79.6, 62.4, 1], [85.8, 61.4, 2], [88.8, 57.2, 1], [84.6, 88.2], [87.6, 86.2, 2], [24.2, 28.2, 1], [51.2, 70.4]]); reihe('ente', [[79.4, 59.4], [80.2, 60.6, 1], [86.2, 59.0, 2], [85.4, 86.6, 1], [59.6, 63.2, 2], [51.0, 69.8, 1]]);
  for (const [x, z, ry, n] of [[31.4, 15.6, 0, 1], [28.4, 19.4, 0, 3], [21.0, 43.6, .1, 2], [84.6, 43.0, 0, 2], [47.0, 68.0, 0, 0], [63.6, 66.0, 0, 2]]) for (let i = 0; i < n; i++) K.setz('zaun', x + i * 2, z, { b: 2, t: .16, ry });
  for (const [x, z, n] of [[36.6, 45.9, 3], [49.4, 45.6, 1]]) for (let i = 0; i < n; i++) K.setz('bluehhecke', x + i * 1.3, z, { b: 1.3, t: .7, wind: 1 });
  K.obj.push({ art: 'wimpel', x: 40.6, z: 54.7, y: 2.55, l: 7.8, ry: .02 }, { art: 'wimpel', x: 40.6, z: 49.4, y: 3.2, l: 9.6, ry: -.05 });
  // ---- Leuchtsteine, Feuer, Hoehle, Schilder
  for (const o of ORTE) if (o.farbe && !o.innen) K.setz('stein', o.x, o.y, { r: .56, farbe: o.farbe }); reihe('fackel', [[33.0, 90.2], [39.2, 94.2], [5.0, 62.6], [11.2, 62.2]], { r: .34 });
  for (const [x, z, tx, tz] of [[15.2, 88.75, 9.5, 10.4], [16.4, 79.6, 9.5, 2.6]]) { const q = stufen[z > 85 ? 0 : 2]; let v = z - 2; while (q.an(x, v) < -.02) v += .05; K.setz('hoehle', x, v - .10, { ry: 0 }); for (const s of [-1.12, 1.12]) K.kreis(x + s, v + .1, .36); K.tuer(x, v + .62, 'hoehle', tx, tz, z > 85 ? Math.PI : 0); weg.band([[x, v + .3, .6], [x, v + 1.4, .7]], .7); }
  const schild = (x, z, text) => K.setz('schild', x, z, { r: .24, text });
  schild(31.8, 58.0, ['MARKTPLATZ', 'Das Herz von Rheine.']); schild(32.4, 37.4, ['Nach Norden: Kloster Bentlage', 'Nach Westen: Saline']); schild(41.8, 74.8, ['Nach Süden: Falkenhof', 'Schmiede Borgrim. Hier wird gehämmert.']); schild(66.0, 49.8, ['Nach Norden: Emsmühle', 'Nach Osten: Basilika']); schild(23.2, 52.0, ['Nach Westen: Zauberbaum']); schild(22.0, 64.2, ['Nach Westen: Weltentor', 'Nach Süden: Waldhügel']); schild(20.4, 34.0, ['Saline Gottesgabe', 'Hier kommt das Salz her.']); schild(36.6, 20.8, ['Kloster Bentlage', 'Anselm liest.']); schild(24.0, 90.0, ['Waldhügel', 'Oben sieht man am weitesten.']);
  // ---- Leute. Der Zauberer, den man selbst spielt, fehlt an seinem Platz.
  for (const l of [['Hanne', 36.0, 49.6, .3], ['Faelan', 42.6, 49.2, -.3], ['Funkel', 37.4, 56.4, .4], ['Wido', 48.8, 47.0, -.5], ['Jupp', 55.9, 58.7, 1.2], ['Grom', 56.6, 49.6, .3], ['Nubbi', 70.6, 33.6, .2], ['Dagna', 16.4, 36.9, 3.0], ['Liora', 18.4, 49.4, -.4], ['Aldemar', 12.2, 61.6, -.6], ['Ignara', 39.6, 89.8, -.3], ['Moosbart', 12.0, 44.6, -.9], ['Frostan', 80.8, 54.2, .3]]) K.person(...l);

  // ---- Bewuchs
  hoch.kreise([[48.6, 93.4, 1.8], [51.6, 94.0, 1.5], [54.0, 92.4, 1.2]]); hoch.kreise([[29.4, 90.6, 1.4], [30.4, 93.0, 1.8]]); hoch.kreise([[52.4, 19.2, 2.0], [54.2, 17.0, 1.7], [51.0, 16.4, 1.2]]); hoch.kreise([[27.0, 21.6, 2.0], [29.6, 23.0, 1.4], [25.4, 19.4, 1.3]]); hoch.kreise([[86.6, 65.4, 1.4], [89.4, 63.4, 1.7]]); hoch.kreise([[69.0, 58.0, 1.3], [66.6, 59.0, 1.2]]); hoch.kreise([[24.6, 32.4, 1.2], [26.8, 31.4, 1.5]]); hoch.kreise([[6.4, 92.8, 1.8], [9.4, 94.2, 1.6], [4.6, 90.0, 1.2]]); hoch.kreise([[47.6, 76.0, .6]]); hoch.kreise([[4.6, 56.0, 1.5]]); hoch.kreise([[76.8, 36.0, 1.6], [79.2, 35.0, 1.4]]);
  bepflanzen(K); return K;
}

// Streut Baeume, Gras und Blumen dorthin, wo Platz ist
const FARBEN = { gruen: ['#7fcf4c', '#93d957', '#6bc04a', '#a6de5a'], tief: ['#4fb05a', '#5cbb58', '#46a562'], rosa: ['#ffa9cf', '#ff95c0', '#ffc2dc'], herbst: ['#ffb03c', '#ff8f45', '#f6cf4a', '#e8703f'], magie: ['#5bd6c4', '#7f9cf2', '#a486ee', '#62e0b0'], tanne: ['#3fa06a', '#4bac66', '#379372'] };
export const gegend = (x, z) => { const n = (a, b, r) => weich(r, r * .45, Math.hypot(x - a, z - b)); return { rosa: Math.max(n(82, 57, 13), n(27, 58, 5)), herbst: Math.max(n(14, 80, 17), n(48, 88, 9) * .8), magie: Math.max(n(8, 42, 13), n(8, 59, 9), n(82, 13, 11)), tief: Math.max(n(82, 85, 12), n(40, 14, 14) * .6) }; };
function bepflanzen(K) {
  const r = zufall(90210), { weg, platz, wasser, salz, licht, hoch, stufen } = K, frei = (x, z, d) => !K.nah(x, z).some(q => abstand(q, x, z)[0] < d) && !K.tueren.some(t => Math.hypot(t.x - x, t.z - z) < d + .8), belegt = new Map(), eng = (x, z, d) => { for (let j = Math.floor(z / 4) - 1; j <= Math.floor(z / 4) + 1; j++) for (let i = Math.floor(x / 4) - 1; i <= Math.floor(x / 4) + 1; i++) for (const [a, b, e] of belegt.get(i * 100 + j) || []) if (Math.hypot(a - x, b - z) < d + e) return true; return false; }, merk = (x, z, d) => { const k = Math.floor(x / 4) * 100 + Math.floor(z / 4); belegt.get(k)?.push([x, z, d]) || belegt.set(k, [[x, z, d]]); };
  const kante = (x, z, d) => stufen.some(s => Math.abs(s.an(x, z) + .15) < d), nah = (x, z) => { const g = gegend(x, z), w = r(); for (const k of ['magie', 'rosa', 'herbst', 'tief']) if (w < g[k]) return k; return 'gruen'; }, wahl = l => l[Math.floor(r() * l.length)];
  for (let n = 0; n < 26000; n++) {
    const x = r() * K.b, z = r() * K.h, rand = Math.min(x, z, K.b - x, K.h - z), wald = licht.an(x, z), dicht = rand < 3.4, d = dicht ? .82 : wald > 0 ? 1.16 : 1.9; if (wald < 0 && r() > .06 && !dicht) continue; if (wald >= 0 && wald < 1.2 && r() > .5) continue;
    if (wasser.an(x, z) < .9 || Math.min(weg.an(x, z), platz.an(x, z), salz.an(x, z)) < 1.0 || weg.an(x, z + 0) < 1 || !dicht && (weg.an(x, z - 1.6) < .1 || weg.an(x, z - 2.6) < -.3) || kante(x, z, 1.1) || K.rampen.some(([a, b, q]) => Math.hypot(a - x, b - z) < q + 1.6) || eng(x, z, d)) continue;
    if (!frei(x, z, wald < 0 ? 1.5 : 1.0) || K.huerden.some(q => !q.r && q.b > 2 && Math.abs(q.x - x) < q.b / 2 + .8 && z > q.z && z - q.z < q.t / 2 + (wald < 0 ? 3.4 : 2.4)) || K.leute.some(l => Math.abs(l.x - x) < 1.6 && z > l.z && z - l.z < 3)) continue;
    const g = nah(x, z), w = r(), art = g === 'rosa' ? w < .6 ? 'rund' : w < .8 ? 'breit' : 'rund' : g === 'magie' ? w < .5 ? 'breit' : w < .8 ? 'rund' : 'hoch' : g === 'herbst' ? w < .45 ? 'rund' : w < .75 ? 'breit' : 'hoch' : wald > 0 ? w < .34 ? 'tanne' : w < .62 ? 'rund' : w < .86 ? 'breit' : 'hoch' : w < .4 ? 'apfel' : w < .7 ? 'rund' : 'hoch'; if (art === 'apfel' && g !== 'gruen') continue;
    const ton = art === 'tanne' ? wahl(FARBEN.tanne) : art === 'apfel' ? wahl(FARBEN.gruen) : wahl(FARBEN[g]); merk(x, z, d); K.setz(art, x, z, { r: .36, ry: r() * 6.28, s: (.86 + r() * .34) * (dicht ? 1.12 : 1), ton, wind: 1, baum: 1 });
  }
  for (let n = 0; n < 5200; n++) { const x = 1 + r() * (K.b - 2), z = 1 + r() * (K.h - 2), wald = licht.an(x, z), w = Math.min(weg.an(x, z), platz.an(x, z)); if (r() > (wald > 0 ? .30 : w < 2.2 ? .20 : .10) || w < .62 || wasser.an(x, z) < .7 || salz.an(x, z) < .7 || kante(x, z, .8) || !frei(x, z, .62) || eng(x, z, .15) || hoch.an(x, z) < .5 || K.rampen.some(([a, b, q]) => Math.hypot(a - x, b - z) < q + 1)) continue; const g = nah(x, z); merk(x, z, .7); K.setz(r() < .34 ? 'bluehbusch' : r() < .3 ? 'beerenbusch' : 'busch', x, z, { r: .42, ry: r() * 6.28, s: .85 + r() * .35, ton: wahl(FARBEN[g === 'rosa' ? 'gruen' : g]), wind: 1 }); }
  // Gras und Blumen: reine Zierde, man laeuft hindurch
  const G = K.gras = { bueschel: [], hoch: [], schilf: [], weizen: [], blumen: [] }, offen = (x, z, d) => Math.min(weg.an(x, z), platz.an(x, z)) > d && wasser.an(x, z) > .35 && salz.an(x, z) > .2 && !kante(x, z, .32) && !K.nah(x, z).some(q => abstand(q, x, z)[0] < .12);
  for (let n = 0; n < 15000; n++) { const x = r() * K.b, z = r() * K.h, f = rau(x * .5 + 3, z * .5, 2); if (hoch.an(x, z) < .1 || f < .42 && r() < .75 || !offen(x, z, .12)) continue; G.bueschel.push([x, z, .75 + r() * .7, r() * 6.28]); }
  for (let z = 0; z < K.h; z += .62) for (let x = 0; x < K.b; x += .62) { const X = x + r() * .42, Z = z + r() * .42; if (hoch.an(X, Z) < -.05 && offen(X, Z, .2)) (Math.hypot(X - 78, Z - 35.6) < 5 ? G.weizen : G.hoch).push([X, Z, .85 + r() * .4, r() * 6.28]); }
  for (let n = 0; n < 9000; n++) { const x = r() * K.b, z = r() * K.h, w = wasser.an(x, z); if (w > .06 && w < .5 && weg.an(x, z) > .7 && rau(x * .6, z * .6, 3) > .52 && !K.aufSteg(x, z) && !K.aufBruecke(x, z) && !K.nah(x, z).some(q => abstand(q, x, z)[0] < .3)) G.schilf.push([x, z, .7 + r() * .5, r() * 6.28]); }
  const BLUMEN = [['#ffffff', 0], ['#ff6f91', 0], ['#ffd23f', 0], ['#b58cff', 0], ['#ff9a4a', 0], ['#6fb4ff', 0], ['#ffcf3a', 1]];
  for (let n = 0; n < 420; n++) { const x = 2 + r() * (K.b - 4), z = 2 + r() * (K.h - 4), f = BLUMEN[Math.floor(r() * (r() < .2 ? 7 : 6))], m = 2 + Math.floor(r() * 6); if (hoch.an(x, z) < .3 || licht.an(x, z) > 2 && r() < .6) continue; for (let i = 0; i < m; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 1.5, X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; if (offen(X, Z, .25)) G.blumen.push([X, Z, .85 + r() * .4, r() * 6.28, f]); } }
}

// ---------------------------------------------------------------- Innenraeume
// W Wand  . Boden  D Ausgang  + Leiter  K Kerze  I Feuerschale  Y Kristall, sonst Moebel
const MOEBEL = { B: 'bett', T: 'tisch', H: 'hocker', R: 'regal', X: 'theke', C: 'kiste', F: 'fass', O: 'ofen', P: 'pflanze', Q: 'kirchenbank', M: 'maschine', E: 'amboss', G: 'fels' }, RUND = { H: .28, F: .40, P: .34, G: .58, C: .42 };
function raum(name, titel, bild, raus, { oben, ...o } = {}, leute = []) {
  const K = new Karte(name, bild[0].length, bild.length, { innen: true, titel, bild, ...o }), farbe = ['#8ff0ff', '#c08cff', '#6ff09a'];
  bild.forEach((z, y) => [...z].forEach((c, x) => { const X = x + .5, Z = y + .5; if (c === 'W') K.kasten(X, Z, 1, 1); else if (MOEBEL[c]) K.setz(MOEBEL[c], X, Z, RUND[c] ? { r: RUND[c] } : { b: 1, t: c === 'R' ? .9 : 1 }); else if (c === 'D') { K.ausgang = [X, Z]; K.tuer(X, Z + .1, 'rheine', ...raus, 0, [0, 1]); K.kasten(X, Z + 1, 1, .4); } else if (c === '+') { K.setz('leiter', X, Z - .3); K.tuer(X, Z + .05, 'rheine', ...oben, 0, [0, -1]); } else if (c === 'K') K.setz('kerze', X, Z, { r: .30 }); else if (c === 'I') K.setz('fackel', X, Z, { r: .36 }); else if (c === 'Y') K.setz('stein', X, Z, { r: .44, farbe: farbe[(x + y) % 3], wild: true }); }));
  K.wand = (x, y) => bild[y]?.[x] ?? 'V'; for (const l of leute) K.person(...l); return K;
}
export const RAEUME = {
  zauberhaus: () => raum('zauberhaus', 'Haus der Zauberer', ['WWWWWWWWWWW', 'WBRB.R.BRBW', 'W.........W', 'W.........W', 'W..HTTH...W', 'WP.HTTH..OW', 'W.........W', 'WC.......FW', 'WWWWWDWWWWW'], [26.26, 50.2]),
  hanne: () => raum('hanne', 'Hannes Stube', ['WWWWWWWWW', 'WR.O.O.RW', 'W.......W', 'W.HTTH..W', 'W..TT..BW', 'WP.....CW', 'W.......W', 'WWWWDWWWW'], [25.9, 58.6]),
  laden: () => raum('laden', 'Krix’ Laden', ['WWWWWWWWW', 'WRRR.RRRW', 'W.......W', 'WXXXXX..W', 'W.......W', 'WC.....FW', 'WCC...FFW', 'WWWWDWWWW'], [34.95, 65.4], {}, [['Krix', 3.5, 2.4, 0, { theke: true }]]),
  schmiede: () => raum('schmiede', 'Schmiede', ['WWWWWWWWW', 'WC.O.O.FW', 'W.......W', 'W..E....W', 'W......TW', 'WF.....CW', 'W.......W', 'WWWWDWWWW'], [30.6, 82.7], {}, [['Borgrim', 4.7, 3.4, -.9]]),
  kirche: () => { const K = raum('kirche', 'Stadtkirche', ['WWWWWWWWWWWWW', 'WP.........PW', 'W...........W', 'W.....K.....W', 'W...........W', 'W...........W', 'W..K.....K..W', 'W...........W', 'W.....K.....W', 'W...........W', 'WQQQQ...QQQQW', 'W...........W', 'WQQQQ...QQQQW', 'W...........W', 'WWWWWWDWWWWWW'], [46.4, 45.6]); K.setz('stein', 6.5, 6.5, { r: .56, farbe: ORTE[1].farbe }); return K; },
  muehle: () => raum('muehle', 'Emsmühle', ['WWWWWWWWWWW', 'WF.M...M.CW', 'W.........W', 'W.........W', 'W.F.......W', 'W.FF....C.W', 'W.........W', 'W.........W', 'WC.......FW', 'W.........W', 'WWWWWDWWWWW'], [68.7, 33.2]),
  kloster: () => raum('kloster', 'Klosterbücherei', ['WWWWWWWWWWWWWWW', 'WRRRRRR.RRRRRRW', 'W.............W', 'W.RRR.RRR.RRR.W', 'W.............W', 'W.RRR.....RRR.W', 'W......T......W', 'W.RRR.....RRR.W', 'W.............W', 'WP.HTTH.HTTH.PW', 'W.............W', 'W.............W', 'WWWWWWWDWWWWWWW'], [38, 12.0], {}, [['Anselm', 7.5, 5.3]]),
  hoehle: () => raum('hoehle', 'Waldhügel-Höhle', ['WWWWWWWWWWWWWWWWWWW', 'WWWI.....+.....IWWW', 'WW...............WW', 'W..Y..G.....G..Y..W', 'W.................W', 'W....G.......G....W', 'W.Y.............Y.W', 'W......G...G......W', 'W.................W', 'WW..Y.........Y..WW', 'WWWI...........IWWW', 'WWWWWWWWWDWWWWWWWWW'], [15.2, 90.2], { hoehle: true, oben: [16.4, 81.4] }),
};
