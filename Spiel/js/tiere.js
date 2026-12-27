// Tiere: laufen herum, grasen, gucken und lassen sich streicheln. Man geht einfach zwischen ihnen durch.
import { THREE, netz, baue } from './form.js';
import { glbLader, figurLinie } from './stoffe.js';
import { glatte, doppelt } from './figur.js';
import { modell } from './modelle.js';
const stoff = new THREE.MeshLambertMaterial({ vertexColors: true }), linie = figurLinie(.022), roh = {}, wi = d => Math.atan2(Math.sin(d), Math.cos(d)), PI2 = Math.PI * 2;
const ART = {   // Hoehe in Metern, Tempo, Name
  Cow: [1.5, .7, 'Kuh'], Horse: [1.8, 1.1, 'Pferd'], Horse_White: [1.8, 1.1, 'Schimmel'], Donkey: [1.45, .8, 'Esel'], Alpaca: [1.7, .8, 'Alpaka'], Deer: [1.35, 1, 'Reh'], Stag: [1.9, 1, 'Hirsch'], Fox: [.75, 1.2, 'Fuchs'], ShibaInu: [.8, 1.3, 'Hund'], Husky: [.95, 1.3, 'Hund'],
  schaf: [.95, .5, 'Schaf', 'mint_low-poly-woolly-sheep'], schwein: [.72, .5, 'Schwein', 'mint_low-poly-farm-pig'], kueken: [.42, .6, 'Küken', 'park_bird'],
};
const herz = (() => { const n = 64, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'); x.beginPath(); x.moveTo(32, 56); x.bezierCurveTo(-8, 28, 12, -4, 32, 16); x.bezierCurveTo(52, -4, 72, 28, 32, 56); x.fillStyle = '#ff5f8f'; x.strokeStyle = '#2a1840'; x.lineWidth = 5; x.fill(); x.stroke(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
export class Tiere {
  constructor(g, K) {
    this.K = K; this.g = g; this.l = []; this.h = Array.from({ length: 5 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: herz, transparent: true, depthWrite: false })); s.visible = false; s.renderOrder = 9; g.add(s); return s; });
    this.fertig = Promise.all(K.tiere.map(([art, x, z, weit = 4], i) => this.lade(art, x, z, weit, i).catch(e => console.warn('Tier fehlt', art, e))));
  }
  async lade(art, x, z, weit, i) {
    const [hoch, tempo, name, form] = ART[art], o = new THREE.Group(), t = { art, name, o, x, z, X: x, Z: z, weit, tempo, hoch, ry: i * 2.1, soll: i * 2.1, wart: 1 + i * .7 % 4, was: 'Steht', v: 0, t: i * 1.7, clip: {} };
    if (form) { const g = roh[art] ||= baue(B => modell(B, form, 0, 0, 0, 0, 1)); g.computeBoundingBox(); t.netz = netz(g); t.mass = hoch / (g.boundingBox.max.y - g.boundingBox.min.y); t.unten = -g.boundingBox.min.y * t.mass; t.netz.scale.setScalar(t.mass); o.add(t.netz); }
    else {
      const b = await (roh[art] ||= fetch(`tiere/${art}.glb`).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })), g = await glbLader().parseAsync(b.slice(0), ''); let n; g.scene.traverse(q => { if (q.isSkinnedMesh) n = q; }); n.material = stoff; n.castShadow = n.receiveShadow = true; n.frustumCulled = false; n.renderOrder = 2; glatte(n.geometry); doppelt(n, linie, 2);
      g.scene.updateMatrixWorld(true); n.computeBoundingBox(); const m = hoch / (n.boundingBox.max.y - Math.min(0, n.boundingBox.min.y)); g.scene.scale.setScalar(m); o.add(g.scene); t.mix = new THREE.AnimationMixer(g.scene); for (const a of g.animations) { const c = t.clip[a.name] = t.mix.clipAction(a); c.play(); c.setEffectiveWeight(a.name === 'Steht' ? 1 : 0); c.time = i * .9 % a.duration; }
    }
    this.g.add(o); this.l.push(t); this.setz(t);
  }
  setz(t) { t.o.position.set(t.x, this.K.fuss(t.x, t.z), t.z); t.o.rotation.y = t.ry; }
  frei(x, z) { const { K } = this; return K.wasser.an(x, z) > .8 && !K.stufen.some(s => Math.abs(s.an(x, z)) < .7) && !K.nah(x, z).some(q => abstandZu(q, x, z) < .55); }
  nah(x, z, d = 1.0) { let b = null; for (const t of this.l) { const e = Math.hypot(t.x - x, t.z - z) - t.hoch * .3; if (e < d) { d = e; b = t; } } return b; }
  streichle(t, x, z) { t.was = 'Schaut'; t.wart = 3.5; t.soll = Math.atan2(x - t.x, z - t.z); t.huepf = 1; this.h.forEach((s, i) => { s.l = -i * .16; s.t = t; }); }
  bewege(dt, m, held) {
    for (const t of this.l) {
      const da = t.o.visible = Math.abs(t.x - m.x) < 17 && Math.abs(t.z - m.z) < 15; if (!da) continue; t.t += dt; t.wart -= dt;
      const dx = t.x - held.x, dz = t.z - held.z, d = Math.hypot(dx, dz), scheu = t.art === 'Deer' || t.art === 'Stag' || t.art === 'Fox', geht = t.was === 'Geht' || t.was === 'Rennt';
      if (scheu && d < 2.4 && held.tempo > 4.5 && t.was !== 'Rennt') { t.was = 'Rennt'; t.wart = 1.3; t.soll = Math.atan2(dx, dz); }
      if (t.wart < 0) { const r = Math.random(); if (r < .45) { const a = Math.random() * PI2, w = Math.random() * t.weit, zx = t.X + Math.cos(a) * w, zz = t.Z + Math.sin(a) * w; t.was = 'Geht'; t.soll = Math.atan2(zx - t.x, zz - t.z); t.wart = Math.min(Math.hypot(zx - t.x, zz - t.z) / t.tempo, 6); } else { t.was = r < .75 && !/Inu|Hus|Fox/.test(t.art) ? 'Frisst' : r < .88 ? 'Schaut' : 'Steht'; t.wart = 2.5 + Math.random() * 4; } }
      const v = geht ? t.tempo * (t.was === 'Rennt' ? 4 : 1) : 0; t.v += (v - t.v) * (1 - Math.exp(-dt * 6)); t.ry += wi(t.soll - t.ry) * (1 - Math.exp(-dt * (geht ? 5 : 3)));
      if (t.v > .05) { const x = t.x + Math.sin(t.ry) * t.v * dt, z = t.z + Math.cos(t.ry) * t.v * dt; if (this.frei(x, z)) { t.x = x; t.z = z; } else { t.soll = Math.atan2(t.X - t.x, t.Z - t.z) + (Math.random() - .5) * 1.6; if (t.fest = (t.fest || 0) + dt, t.fest > 1.5) { t.fest = 0; t.was = 'Steht'; t.wart = 2; } } }
      if (d < .55 + t.hoch * .15 && d > .01) { const s = dt * 2.4, x = t.x + dx / d * s, z = t.z + dz / d * s; if (this.frei(x, z)) { t.x = x; t.z = z; } }   // macht Platz
      this.setz(t); if (t.huepf > 0) { t.huepf -= dt * 1.6; t.o.position.y += Math.abs(Math.sin(t.huepf * PI2)) * .14; }
      if (t.mix) { for (const n in t.clip) { const c = t.clip[n], w = c.getEffectiveWeight(), s = t.was === n ? 1 : 0; c.setEffectiveWeight(w + (s - w) * (1 - Math.exp(-dt * 7))); } t.clip.Geht?.setEffectiveTimeScale(Math.max(.6, 1.1 * t.tempo / t.hoch * 1.3)); t.mix.update(dt); }
      else { const h = t.v > .1 ? 1 : 0, q = Math.abs(Math.sin(t.t * 8)), f = t.was === 'Frisst' ? 1 : 0; t.kopf = (t.kopf || 0) + (f - (t.kopf || 0)) * (1 - Math.exp(-dt * 5)); t.netz.position.y = t.unten + q * .09 * h; t.netz.rotation.set(t.kopf * (.13 + Math.sin(t.t * 7) * .04), 0, Math.sin(t.t * 8) * .06 * h); const a = 1 + Math.sin(t.t * 2.2) * .015; t.netz.scale.set(t.mass / a, t.mass * a, t.mass); }
    }
    this.h.forEach((s, i) => { if (!s.t) return; s.l += dt; const q = s.l / 1.5; s.visible = q > 0 && q < 1; if (q >= 1) { s.t = null; s.visible = false; return; } s.position.set(s.t.x + Math.sin(i * 2.4 + q * 3) * .35, s.t.o.position.y + s.t.hoch + q * 1.0, s.t.z + .2); s.scale.setScalar(.34 * Math.sin(Math.min(1, q * 4) * Math.PI / 2) * (1 - Math.max(0, q - .7) * 3)); });
  }
}
function abstandZu(q, x, z) { if (q.r) return Math.hypot(x - q.x, z - q.z) - q.r; const u = x - q.x, v = z - q.z, a = Math.abs(u * q.c - v * q.s) - q.b / 2, b = Math.abs(u * q.s + v * q.c) - q.t / 2; return Math.max(a, b); }
