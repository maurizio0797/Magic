// Textkasten mit Tippschrift und die kleine Stadtkarte.
import * as K from './klang.js';
import { ORTE } from './karte.js';
const $ = s => document.querySelector(s);
export class Kasten {
  constructor(wer) { this.nach = wer; this.q = null; this.o = $('#rede'); }
  get offen() { return !!this.q; } get tippt() { return !!this.q?.tippt; } get wer() { return this.q?.n; }
  sag(n, z) { return new Promise(r => { const d = n && this.nach(n); this.q = { n, z, k: -1, r, d }; this.o.classList.toggle('ohne', !d); this.o.style.setProperty('--f', d?.farbe || '#ffd23f'); if (d) { const i = this.o.querySelector('img'); i.src = d.bild; this.o.querySelector('h3').textContent = n; } this.o.hidden = false; document.body.classList.add('redet'); this.naechste(); }); }
  naechste() { const q = this.q; if (++q.k >= q.z.length) return this.zu(); q.s = q.z[q.k]; q.p = 0; q.b = 0; q.tippt = true; this.o.classList.add('tippt'); this.schreib(); }
  schreib() { const q = this.q, [a, b] = this.o.querySelectorAll('p span'), n = Math.floor(q.p); a.textContent = q.s.slice(0, n); b.textContent = q.s.slice(n); }
  weiter() { const q = this.q; if (!q) return; if (q.tippt) { q.p = q.s.length; this.fertig(); return; } K.klick(); this.naechste(); }
  fertig() { this.q.tippt = false; this.schreib(); this.o.classList.remove('tippt'); }
  zu() { const q = this.q; this.q = null; this.o.hidden = true; this.o.classList.remove('tippt'); document.body.classList.remove('redet'); q.r(); }
  tick(dt) { const q = this.q; if (!q?.tippt) return; q.p += dt * 46; if ((q.b += dt) > .085) { q.b = 0; if (/[a-zäöüß]/i.test(q.s[Math.floor(q.p)] || '')) K.stimme(q.d?.stimme || 300); } if (q.p >= q.s.length) { q.p = q.s.length; this.fertig(); } else this.schreib(); }
}
export function karteMalen(c, K_, [px, py]) {
  const s = 6; c.width = K_.b * s; c.height = K_.h * s; const x = c.getContext('2d'), F = { '#': '#2f7a3c', w: '#58a850', '.': '#8ed064', B: '#c89a68', '"': '#5fb34c', '*': '#a8dc74', p: '#e8cc92', P: '#d8cec0', '~': '#4a9cec', o: '#6cc0f4', b: '#c89a68', S: '#f2f6ff', f: '#a8a0a4', s: '#d8d0d0' };
  for (let j = 0; j < K_.h; j++) for (let i = 0; i < K_.b; i++) { x.fillStyle = F[K_.boden(i, j)] || '#8ed064'; x.fillRect(i * s, j * s, s, s); const e = K_.ebene(i, j); if (K_.ebene(i, j + 1) < e) { x.fillStyle = '#8a6040'; x.fillRect(i * s, j * s + s - 2, s, 2); } }
  for (const o of K_.obj) { const f = { haus: '#d8683c', dionysius: '#6c86b8', basilika: '#6c86b8', falkenhof: '#d8683c', bentlage: '#d8683c', muehle: '#d8683c', gradierwerk: '#8a6040', zauberbaum: '#5fe0b0', portal: '#8a7ab8', brunnen: '#9a94a8' }[o.art]; if (!f) continue; const X = (o.x - o.b / 2) * s, Y = (o.z - o.t / 2) * s; x.fillStyle = '#2b1b3d'; x.fillRect(X, Y, o.b * s, o.t * s); x.fillStyle = f; x.fillRect(X + 2, Y + 2, o.b * s - 4, o.t * s - 4); if (o.art === 'bentlage') { x.fillStyle = F['.']; x.fillRect(X + 4 * s, Y + 5 * s, 10 * s, 8 * s); } }
  x.font = '600 23px Fredoka, sans-serif'; x.textAlign = 'center'; x.lineJoin = 'round'; for (const o of ORTE) { const X = (o.x + .5) * s, Y = (o.y + .5) * s, b = x.measureText(o.ort).width / 2 + 6; if (o.farbe) { x.beginPath(); x.moveTo(X, Y - 13); x.lineTo(X + 9, Y); x.lineTo(X, Y + 13); x.lineTo(X - 9, Y); x.closePath(); x.fillStyle = o.farbe; x.fill(); x.lineWidth = 3; x.strokeStyle = '#2b1b3d'; x.stroke(); } const L = o.farbe ? o.oben ? Y - 19 : Y + 35 : Y + 8, T = Math.max(b, Math.min(c.width - b, X)); x.lineWidth = 6; x.strokeStyle = '#2b1b3d'; x.strokeText(o.ort, T, L); x.fillStyle = '#fffaf0'; x.fillText(o.ort, T, L); }
  x.beginPath(); x.arc(px * s, py * s, 10, 0, 7); x.fillStyle = '#ff3f5f'; x.fill(); x.lineWidth = 4; x.strokeStyle = '#fff'; x.stroke();
}
