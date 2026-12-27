// Buehne (immer quer), Zeichen und Steuerknueppel.
const WEGE = {
  menue: 'M4 7h16M4 12h16M4 17h16', zu: 'M6 6l12 12M18 6 6 18',
  reden: 'M6 4.5h12a3 3 0 0 1 3 3v5.5a3 3 0 0 1-3 3h-6l-4.5 4v-4H6a3 3 0 0 1-3-3V7.500a3 3 0 0 1 3-3zM8 10.300h.01M12 10.300h.01M16 10.300h.01',
  schauen: 'M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12zM12 9.200a2.800 2.800 0 1 0 0 5.600 2.800 2.800 0 0 0 0-5.600z',
  zaubern: 'M4 20 14.500 9.500M17 3l.9 2.600 2.600.9-2.600.9L17 10l-.9-2.600-2.600-.9 2.600-.9zM8 3.500v3M6.500 5h3M19 14v3M17.500 15.500h3',
  figur: 'M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4.500 20.500c.6-4 3.700-6 7.500-6s6.900 2 7.500 6',
  platz: 'M3.500 11 12 4l8.500 7M6 9.500V20h12V9.500M10 20v-5h4v5',
  ton: 'M4 9.500v5h3.500L12 18.500v-13L7.500 9.500zM15.500 9a4.500 4.500 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11',
  retro: 'M7 3h10a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM8.500 6.500h7V12h-7zM8.500 16.500h3M10 15v3M15.500 16.500h.01',
  voll: 'M4 9V5a1 1 0 0 1 1-1h4M15 4h4a1 1 0 0 1 1 1v4M20 15v4a1 1 0 0 1-1 1h-4M9 20H5a1 1 0 0 1-1-1v-4',
};
export const symbol = n => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${WEGE[n]}"/></svg>`;

// Die Buehne ist immer breiter als hoch. Haelt man das Handy hochkant, liegt sie um 90 Grad gedreht.
export class Buehne {
  constructor(o, pc) { this.o = o; this.pc = pc; }
  messe() {
    const w = innerWidth, h = innerHeight, s = this.o.style, g = this.gedreht = !this.pc && h > w; let W = g ? h : w, H = g ? w : h; if (this.pc && W < H * 1.45) H = Math.round(W / 1.6);
    this.W = Math.max(50, W); this.H = Math.max(50, H); this.x = 0; this.y = g ? 0 : Math.round((h - H) / 2); s.width = this.W + 'px'; s.height = this.H + 'px'; s.transform = g ? `translateX(${w}px) rotate(90deg)` : `translateY(${this.y}px)`; document.body.classList.toggle('gedreht', g);
  }
  punkt(e) { return this.gedreht ? [e.clientY, innerWidth - e.clientX] : [e.clientX - this.x, e.clientY - this.y]; }   // Fingerpunkt auf der Buehne
}
// Knueppel: liegt dort, wo der Daumen aufsetzt. melde(richtung oder null, rennt)
export function knueppel(feld, stick, buehne, melde) {
  let id = null, mx = 0, my = 0; const knopf = stick.firstElementChild, R = 58, los = () => { id = null; stick.className = ''; stick.style.translate = knopf.style.translate = ''; melde(null, false); };
  const zieh = e => { const [x, y] = buehne.punkt(e); let u = x - mx, v = y - my; const l = Math.hypot(u, v); if (l > R) { u *= R / l; v *= R / l; } knopf.style.translate = `${u}px ${v}px`; const renn = l > R * .86; stick.className = renn ? 'an rennt' : 'an'; melde(l > 9 ? [u, v] : null, renn); };
  feld.addEventListener('pointerdown', e => { if (id !== null) return; e.preventDefault(); id = e.pointerId; try { feld.setPointerCapture(id); } catch { } const [x, y] = buehne.punkt(e), a = stick.offsetWidth / 2, cx = feld.offsetLeft + stick.offsetLeft + a, cy = feld.offsetTop + stick.offsetTop + a; if (Math.hypot(x - cx, y - cy) < a) { mx = cx; my = cy; } else { mx = Math.max(a + 6, x); my = Math.min(buehne.H - a - 6, Math.max(a + 6, y)); } stick.style.translate = `${mx - cx}px ${my - cy}px`; zieh(e); });
  feld.addEventListener('pointermove', e => { if (e.pointerId === id) zieh(e); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) feld.addEventListener(n, e => { if (e.pointerId === id) los(); });
}
