// Kampfregeln ohne Bild und Ton. Laeuft auch in Node, darum gut zu testen.
import { ARTEN, ATTACKEN, ELEMENTE, DINGE } from './daten.js';
export const zufall = { w: Math.random };
const W = () => zufall.w(), rund = Math.floor;
export const xpFuer = s => rund(.8 * s ** 3);
export function werte(w) { const b = ARTEN[w.art].w, s = w.s; return { kp: rund(b[0] * s / 40) + s + 10, an: rund(b[1] * s / 40) + 5, ab: rund(b[2] * s / 40) + 5, te: rund(b[3] * s / 40) + 5 }; }
export function neu(art, s) { const w = { art, s, xp: xpFuer(s), kp: 0, a: ARTEN[art].l.filter(q => q[0] <= s).map(q => q[1]).slice(-4) }; if (!w.a.some(a => ATTACKEN[a].p)) w.a[0] = 'Rempler'; w.kp = werte(w).kp; return w; }
export const lebt = w => w && w.kp > 0;
export const heile = t => t.forEach(w => { w.kp = werte(w).kp; });
export function faktor(ang, ziel) { const e = ELEMENTE[ang]; return e.stark.includes(ziel) ? 2 : e.schwach.includes(ziel) ? .5 : 1; }
export function schaden(a, b, A, za, zb, W_ = W()) { const x = werte(a), y = werte(b), st = n => n >= 0 ? 1 + n * .4 : 1 / (1 - n * .4), f = faktor(A.t, ARTEN[b.art].t); const kr = W_ > .94 ? 1.5 : 1; return { n: Math.max(1, rund(((2 * a.s / 5 + 2) * A.p * x.an * st(za.an) / (y.ab * st(zb.ab)) / 50 + 2) * (ARTEN[a.art].t === A.t ? 1.4 : 1) * f * kr * (.86 + W() * .14))), f, kr: kr > 1 }; }
const leer = () => ({ an: 0, ab: 0, schlaf: 0, brand: 0, mal: {} });

