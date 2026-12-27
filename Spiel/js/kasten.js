// Textkasten mit Tippschrift, Antworten und die kleine Stadtkarte.
import * as K from './klang.js';
import { STEINE } from './karte.js';
const $ = s => document.querySelector(s);
export class Kasten {
  constructor(wer) { this.nach = wer; this.q = null; this.o = $('#rede'); }
  get offen() { return !!this.q; } get fragt() { return !!this.q?.fragt; } get tippt() { return !!this.q?.tippt; } get wer() { return this.q?.n; }
  sag(n, z, antworten) { return new Promise(r => { const d = n && this.nach(n); this.q = { n, z, k: -1, r, antworten, d }; this.o.classList.toggle('ohne', !d); this.o.style.setProperty('--f', d?.farbe || '#ffd23f'); if (d) { const i = this.o.querySelector('img'); i.src = d.bild; this.o.querySelector('h3').textContent = n; } $('#antworten').hidden = true; this.o.hidden = false; document.body.classList.add('redet'); this.naechste(); }); }
  naechste() { const q = this.q; if (++q.k >= q.z.length) return this.zu(-1); q.s = q.z[q.k]; q.p = 0; q.b = 0; q.tippt = true; this.o.classList.add('tippt'); this.schreib(); }
  schreib() { const q = this.q, [a, b] = this.o.querySelectorAll('p span'), n = Math.floor(q.p); a.textContent = q.s.slice(0, n); b.textContent = q.s.slice(n); }
  weiter(b) { const q = this.q; if (!q) return; if (q.tippt) { q.p = q.s.length; this.fertig(); return; } if (q.fragt) { if (b) return this.zu(q.antworten.length - 1); return this.zu(q.w); } K.klick(); this.naechste(); }
  fertig() { const q = this.q; q.tippt = false; this.schreib(); this.o.classList.remove('tippt'); if (q.antworten && q.k === q.z.length - 1) { q.fragt = true; q.w = 0; this.o.classList.add('fragt'); const A = $('#antworten'); A.innerHTML = ''; q.antworten.forEach((t, i) => { const k = document.createElement('button'); k.type = 'button'; k.textContent = t; k.onclick = e => { e.stopPropagation(); this.zu(i); }; k.onpointerenter = () => { q.w = i; this.mark(); }; A.append(k); }); A.hidden = false; this.mark(); } }
  mark() { [...$('#antworten').children].forEach((k, i) => k.classList.toggle('an', i === this.q.w)); }
  bewege(r) { const q = this.q; if (!q?.fragt) return; const n = q.antworten.length; q.w = (q.w + (r === 'hoch' || r === 'links' ? n - 1 : 1)) % n; this.mark(); K.klick(); }
  zu(i) { const q = this.q; this.q = null; this.o.hidden = true; this.o.classList.remove('fragt', 'tippt'); $('#antworten').hidden = true; document.body.classList.remove('redet'); if (q.fragt) K.wahl(); q.r(i); }
  tick(dt) { const q = this.q; if (!q?.tippt) return; q.p += dt * 46; if ((q.b += dt) > .085) { q.b = 0; if (/[a-zäöüß]/i.test(q.s[Math.floor(q.p)] || '')) K.stimme(q.d?.stimme || 300); } if (q.p >= q.s.length) { q.p = q.s.length; this.fertig(); } else this.schreib(); }
}
export function karteMalen(c, K_, st, R, [px, py]) {
  const s = 6; c.width = K_.b * s; c.height = K_.h * s; const x = c.getContext('2d'), F = { '#': '#2f7a3c', '.': '#8ed064', '"': '#5fb34c', '*': '#a8dc74', p: '#e8cc92', P: '#d8cec0', '~': '#4a9cec', o: '#6cc0f4', b: '#c89a68', S: '#f2f6ff', f: '#a8a0a4', s: '#d8d0d0' }; const eis = new Set(st.eis.rheine || []);
  for (let j = 0; j < K_.h; j++) for (let i = 0; i < K_.b; i++) { x.fillStyle = eis.has(K_.i(i, j)) ? '#dff6ff' : F[K_.boden(i, j)] || '#8ed064'; x.fillRect(i * s, j * s, s, s); const e = K_.ebene(i, j); if (K_.ebene(i, j + 1) < e) { x.fillStyle = '#8a6040'; x.fillRect(i * s, j * s + s - 2, s, 2); } }
  for (const o of K_.obj) { const f = { haus: '#d8683c', dionysius: '#6c86b8', basilika: '#6c86b8', falkenhof: '#d8683c', bentlage: '#d8683c', muehle: '#d8683c', gradierwerk: '#8a6040', zauberbaum: '#5fe0b0', portal: '#8a7ab8', brunnen: '#9a94a8' }[o.art]; if (!f) continue; const X = (o.x - o.b / 2) * s, Y = (o.z - o.t / 2) * s; x.fillStyle = '#2b1b3d'; x.fillRect(X, Y, o.b * s, o.t * s); x.fillStyle = f; x.fillRect(X + 2, Y + 2, o.b * s - 4, o.t * s - 4); if (o.art === 'bentlage') { x.fillStyle = F['.']; x.fillRect(X + 4 * s, Y + 5 * s, 10 * s, 8 * s); } }
  STEINE.forEach((q, i) => { const [X, Y] = i === 1 ? [44, 40] : [q.x, q.y]; x.beginPath(); x.moveTo((X + .5) * s, (Y - 2) * s); x.lineTo((X + 2) * s, (Y + .5) * s); x.lineTo((X + .5) * s, (Y + 3) * s); x.lineTo((X - 1) * s, (Y + .5) * s); x.closePath(); x.fillStyle = st.steine[i] ? q.farbe : '#7a7488'; x.fill(); x.lineWidth = 3; x.strokeStyle = '#2b1b3d'; x.stroke(); });
  x.beginPath(); x.arc((px + .5) * s, (py + .5) * s, 10, 0, 7); x.fillStyle = '#ff3f5f'; x.fill(); x.lineWidth = 4; x.strokeStyle = '#fff'; x.stroke();
}
