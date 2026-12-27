// Die Zauberer: laden, gehen, schweben, zaubern, einander folgen.
import * as THREE from 'three';
import * as S from './stoffe.js';
import { glbLader } from './welt.js';
import { stand, schiebe } from './gelaende.js';
import { FIGUREN } from './figuren_liste.js';
const V = new THREE.Vector3(), dreh = (a, b, k) => { let d = (b - a) % 6.28318; if (d > 3.14159) d -= 6.28318; if (d < -3.14159) d += 6.28318; return a + d * k; };

export async function ladeFiguren(szene, umgebung, fertig) {
  const l = glbLader();
  return Promise.all(FIGUREN.map(async (d, i) => { const g = await l.loadAsync(d.datei); fertig?.(); return new Figur(d, g, szene, umgebung, i); }));
}
class Figur {
  constructor(d, g, szene, umgebung, i) {
    Object.assign(this, d); this.i = i; this.f1 = new THREE.Color(d.farbe); this.f2 = new THREE.Color(d.farbe2);
    this.o = new THREE.Group(); this.kipp = new THREE.Group(); this.kipp.add(g.scene); this.o.add(this.kipp); szene.add(this.o); const fertig = new Set();
    g.scene.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; for (const m of [o.material].flat()) if (!fertig.has(m)) { fertig.add(m); m.envMap = umgebung; m.envMapIntensity = .55; S.mitHimmel(m); } } if (o.isBone && /staff_?tip/i.test(o.name)) this.spitze = o; if (o.isBone && /^head/i.test(o.name) && !this.kopf) this.kopf = o; });
    g.scene.updateMatrixWorld(true); this.hoch = new THREE.Box3().setFromObject(g.scene).max.y;
    this.mix = new THREE.AnimationMixer(g.scene); this.clip = {}; for (const a of g.animations) this.clip[a.name.replace(/.*[|]/, '')] = this.mix.clipAction(a);
    const { Idle, Walk } = this.clip; Idle.play(); Idle.time = i * .7; Walk.play(); Walk.setEffectiveWeight(0); for (const n of ['Cast', 'Hit', 'Victory']) if (this.clip[n]) { this.clip[n].setLoop(THREE.LoopOnce); this.clip[n].clampWhenFinished = false; }
    this.p = this.o.position; this.v = new THREE.Vector3(); this.ry = 0; this.vy = 0; this.luft = false; this.heb = 0; this.geh = 0; this.gl = 0; this.zeit = 0; this.zuck = 0; this.grund = 'boden'; this.neig = 0;
  }
  setze(x, z, ry = this.ry) { this.p.set(x, stand(x, z, 99).h, z); this.ry = ry; this.v.set(0, 0, 0); this.vy = 0; this.luft = false; }
  spiele(n, tempo = 1) { const a = this.clip[n]; if (!a) return; a.reset().setEffectiveTimeScale(tempo).fadeIn(.12).play(); this.zeit = a.getClip().duration / tempo; this.akt = a; }
  stab(z = new THREE.Vector3()) { return this.spitze ? this.spitze.getWorldPosition(z) : z.copy(this.p).setY(this.p.y + 1.6); }
  spring() { if (!this.luft) { this.vy = 6.2; this.luft = true; return true; } }
  // wunsch: gewuenschte Geschwindigkeit in x und z
  bewege(dt, wx, wz, gleit, fremd) {
    const w = Math.hypot(wx, wz), k = 1 - Math.exp(-dt * (w > .1 ? 6 : 9)); this.v.x += (wx - this.v.x) * k; this.v.z += (wz - this.v.z) * k;
    if (this.zeit > 0) { this.zeit -= dt; if (this.zeit <= .22 && this.akt) { this.akt.fadeOut(.22); this.akt = null; } }
    const weg = Math.hypot(this.v.x, this.v.z) * dt, n = Math.max(1, Math.ceil(weg / .25)); for (let i = 0; i < n; i++) { this.p.x += this.v.x * dt / n; this.p.z += this.v.z * dt / n; schiebe(this.p, fremd ? .22 : .38); }
    const s = stand(this.p.x, this.p.z, this.p.y); this.grund = s.art; if (this.luft || this.p.y > s.h + .9) { this.luft = true; this.vy -= (this.vy < 0 && gleit ? 3.2 : 13) * dt; if (gleit) this.vy = Math.max(this.vy, -2.2); this.p.y += this.vy * dt; if (this.p.y <= s.h && this.vy <= 0) { this.p.y = s.h; this.vy = 0; this.luft = false; } } else this.p.y += (s.h - this.p.y) * (1 - Math.exp(-dt * 16));
    const tempo = Math.hypot(this.v.x, this.v.z); if (tempo > .25) this.ry = dreh(this.ry, Math.atan2(this.v.x, this.v.z), 1 - Math.exp(-dt * 10));
    // langsam: gehen. schnell: sanft vom Boden abheben und schweben
    const heb = THREE.MathUtils.smoothstep(tempo, this.gang * 2.3, this.gang * 2.3 + 1.6); this.heb += (Math.max(heb, this.luft ? 1 : 0) - this.heb) * (1 - Math.exp(-dt * 5));
    const { Idle, Walk } = this.clip, g = THREE.MathUtils.clamp(tempo / (this.gang * .8), 0, 1), gw = g * (1 - this.heb) + this.heb * .38, sperr = this.zeit > .1 ? .15 : 1;
    this.geh += (gw * sperr - this.geh) * (1 - Math.exp(-dt * 9)); Walk.setEffectiveWeight(this.geh); Idle.setEffectiveWeight(Math.max(1 - this.geh, .001) * (this.zeit > .1 ? .2 : 1));
    if (this.heb > .5) { Walk.setEffectiveTimeScale(0); const l = Walk.getClip().duration, z = l * .22; Walk.time += (z - Walk.time) * Math.min(dt * 4, 1); } else Walk.setEffectiveTimeScale(Math.max(tempo / this.gang, .3) * (1 - this.heb));
    this.mix.update(dt); this.gl += dt; const lehn = Math.min(tempo / 13, 1) * .42 * this.heb; this.neig += (lehn - this.neig) * (1 - Math.exp(-dt * 5));
    this.kipp.rotation.x = this.neig; this.kipp.position.y = this.heb * (.28 + Math.sin(this.gl * 2.6 + this.i) * .06); this.o.rotation.y = this.ry; this.tempo = tempo;
  }
}
export class Truppe {            // eine Figur fuehrt, die anderen folgen ihrer Spur
  constructor(f) { this.f = f; this.i = 0; this.spur = []; }
  get held() { return this.f[this.i]; }
  setze(x, z, ry = 0) { this.spur = []; this.held.setze(x, z, ry); this.andere().forEach((f, k) => { const a = ry + Math.PI + [0, .75, -.75][k], d = [2.3, 1.9, 1.9][k]; f.setze(x + Math.sin(a) * d, z + Math.cos(a) * d, ry); schiebe(f.p, .3); }); }
  andere() { return this.f.filter(x => x !== this.held); }
  wechsle(i) { if (i === this.i) return false; const a = this.held.p.clone(), b = this.f[i].p.clone(), ra = this.held.ry; this.f[i].p.copy(a); this.held.p.copy(b); this.f[i].ry = ra; this.f[i].v.copy(this.held.v); this.held.v.set(0, 0, 0); this.i = i; return true; }
  folge(dt) {
    const h = this.held, l = this.spur.at(-1); if (!l || Math.hypot(l.x - h.p.x, l.z - h.p.z) > .3) { this.spur.push({ x: h.p.x, z: h.p.z, ry: h.ry }); if (this.spur.length > 60) this.spur.shift(); }
    const zurueck = m => { let v = h.p, i = this.spur.length; while (i--) { const s = this.spur[i]; m -= Math.hypot(s.x - v.x, s.z - v.z); v = s; if (m <= 0) return s; } return this.spur[0]; }, eile = h.tempo > 1.2;
    this.andere().forEach((f, k) => {
      const z = zurueck([1.5, 1.9, 2.9][k]), q = [1.15, -1.25, .35][k] * (1 + Math.min(h.tempo, 13) * .05); if (!z) return; const tx = z.x + Math.cos(z.ry) * q, tz = z.z - Math.sin(z.ry) * q; let dx = tx - f.p.x, dz = tz - f.p.z, d = Math.hypot(dx, dz);
      const hd = Math.hypot(h.p.x - f.p.x, h.p.z - f.p.z); if (hd > 26) { f.setze(z.x, z.z, z.ry); f.p.y = Math.max(f.p.y, h.p.y - 1); f.neu = true; return; }
      for (const o of this.f) if (o !== f) { const ax = f.p.x - o.p.x, az = f.p.z - o.p.z, a = Math.hypot(ax, az); if (a < .95 && a > .01) { dx += ax / a * (.95 - a) * 3; dz += az / a * (.95 - a) * 3; d = Math.max(d, .5); } }
      const t = hd < 2.4 && h.tempo < .3 && d < 1.8 ? 0 : d < .35 ? 0 : Math.min(d * 2.1, Math.max(h.tempo * 1.25, 3.4)); const m = Math.hypot(dx, dz) || 1; let wx = dx / m * t, wz = dz / m * t; if (eile) { wx = h.v.x + dx * 2.2; wz = h.v.z + dz * 2.2; const g = Math.hypot(wx, wz), mx = h.tempo * 1.5 + 2; if (g > mx) { wx *= mx / g; wz *= mx / g; } } f.bewege(dt, wx, wz, true, true);
      if (f.tempo < .2 && h.tempo < .2) f.ry = dreh(f.ry, Math.atan2(h.p.x - f.p.x, h.p.z - f.p.z), dt * .8);
    });
  }
}
// kleine Portraets fuer die Anzeige, direkt aus den Modellen fotografiert
export function portraets(r, figuren, licht) {
  const n = 192, sz = new THREE.Scene(), k = new THREE.PerspectiveCamera(24, 1, .1, 20), l = new THREE.DirectionalLight('#ffd9b0', 3.4), b = []; l.position.set(-2, 2.4, 3); sz.add(l, new THREE.HemisphereLight('#aab4ff', '#6a5060', 2.4)); sz.fog = new THREE.Fog(0, 1, 2);
  const alt = r.getPixelRatio(), g = r.getSize(new THREE.Vector2()); r.setPixelRatio(1); r.setSize(n, n, false);
  for (const f of figuren) { const el = f.o.parent, p = f.p.clone(); f.p.set(0, 0, 0); f.o.rotation.y = 0; sz.add(f.o); f.mix.update(.4); f.o.updateMatrixWorld(true); const y = f.kopf ? f.kopf.getWorldPosition(V).y + .13 : f.hoch * .8, x = f.kopf ? V.x : 0; sz.background = S.TAG ? new THREE.Color(f.farbe).lerp(new THREE.Color('#ffffff'), .35) : new THREE.Color(f.farbe).multiplyScalar(.16); k.position.set(x + .35, y + .02, 2.0); k.lookAt(x, y + .02, 0); r.render(sz, k); b.push(r.domElement.toDataURL('image/jpeg', .88)); el.add(f.o); f.p.copy(p); }
  r.setPixelRatio(alt); r.setSize(g.x, g.y, false); return b;
}
