// Freies Laufen: woran man anstoesst, wo man entlanggleitet, wo man springt. Ohne Grafik.
import { rheine, RAEUME, abstand } from './karte.js';
export const RADIUS = .3;
export class Gang {
  constructor() { this.karten = {}; this.kante = 0; this.weg = null; }
  karte(n) { return this.karten[n] ||= n === 'rheine' ? rheine() : RAEUME[n](); }
  betrete(ort) { this.K = this.karte(ort); this.kante = 0; }
  // Schiebt einen Punkt aus allem heraus. ohne(l) = diese Person ist gerade nicht da
  heraus(p, alt = p) { const s = { x: alt.x, z: alt.z }; for (let n = 0; n < 5; n++) { let ruhig = !this.K.gelaende(p, RADIUS, s); for (const q of this.K.nah(p.x, p.z)) { if (q.l && this.fehlt?.(q.l)) continue; const [d, u, v] = abstand(q, p.x, p.z); if (d >= RADIUS - 1e-4) continue; p.x += u * (RADIUS - d); p.z += v * (RADIUS - d); ruhig = false; } if (ruhig) return true; } return false; }
  frei(x, z) { const p = { x, z }; return this.heraus(p) && Math.hypot(p.x - x, p.z - z) < .03; }
  // Ein Stueck laufen. u, v = Richtung. Liefert { x, z, weg, sprung }
  lauf(x, z, u, v, weit, dt) {
    const p = { x, z }, n = Math.max(1, Math.ceil(weit / .1)); for (let i = 0; i < n; i++) { const q = { x: p.x + u * weit / n, z: p.z + v * weit / n }; if (!this.heraus(q, p)) break; p.x = q.x; p.z = q.z; }
    const weg = Math.hypot(p.x - x, p.z - z), s = weg < weit * .8 && this.K.sprung?.(p.x, p.z, u, v), ok = s && this.frei(s.x, s.z); this.kante = ok ? this.kante + dt : 0; return { ...p, weg, sprung: this.kante > .1 ? s : null };
  }
  // Steht man in einer Tuer und laeuft hinein?
  tuer(x, z, u, v) { return this.K.tueren.find(t => Math.hypot(t.x - x, t.z - z) < .55 && u * t.von[0] + v * t.von[1] > .35); }
}