export class Kampf {              // seite 0 = Spieler, seite 1 = Gegner
  constructor(team, gegner, { wild = true } = {}) { this.t = [team, gegner]; this.wild = wild; this.i = [team.findIndex(lebt), 0]; this.z = [leer(), leer()]; this.dabei = new Set([this.i[0]]); this.ende = null; this.flucht = 0; }
  w(s) { return this.t[s][this.i[s]]; }
  kann(s, a) { const A = ATTACKEN[a]; return !A.mal || (this.z[s].mal[a] || 0) < A.mal; }
  attacke(s, name, E) {
    const g = 1 - s, a = this.w(s), b = this.w(g), za = this.z[s], zb = this.z[g], A = ATTACKEN[name]; if (!lebt(a) || !lebt(b)) return;
    if (za.schlaf > 0) { za.schlaf--; if (za.schlaf) { E.push({ e: 'schlaeft', s }); return; } E.push({ e: 'wacht', s }); }
    if (A.mal) za.mal[name] = (za.mal[name] || 0) + 1; E.push({ e: 'attacke', s, name });
    if (W() * 100 >= A.g) { E.push({ e: 'daneben', s }); return; }
    if (A.p) {
      const d = schaden(a, b, A, za, zb), n = Math.min(d.n, b.kp); b.kp -= n; E.push({ e: 'schaden', s: g, n, kp: b.kp, f: d.f, kr: d.kr, t: A.t });
      if (A.w === 'saug' && n > 1) { const m = werte(a).kp, h = Math.min(rund(n / 2), m - a.kp); if (h > 0) { a.kp += h; E.push({ e: 'heil', s, kp: a.kp }); } }
      if (A.w === 'brand' && lebt(b) && !zb.brand && ARTEN[b.art].t !== 'feuer' && W() < A.c) { zb.brand = 4; E.push({ e: 'brennt', s: g }); }
    } else if (A.w === 'heil') { const m = werte(a).kp; a.kp = Math.min(m, a.kp + rund(m / 2)); E.push({ e: 'heil', s, kp: a.kp }); }
    else if (A.w === 'stark') { za.an = Math.min(za.an + 1, 3); E.push({ e: 'wert', s, t: 'greift jetzt stärker an!', auf: 1 }); } else if (A.w === 'panzer') { za.ab = Math.min(za.ab + 1, 3); E.push({ e: 'wert', s, t: 'hält jetzt mehr aus!', auf: 1 }); }
    else if (A.w === 'schwach') { zb.an = Math.max(zb.an - 1, -3); E.push({ e: 'wert', s: g, t: 'greift jetzt schwächer an.', auf: 0 }); } else if (A.w === 'schlaf') { if (zb.schlaf) E.push({ e: 'nichts' }); else { zb.schlaf = 2 + rund(W() * 2); E.push({ e: 'einschlafen', s: g }); } }
    if (!lebt(b)) this.besiegt(g, E);
  }
  besiegt(s, E) {
    E.push({ e: 'ko', s }); this.z[s].brand = 0;
    if (s === 1) { const b = this.w(1), n = rund(ARTEN[b.art].xp * b.s / 7 * (this.wild ? 1.5 : 2.2)) + 4; this.t[0].forEach((w, i) => { if (lebt(w)) this.lerne(w, rund(n * (this.dabei.has(i) ? 1 : .85)), E, i === this.i[0]); }); this.dabei = new Set([this.i[0]]); const x = this.t[1].findIndex(lebt); if (x < 0) this.ende = 'sieg'; else { this.i[1] = x; this.z[1] = leer(); E.push({ e: 'naechster', s: 1 }); } }
    else if (!this.t[0].some(lebt)) this.ende = 'niederlage'; else E.push({ e: 'wechselNoetig' });
  }
  lerne(w, n, E, vorn) {
    w.xp += n; E.push({ e: 'xp', w, n, vorn }); while (w.s < 60 && w.xp >= xpFuer(w.s + 1)) { const alt = werte(w).kp; w.s++; w.kp += werte(w).kp - alt; E.push({ e: 'stufe', w, s: w.s, vorn }); for (const [s, a] of ARTEN[w.art].l) if (s === w.s && !w.a.includes(a)) E.push({ e: 'neueAttacke', w, a }); const v = ARTEN[w.art].wird; if (v && w.s >= v[0]) w.reif = true; }
  }
  // Der Gegner sucht sich etwas aus: meistens das Staerkste, manchmal irgendwas
  gegnerWahl(klug = this.wild ? .35 : .75) {
    const a = this.w(1), b = this.w(0), m = a.a.filter(n => this.kann(1, n)); if (!m.length) return 'Rempler'; if (W() > klug) return m[rund(W() * m.length)];
    let best = m[0], bw = -1; for (const n of m) { const A = ATTACKEN[n]; let v = A.p * A.g / 100 * faktor(A.t, ARTEN[b.art].t) * (A.t === ARTEN[a.art].t ? 1.4 : 1); if (A.w === 'heil') v = a.kp < werte(a).kp * .4 ? 130 : 0; if (A.w === 'schlaf') v = this.z[0].schlaf ? 0 : 55 * W() * 2; if (/stark|schwach|panzer/.test(A.w)) v = a.kp > werte(a).kp * .8 ? 60 * W() * 1.4 : 0; if (v > bw) { bw = v; best = n; } } return best;
  }
  ende_(E) { for (const s of [0, 1]) { const w = this.w(s), z = this.z[s]; if (!this.ende && lebt(w) && z.brand > 0) { z.brand--; const n = Math.min(Math.max(1, rund(werte(w).kp / 14)), w.kp); w.kp -= n; E.push({ e: 'brand', s, kp: w.kp }); if (!lebt(w)) this.besiegt(s, E); } } }
  runde(akt) {                    // akt: {a:'attacke',n} {a:'wechsel',i} {a:'ding',d,i} {a:'glas',d} {a:'flucht'}
    const E = [], gw = this.w(1);
    if (akt.a === 'attacke') { const n = this.gegnerWahl(), ich = werte(this.w(0)).te, er = werte(this.w(1)).te, wer0 = this.w(0), zuerst = ich === er ? W() < .5 : ich > er; if (zuerst) { this.attacke(0, akt.n, E); if (!this.ende && this.w(1) === gw && lebt(gw)) this.attacke(1, n, E); } else { this.attacke(1, n, E); if (!this.ende && lebt(wer0)) this.attacke(0, akt.n, E); } }
    else if (akt.a === 'flucht') { this.flucht++; if (werte(this.w(0)).te * .5 + 30 * this.flucht + W() * 60 > werte(gw).te * .5 + 20) { this.ende = 'flucht'; E.push({ e: 'flucht' }); return E; } E.push({ e: 'fluchtNein' }); this.attacke(1, this.gegnerWahl(), E); }
    else if (akt.a === 'wechsel') { this.rein(akt.i); E.push({ e: 'rein', s: 0 }); this.attacke(1, this.gegnerWahl(), E); }
    else if (akt.a === 'ding') { const w = this.t[0][akt.i], d = DINGE[akt.d]; E.push({ e: 'ding', d: akt.d, w }); benutze(d, w); E.push({ e: 'heil', s: 0, kp: this.w(0).kp, w }); this.attacke(1, this.gegnerWahl(), E); }
    else if (akt.a === 'glas') { const p = this.fangChance(DINGE[akt.d].f), ja = W() < p; let k = 3; if (!ja) { k = 0; while (k < 2 && W() < .35 + p * .6) k++; } E.push({ e: 'glas', d: akt.d, ja, k }); if (ja) { this.ende = 'gefangen'; this.t[0].forEach((w, i) => { if (lebt(w)) this.lerne(w, rund(ARTEN[gw.art].xp * gw.s / 7 * (this.dabei.has(i) ? .9 : .5)), E, i === this.i[0]); }); return E; } this.attacke(1, this.gegnerWahl(), E); }
    if (!this.ende) this.ende_(E); return E;
  }
  rein(i) { this.i[0] = i; this.z[0] = leer(); this.dabei.add(i); }
  fangChance(f = 1) { const w = this.w(1), m = werte(w).kp; return Math.min(.96, (1 - .72 * w.kp / m) * ARTEN[w.art].fang * 1.25 * f * (this.z[1].schlaf || this.z[1].brand ? 1.4 : 1)); }
}
export function benutze(d, w) { const m = werte(w).kp; if (d.weck) { if (w.kp > 0) return false; w.kp = rund(m * d.weck); return true; } if (w.kp <= 0 || w.kp >= m) return false; w.kp = Math.min(m, w.kp + d.heil); return true; }
export function lerneAttacke(w, a) { if (w.a.includes(a)) return null; if (w.a.length < 4) { w.a.push(a); return null; } // vergisst die schwaechste vom gleichen Element, sonst die schwaechste ueberhaupt
  const A = ATTACKEN[a], p = w.a.map((n, i) => ({ i, n, v: ATTACKEN[n].p ? ATTACKEN[n].p - (ATTACKEN[n].t === A.t ? 30 : 0) + (ATTACKEN[n].t === ARTEN[w.art].t && ATTACKEN[n].t !== A.t ? 40 : 0) : 48 })).sort((x, y) => x.v - y.v)[0]; w.a[p.i] = a; return p.n; }
export function verwandle(w) { const v = ARTEN[w.art].wird; if (!v) return false; const alt = werte(w).kp; w.art = v[1]; w.reif = false; w.kp = Math.max(1, w.kp + werte(w).kp - alt); for (const [s, a] of ARTEN[w.art].l) if (s <= w.s && !w.a.includes(a) && w.a.length < 4) w.a.push(a); return true; }
