// Bewohner und Zauberer, mit denen man reden kann.
import * as THREE from 'three';
import { Leute } from '../bewohner.js';
import * as G from '../gelaende.js';
import { umriss, FEIN } from './toon.js';
const $ = s => document.querySelector(s);
export function dickkopf(f, k = 1.26) { if (!f.kopf || f.dickkopf) return; f.dickkopf = true; const u = f.mix.update.bind(f.mix); f.mix.update = dt => { const r = u(dt); f.kopf.scale.setScalar(k); return r; }; f.kopf.scale.setScalar(k); if (f.kopfHoch) f.kopfHoch += .12; }
export function mitLinie(o, hell = 1) { const l = []; o.traverse(q => { if (q.isSkinnedMesh && !q.userData.linie) l.push(q); }); return l.map(q => { q.material.color.setScalar(hell); return umriss(q, FEIN); }); }
export class Rivale {               // ein Zauberer, der in der Welt steht
  constructor(f, x, z, ry, bild, i) { this.f_ = f; this.name = f.name; this.wer = 'Zauberer'; this.farbe = f.farbe; this.f = f.f1; this.bild = bild; f.setze(x, z, ry); this.p = f.p; this.o = f.o; this.netze = []; f.o.traverse(o => o.isMesh && !o.userData.linie && this.netze.push(o)); this.dick = .55; this.hoch = f.hoch; f.o.updateMatrixWorld(true); this.kopfHoch = f.kopf ? f.kopf.getWorldPosition(new THREE.Vector3()).y - f.p.y + .7 : f.hoch; this.flug = 0; this.da = true; this.d = 1e9; this.i = i; this.t = 0; this.gegruesst = -99; this.stimme = { Aldemar: 105, Ignara: 250, Moosbart: 90, Frostan: 135 }[f.name] || 140; this.blick = ry; this.heim = [x, z, ry]; const e = this.schild = document.createElement('div'); e.innerHTML = '<b></b><span></span>'; e.children[0].textContent = this.name; $('#namen').append(e); }
  get ry() { return this.f_.ry; } set ry(v) { this.f_.ry = v; }
  halt() { }
  bewege(dt, held, alle, redet) { this.t += dt; if (!this.kampf) { const dx = held.p.x - this.p.x, dz = held.p.z - this.p.z, s = redet || Math.hypot(dx, dz) < 6 ? Math.atan2(dx, dz) : this.blick; let d = (s - this.ry) % 6.28318; if (d > 3.14159) d -= 6.28318; if (d < -3.14159) d += 6.28318; this.ry += d * (1 - Math.exp(-dt * 4)); } this.f_.bewege(dt, 0, 0, false, true); }
}
export class Volk extends Leute {
  constructor(...a) { super(...a); this.sprich = null; this.verstecke = null; $('#antworten').addEventListener('pointerdown', e => e.stopPropagation()); }
  bewege(dt, laeuft) {
    for (const b of this.alle) if (b.kampf && b.da) { const p = b.p.clone(), r = b.ry; b.o.visible = true; b.wart = 9; b.ziel = null; b.d = 5; b.bewege(dt, NIE, this.alle, null); b.p.x = p.x; b.p.z = p.z; if (!(b instanceof Rivale)) { b.p.y = p.y; b.ry = r; b.o.rotation.y = r; } }
    const alle = this.alle, v = this.verstecke, weg = b => v && !b.kampf && Math.hypot(b.p.x - v.x, b.p.z - v.z) < 11; this.alle = alle.filter(b => !b.kampf && !weg(b)); super.bewege(dt, laeuft); this.alle = alle; if (v) for (const b of alle) if (b.da && weg(b)) b.o.visible = false;
  }
  auf(b) { b.halt(); const H = this.truppe.held; H.ry = Math.atan2(b.p.x - H.p.x, b.p.z - H.p.z); b.gegruesst = b.t; this.sprich?.(b); }
  // redet und gibt die Nummer der Antwort zurueck
  rede(b, z, wahl) {
    this.zu(); return new Promise(fertig => { b ||= { name: '', wer: '', farbe: '#2b1b3d', stimme: 300, p: this.truppe.held.p, d: 0, dick: 0, ohne: true }; this.text = { b, z, k: -1, fertig, wahl }; const r = $('#rede'); r.style.setProperty('--f', b.farbe); r.classList.toggle('kreisbild', !!b.bild); r.classList.toggle('ohne', !!b.ohne); if (!b.ohne) r.querySelector('img').src = b.bild || `bewohner/bild/${b.name}.webp`; r.querySelector('h3').textContent = b.name; r.querySelector('h3').hidden = !b.name; r.querySelector('small').textContent = b.titel || b.wer; r.hidden = false; $('#antworten').hidden = true; document.body.classList.add('redet'); this.weiter(); });
  }
  weiter() {
    const T = this.text; if (!T) return; if (T.tippt) { T.n = T.s.length - .001; return; } if (T.fragt) return;
    if (T.k + 1 >= T.z.length) { if (!T.wahl) { this.zu(0); return; } T.fragt = true; const A = $('#antworten'); A.innerHTML = ''; T.wahl.forEach((w, i) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'knopf'; b.textContent = w; b.onclick = e => { e.stopPropagation(); this.zu(i); }; A.append(b); }); A.hidden = false; $('#rede>button').hidden = true; return; }
    $('#rede>button').hidden = false; super.weiter();
  }
  zu(i = -1) { const T = this.text; super.zu(); $('#antworten').hidden = true; if (T?.fertig) { const f = T.fertig; T.fertig = null; f(i); } }
}
const NIE = { p: new THREE.Vector3(1e6, 0, 1e6), tempo: 0 };
