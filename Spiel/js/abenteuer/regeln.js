// Spielregeln ohne Grafik: wo man gehen kann, was Dinge tun, was gespeichert wird.
import { rheine, RAEUME, STEINE } from './karte.js';
export const RICHTUNG = { hoch: [0, -1], runter: [0, 1], links: [-1, 0], rechts: [1, 0] };
export const START = () => ({ v: 1, ort: 'zauberhaus', x: 5, y: 6, dir: 'runter', i: 0, steine: Array(10).fill(false), fertig: false, flag: {}, weg: [], eis: {}, ding: {}, splitter: 0, retro: false, zeit: 0 });
export const FLACH = new Set(['splitter', 'leiter', 'schalter']);
export class Regeln {
  constructor(st) { this.st = st; this.karten = {}; this.weg = new Set(st.weg); if (st.flag.grom) this.gromWeg(); this.betrete(st.ort, st.x, st.y); }
  gromWeg() { const g = this.karte('rheine').leute.find(l => l.name === 'Grom'); Object.assign(g, { x: 57, y: 50, breit: false, ry: 0 }); }
  karte(n) { return this.karten[n] ||= n === 'rheine' ? rheine() : RAEUME[n](); }
  betrete(ort, x, y) { this.st.ort = ort; const K = this.K = this.karte(ort); this.st.x = x; this.st.y = y; this.eis = new Set(this.st.eis[ort] || []); for (const d of K.ding) if (d.art === 'schieb') { d.x0 ??= d.x; d.y0 ??= d.y; d.x = d.x0; d.y = d.y0; } if (this.st.flag[ort + '.schalter']) { const s = K.ding.filter(d => d.art === 'schalter'); K.ding.filter(d => d.art === 'schieb').forEach((d, i) => { if (s[i]) { d.x = s[i].x; d.y = s[i].y; } }); } }
  merke(d) { if (!this.weg.has(d.id)) { this.weg.add(d.id); this.st.weg.push(d.id); } }
  erledigt(d) { return this.weg.has(d.id); }
  hoehe(x, y) { return this.K.ebene(x, y) + (this.K.boden(x, y) === 's' ? .5 : 0); }
  ding(x, y) { return this.K.ding.find(d => d.x === x && d.y === y && !(FLACH.has(d.art)) && !(this.erledigt(d) && 'dorn gitter keim'.includes(d.art))); }
  person(x, y) { return this.K.leute.find(l => !l.weg && l.y <= y && l.y + (l.breit ? 1 : 0) >= y && l.x === x); }
  splitterBei(x, y) { return this.K.ding.find(d => d.art === 'splitter' && d.x === x && d.y === y && !this.erledigt(d)); }
  wasser(x, y) { return this.K.boden(x, y) === 'o' && !this.eis.has(this.K.i(x, y)); }
  frei(x, y) { const K = this.K; if (!K.in(x, y) || K.fest[K.i(x, y)]) return false; const b = K.boden(x, y); if ('#~WV'.includes(b) || this.wasser(x, y)) return false; return !this.ding(x, y) && !this.person(x, y); }
  ranke(x, y) { return this.K.ding.some(d => d.art === 'keim' && d.x === x && d.y === y && this.erledigt(d)); }
  // Was passiert bei einem Schritt? { art: 'geh' | 'sprung' | 'kletter' | 'schieb' | 'nein' }
  schritt(dir, x = this.st.x, y = this.st.y) {
    const [a, b] = RICHTUNG[dir], X = x + a, Y = y + b, d = this.ding(X, Y);
    if (d?.art === 'schieb' && !this.st.flag[this.st.ort + '.schalter'] && this.frei(X + a, Y + b) && this.hoehe(X + a, Y + b) === this.hoehe(X, Y) && !this.K.tuer.has(this.K.i(X + a, Y + b))) return { art: 'schieb', x: X, y: Y, d, zu: [X + a, Y + b] };
    if (!this.frei(X, Y)) return { art: 'nein', x: X, y: Y };
    const h = this.hoehe(x, y), H = this.hoehe(X, Y); if (Math.abs(H - h) <= .5) return { art: 'geh', x: X, y: Y };
    if (dir === 'hoch' && H - h === 1 && this.ranke(x, y)) return { art: 'kletter', x: X, y: Y };
    if (dir !== 'hoch' && H - h === -1) return { art: 'sprung', x: X, y: Y };
    return { art: 'nein', x: X, y: Y };
  }
  glatt(x, y) { return this.K.boden(x, y) === 'S'; }
  friere(x, y, dir) { const [a, b] = RICHTUNG[dir], l = []; for (let k = 0; k < 9 && this.wasser(x, y); k++) { l.push([x, y]); const i = this.K.i(x, y); this.eis.add(i); (this.st.eis[this.st.ort] ||= []).push(i); x += a; y += b; } return l; }
  gruppe(d) { return this.K.ding.filter(q => q.art === d.art); }
  wach() { return this.st.steine.filter(Boolean).length; }
  // Darf dieser Stein schon geweckt werden? Sonst sagt der Text, was fehlt.
  steinSperre(n) {
    const { flag } = this.st, K = this.karte('rheine'), an = a => K.ding.filter(d => d.art === a).every(d => this.erledigt(d));
    if (n === 1 && !flag.kerzen) return ['Der Stein schläft tief. Um ihn stehen vier Kerzen.', 'Vielleicht müssen sie in der richtigen Reihenfolge brennen.'];
    if (n === 2 && !an('fackel')) return ['Der Stein ist kalt wie altes Eisen.', 'Die beiden Feuerschalen daneben sind aus.'];
    if (n === 4 && !flag['muehle.hebel']) return ['Der Stein summt ganz leise, dann ist er wieder still.', 'Er bekommt keine Kraft. Das Mühlrad steht.'];
    if (n === 6 && !flag.lied) return ['Auf dem Stein stehen alte Zeichen. Ein Lied!', 'Bruder Anselm im Kloster kann so etwas lesen.'];
    return null;
  }
}
export { STEINE };
