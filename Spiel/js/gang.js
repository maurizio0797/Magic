// Freies Laufen: wo man gehen kann, wo man anstoesst, wo man hochspringt. Ohne Grafik.
import { rheine, RAEUME } from './karte.js';
export const RADIUS = .3;
const RUND = .36;                          // Groesse runder Hindernisse (Baeume, Leute, Laternen)
export class Gang {
  constructor() { this.karten = {}; this.kante = 0; }
  karte(n) { return this.karten[n] ||= n === 'rheine' ? rheine() : RAEUME[n](); }
  betrete(ort) { this.K = this.karte(ort); this.kante = 0; }
  hoehe(x, y) { return this.K.ebene(x, y) + (this.K.boden(x, y) === 's' ? .5 : 0); }
  begehbar(x, y) { return this.K.in(x, y) && !'#~oWV'.includes(this.K.boden(x, y)) && this.K.fest[this.K.i(x, y)] !== 1; }
  // Kann man vom Feld (a, b) einfach ins Feld (x, y) gehen?
  offen(a, b, x, y) { if (!this.begehbar(x, y)) return false; const d = Math.abs(this.hoehe(a, b) - this.hoehe(x, y)); return d < .1 || d < .6 && b !== y; }
  // Schiebt einen Punkt aus allem heraus, was im Weg ist
  heraus(p) {
    for (let n = 0; n < 3; n++) { let ruhig = true; const a = Math.floor(p.x), b = Math.floor(p.y);
      for (let y = b - 1; y <= b + 1; y++) for (let x = a - 1; x <= a + 1; x++) {
        if (x === a && y === b && this.K.fest[this.K.i(x, y)] !== 2) continue; let px, py, r;
        if (!this.offen(a, b, x, y)) { px = Math.max(x, Math.min(x + 1, p.x)); py = Math.max(y, Math.min(y + 1, p.y)); r = y === b && this.K.boden(a, b) === 's' ? .14 : RADIUS; }   // Treppen haben schmale Seiten
        else if (this.K.fest[this.K.i(x, y)] === 2) { px = x + .5; py = y + .5; r = RADIUS + RUND; } else continue;
        let u = p.x - px, v = p.y - py, l = Math.hypot(u, v); if (l >= r - 1e-6) continue; if (l < 1e-4) { u = 0; v = 1; l = 1; } p.x = px + u / l * r; p.y = py + v / l * r; ruhig = false;
      }
      if (ruhig) return true; }
    return false;
  }
  frei(x, y) { const p = { x, y }; return this.begehbar(Math.floor(x), Math.floor(y)) && this.heraus(p) && Math.hypot(p.x - x, p.y - y) < .02; }
  // Ein Stueck laufen. u, v = Richtung (Laenge bis 1). Liefert { x, y, weg, sprung }
  lauf(x, y, u, v, weit, dt) {
    const p = { x, y }, n = Math.max(1, Math.ceil(weit / .12));
    for (let i = 0; i < n; i++) { const q = { x: p.x + u * weit / n, y: p.y + v * weit / n }; if (this.heraus(q) && this.offen(Math.floor(p.x), Math.floor(p.y), Math.floor(q.x), Math.floor(q.y))) Object.assign(p, q); else break; }
    const weg = Math.hypot(p.x - x, p.y - y), a = Math.abs(u) > Math.abs(v) ? Math.sign(u) : 0, b = a ? 0 : Math.sign(v), sprung = this.sprung(p, a, b);
    this.kante = sprung ? this.kante + dt : 0; return { ...p, weg, sprung: this.kante > .1 ? sprung : null };
  }
  // Steht man an einer Stufe? Dann springt man hinauf oder hinunter.
  sprung(p, a, b) {
    const x = Math.floor(p.x), y = Math.floor(p.y), X = x + a, Y = y + b, K = this.K; if (!this.begehbar(X, Y) || K.boden(x, y) === 's' || K.boden(X, Y) === 's' || K.tuer.has(K.i(X, Y)) || Math.abs(this.hoehe(X, Y) - this.hoehe(x, y)) !== 1) return null;
    if ((a ? Math.abs(p.x - (a > 0 ? x + 1 : x)) : Math.abs(p.y - (b > 0 ? y + 1 : y))) > RADIUS + .05) return null;
    const z = { x: a ? X + .5 - a * .1 : p.x, y: b ? Y + .5 - b * .1 : p.y }; return this.heraus(z) && Math.floor(z.x) === X && Math.floor(z.y) === Y ? z : null;
  }
}
