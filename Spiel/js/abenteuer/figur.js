// Figuren, die von Feld zu Feld gehen: die vier Zauberer und die Bewohner.
import * as THREE from 'three';
import * as S from '../stoffe.js';
import { glbLader } from '../welt.js';
import { FIGUREN } from '../figuren_liste.js';
import { BEWOHNER } from '../bewohner_liste.js';
import { umriss, FEIN } from './toon.js';
const V = new THREE.Vector3(), PI2 = Math.PI * 2, wi = d => { d %= PI2; return d > Math.PI ? d - PI2 : d < -Math.PI ? d + PI2 : d; };
export const DREH = { runter: 0, rechts: Math.PI / 2, hoch: Math.PI, links: -Math.PI / 2 };
export class Figur {
  constructor(d, g, sz, umg, { hoch, kopf, hell }) {
    Object.assign(this, d); this.f1 = new THREE.Color(d.farbe); this.f2 = new THREE.Color(d.farbe2 || d.farbe); this.o = new THREE.Group(); this.innen = new THREE.Group(); this.innen.add(g.scene); this.o.add(this.innen); sz.add(this.o); this.p = this.o.position; const haut = [], fertig = new Set(); this.fl = [];
    g.scene.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; haut.push(o); for (const m of [o.material].flat()) if (!fertig.has(m)) { fertig.add(m); m.envMap = umg; m.envMapIntensity = .8; m.color.setScalar(hell); this.haut ||= []; this.haut.push(m); S.mitHimmel(m); } } if (o.isBone) { if (/staff_?tip/i.test(o.name)) this.spitze = o; if (/^head/i.test(o.name) && !this.kopf) this.kopf = o; if (/^fluegel/.test(o.name)) this.fl.push({ o, q: o.quaternion.clone(), s: /L$/.test(o.name) ? 1 : -1 }); } });
    g.scene.updateMatrixWorld(true); const h = this.kopf ? this.kopf.getWorldPosition(V).y + .25 : 1.7; this.mass = hoch / Math.max(h, .5); this.innen.scale.setScalar(this.mass); this.kopfMal = kopf; this.hell = hell; for (const o of haut) if (o.isSkinnedMesh) umriss(o, FEIN);
    this.mix = new THREE.AnimationMixer(g.scene); this.clip = {}; for (const a of g.animations) this.clip[a.name.replace(/.*[|]/, '')] = this.mix.clipAction(a); const { Idle, Walk, Reden } = this.clip; Idle.play(); Idle.time = Math.random() * 3; Walk.play(); Walk.setEffectiveWeight(0); Reden?.play().setEffectiveWeight(0);
    this.ry = this.soll = 0; this.geh = 0; this.red = 0; this.t = Math.random() * 9; this.hoch = hoch; this.wart = 3 + Math.random() * 5;
  }
  retro(v) { for (const m of this.haut) m.color.setScalar(this.hell * (v ? 2.6 : 1)); }
  spiele(n, tempo = 1) { const a = this.clip[n]; if (!a) return; this.akt?.fadeOut(.15); a.reset().setLoop(THREE.LoopOnce).setEffectiveTimeScale(tempo).setEffectiveWeight(1).fadeIn(.15).play(); this.akt = a; this.rest = a.getClip().duration / tempo; }
  stab(z = new THREE.Vector3()) { this.o.updateMatrixWorld(true); return this.spitze ? this.spitze.getWorldPosition(z) : z.copy(this.p).setY(this.p.y + 1.1); }
  bewege(dt, { tempo = 0, redet = false, huepf = 0, kalt = false } = {}) {
    this.t += dt; if (this.rest > 0) { this.rest -= dt; if (this.rest < .25 && this.akt) { this.akt.fadeOut(.25); this.akt = null; } }
    this.ry += wi(this.soll - this.ry) * (1 - Math.exp(-dt * 18)); this.o.rotation.y = this.ry; const g = tempo > .1 ? 1 : 0, w = this.akt ? .15 : 1; this.geh += (g - this.geh) * (1 - Math.exp(-dt * 14)); this.red += ((redet ? 1 : 0) - this.red) * (1 - Math.exp(-dt * 6)); const { Idle, Walk, Reden } = this.clip;
    Walk.setEffectiveWeight(this.geh * w); Walk.setEffectiveTimeScale(Math.min(3.1, 1.3 + tempo * .38)); Reden?.setEffectiveWeight(this.red * (1 - this.geh)); Idle.setEffectiveWeight(Math.max((1 - this.geh) * w * (Reden ? 1 - this.red : 1), .001)); this.mix.update(dt); if (this.kopf) this.kopf.scale.setScalar(this.kopfMal);
    const b = Math.abs(Math.sin(this.t * (6 + tempo * 1.3))) * .07 * this.geh, r = redet && !Reden ? Math.abs(Math.sin(this.t * 9)) * .035 : 0; this.innen.position.y = b + r + huepf + (this.flug ? .55 + Math.sin(this.t * 2) * .08 : 0); this.innen.rotation.z = Math.sin(this.t * (6 + tempo * 1.3)) * .05 * this.geh; this.innen.rotation.x = Math.min(tempo, 8) * .012 * this.geh;
    for (const q of this.fl) q.o.quaternion.copy(q.q).premultiply(Q2.setFromAxisAngle(OBEN, q.s * (.12 + Math.sin(this.t * 34) * .55)));
    if (this.leute && !this.geh && !redet && (this.wart -= dt) < 0) { this.wart = 5 + Math.random() * 8; if (!this.akt) this.spiele('Arbeit'); }
  }
}
const Q2 = new THREE.Quaternion(), OBEN = new THREE.Vector3(0, 1, 0);
const GROESSE = { Krix: 1.1, Nubbi: 1.1, Borgrim: 1.24, Dagna: 1.2, Funkel: .85, Grom: 1.9, Liora: 1.55, Faelan: 1.55 };
export async function ladeZauberer(sz, umg, fertig) { const l = glbLader(); return Promise.all(FIGUREN.map(async d => { const g = await l.loadAsync(d.datei); fertig?.(); return new Figur(d, g, sz, umg, { hoch: { Moosbart: 1.38, Ignara: 1.7, Frostan: 1.66 }[d.name] || 1.5, kopf: 1.32, hell: { Ignara: 2.5, Frostan: 1.5 }[d.name] || 1.9 }); })); }
export async function ladeBewohner(name, sz, umg) { const d = BEWOHNER.find(b => b.name === name), g = await glbLader().loadAsync(`bewohner/${name}.glb`), f = new Figur({ name, wer: d.wer, farbe: d.farbe, stimme: d.stimme, flug: d.flug, leute: true }, g, sz, umg, { hoch: GROESSE[name] || 1.5, kopf: name === 'Grom' ? 1.1 : 1.3, hell: name === 'Wido' ? 2.4 : 1.7 }); return f; }
// Bilder der Zauberer fuer Knoepfe und Gespraeche
export function portraets(r, figs, umg) { return figs.map(f => { const s = new THREE.Scene(), n = 192, k = new THREE.PerspectiveCamera(24, 1, .1, 20), alt = f.o.parent, p = f.p.clone(); s.add(f.o); f.p.set(0, 0, 0); f.o.rotation.y = .35; f.mix.update(.01); if (f.kopf) f.kopf.scale.setScalar(f.kopfMal); f.o.updateMatrixWorld(true); const h = f.kopf.getWorldPosition(new THREE.Vector3()); k.position.set(h.x + .1, h.y + .30, h.z + 2.35); k.lookAt(h.x, h.y + .16, h.z); s.add(new THREE.HemisphereLight('#ffffff', '#c0a8d0', 2.6)); const l = new THREE.DirectionalLight('#fff', 2.4); l.position.set(-1, 2, 3); s.add(l); s.fog = new THREE.Fog(0, 1, 2); const pr = r.getPixelRatio(), g = r.getSize(new THREE.Vector2()), c = document.createElement('canvas'); c.width = c.height = n; r.setPixelRatio(1); r.setSize(n, n, false); r.setClearColor(0, 0); r.render(s, k); r.render(s, k); c.getContext('2d').drawImage(r.domElement, 0, 0); alt.add(f.o); f.p.copy(p); r.setPixelRatio(pr); r.setSize(g.x, g.y, false); return c.toDataURL('image/webp', .9); }); }
