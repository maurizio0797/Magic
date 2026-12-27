// Hohes Gras und wilde Wesen, die darin herumlaufen. Dazu dein Begleiter.
import * as THREE from 'three';
import * as S from '../stoffe.js';
import * as G from '../gelaende.js';
import { WIESEN, ARTEN } from './daten.js';
import { Tier, mass } from './modelle.js';
const zuf = (a, b) => a + Math.random() * (b - a), rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
let baeume = null;
export const platt = { value: new THREE.Vector3(0, 0, 0) };      // Kampfplatz: hier liegt das Gras flach. x, z, Radius
export function frei(x, z, r = .6) { const s = G.stand(x, z, G.hoehe(x, z) + .3); return s.art === 'boden' && !G.fest(x, s.h + .7, z, r) ? s.h : null; }
export function naherBaum(x, z) { if (!baeume) { baeume = new Map(); for (const o of G.K.orte) { const q = o.stein, k = Math.floor(q[0] / 12) + '_' + Math.floor(q[2] / 12); baeume.has(k) || baeume.set(k, []); baeume.get(k).push([q[0], q[2], 2.6]); } for (const [n, r] of [['linde', 1], ['eiche', 1], ['kirsche', 1], ['tanne', 1.6], ['tanne2', 1.6], ['busch', .8], ['bluetenbusch', .8], ['fels1', 1.2], ['fels2', .8], ['stand1', 3], ['stand2', 3], ['stand3', 3]]) for (const q of G.K.inst[n] || []) { const k = Math.floor(q[0] / 12) + '_' + Math.floor(q[2] / 12); baeume.has(k) || baeume.set(k, []); baeume.get(k).push([q[0], q[2], r * (q[4] || 1)]); } } let m = Math.hypot(G.K.brunnen[0] - x, G.K.brunnen[2] - z) - 5.6; const a = Math.floor(x / 12), b = Math.floor(z / 12); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const q of baeume.get((a + i) + '_' + (b + j)) || []) m = Math.min(m, Math.hypot(q[0] - x, q[1] - z) - q[2]); return m; }

function buschel() {               // ein Bueschel: sieben breite Halme
  const P = [], N = [], H = [], I = [], w = rnd(77); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283 + w() * .6, r = .06 + w() * .16, x = Math.cos(a) * r, z = Math.sin(a) * r, l = .42 + w() * .28, b = .055 + w() * .03, nx = Math.cos(a + 1.57 * (i % 2 ? .4 : 1)), nz = Math.sin(a + 1.57 * (i % 2 ? .4 : 1)), au = .14 + w() * .16, o = P.length / 3; for (const [t, br] of [[0, .7], [.5, 1], [.82, .6]]) for (const s of [-1, 1]) { P.push(x + nx * b * br * s + Math.cos(a) * au * t * t, l * t, z + nz * b * br * s + Math.sin(a) * au * t * t); H.push(t); } P.push(x + Math.cos(a) * au, l, z + Math.sin(a) * au); H.push(1); for (let k = 0; k < 7; k++) N.push(0, 1, 0); I.push(o, o + 1, o + 2, o + 2, o + 1, o + 3, o + 2, o + 3, o + 4, o + 4, o + 3, o + 5, o + 4, o + 5, o + 6); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('hh', new THREE.Float32BufferAttribute(H, 1)); g.setIndex(I); return g;
}
export function baueHochgras(szene, pc) {
  const g = buschel(), m = S.mitHimmel(new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), s => { Object.assign(s.uniforms, { uZeitV: S.zeit, uSp: S.spieler, uPl: platt }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float hh; uniform float uZeitV; uniform vec3 uSp; uniform vec3 uPl; varying float vH; varying float vT;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvH=hh; vec3 o_=instanceMatrix[3].xyz; vT=fract(o_.x*.37+o_.z*.71); float w_=sin(uZeitV*1.9+o_.x*.5+o_.z*.35)*.09+sin(uZeitV*4.3+o_.x*2.)*.025; vec2 d_=o_.xz-uSp.xz; float l_=length(d_); transformed.xz+=(vec2(w_,w_*.5)+d_/max(l_,.05)*smoothstep(1.3,.2,l_)*.42)*hh*hh; transformed.y*=1.-.35*smoothstep(1.1,.2,l_)*hh; transformed*=1.-.86*smoothstep(uPl.z,uPl.z*.8,distance(o_.xz,uPl.xy));'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vH; varying float vT;').replace('#include <map_fragment>', 'diffuseColor.rgb=mix(vec3(.030,.200,.075),mix(vec3(.110,.560,.130),vec3(.240,.680,.120),step(.5,vT)),smoothstep(.05,.95,vH));').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;'); });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), [b1] = G.bodenBilder(), c = document.createElement('canvas'); c.width = c.height = 800; const cx = c.getContext('2d', { willReadFrequently: true }); cx.drawImage(b1, 0, 0, 800, 800); const D = cx.getImageData(0, 0, 800, 800).data, weg = (x, z) => { const i = (Math.floor(z + 400) * 800 + Math.floor(x + 400)) * 4; return Math.max(D[i], D[i + 1]) / 255; };
  return WIESEN.map((w, k) => {
    const r = rnd(k * 911 + 17), flecken = [], ort = []; for (let v = 0; v < 90 && flecken.length < 7; v++) { const a = r() * 6.283, q = Math.sqrt(r()) * (w.r - 6), x = w.x + Math.cos(a) * q, z = w.z + Math.sin(a) * q, R = 4.5 + r() * 4; if (frei(x, z, 1) === null || weg(x, z) > .3 || flecken.some(f => Math.hypot(f.x - x, f.z - z) < (f.r + R) * .8)) continue; flecken.push({ x, z, r: R }); }
    for (const f of flecken) { const d = pc ? .52 : .66; for (let x = -f.r; x <= f.r; x += d) for (let z = -f.r; z <= f.r; z += d) { const X = f.x + x + (r() - .5) * d, Z = f.z + z + (r() - .5) * d, l = Math.hypot(x, z) / f.r; if (l > .86 + .14 * Math.sin(Math.atan2(z, x) * 5 + k) || weg(X, Z) > .28 || naherBaum(X, Z) < .1) continue; const y = frei(X, Z, .2); if (y === null) continue; ort.push([X, y - .03, Z, r() * 6.28, .85 + r() * .4]); } }
    const o = new THREE.InstancedMesh(g, m, Math.max(ort.length, 1)); ort.forEach(([x, y, z, a, s], i) => o.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), Q.setFromAxisAngle(Y, a), new THREE.Vector3(s, s, s)))); o.count = ort.length; o.receiveShadow = true; o.computeBoundingSphere(); szene.add(o); return { ...w, flecken, o };
  });
}
export class Wild {
  constructor(szene, wiesen, pc, zauber) { Object.assign(this, { szene, wiesen, pc, zauber }); this.t = []; this.ruhe = 0; this.uhr = 0; this.max = pc ? 9 : 6; this.an = true; }
  leeren(ausser) { for (const t of this.t) if (t !== ausser) this.nimm(t); this.t = ausser ? [ausser] : []; }
  nimm(t) { t.schild?.remove(); t.weg(); }
  weg(t) { this.nimm(t); this.t = this.t.filter(q => q !== t); }
  wiese(p) { return this.wiesen.find(w => Math.hypot(w.x - p.x, w.z - p.z) < w.r + 4); }
  neu(held) {
    const w = this.wiesen.find(q => Math.hypot(q.x - held.p.x, q.z - held.p.z) < q.r + 45); if (!w || !w.flecken.length) return; for (let v = 0; v < 12; v++) {
      const f = w.flecken[Math.floor(Math.random() * w.flecken.length)], a = Math.random() * 6.28, q = Math.random() * (f.r + 1.5), x = f.x + Math.cos(a) * q, z = f.z + Math.sin(a) * q, d = Math.hypot(x - held.p.x, z - held.p.z), y = frei(x, z, .6); if (y === null || d < 11 || d > 62 || naherBaum(x, z) < .5) continue;
      let s = 0; for (const e of w.w) s += e[1]; s *= Math.random(); const art = w.w.find(e => (s -= e[1]) <= 0)?.[0] || w.w[0][0], t = new Tier(art, { linie: this.pc }); t.p.set(x, y, z); t.ry = Math.random() * 6.28; t.stufe = Math.floor(zuf(w.s[0], w.s[1] + 1)); t.w = w; t.wart = zuf(0, 3); t.mut = ARTEN[art].fang < .5 ? 1 : Math.random() < .5 ? 1 : -1; t.alter = 0;
      const e = t.schild = document.createElement('div'); e.innerHTML = '<b></b><span></span>'; e.children[0].textContent = art; e.children[1].textContent = 'Stufe ' + t.stufe; e.className = 'wild'; document.querySelector('#namen').append(e); this.szene.add(t.o); this.t.push(t); return t;
    }
  }
  bewege(dt, held, kam, frei_) {   // gibt das Wesen zurueck, das dich beruehrt
    if (!this.an) return null; this.ruhe -= dt; if ((this.uhr -= dt) < 0) { this.uhr = .7; if (this.t.length < this.max) this.neu(held); } let kontakt = null; const V = new THREE.Vector3();
    for (const t of [...this.t]) {
      const dx = held.p.x - t.p.x, dz = held.p.z - t.p.z, d = Math.hypot(dx, dz); t.alter += dt; if (d > 85) { this.weg(t); continue; } let tempo = 0, soll = null; const nah = frei_ && d < 8 && this.ruhe <= 0, gt = .5 + ARTEN[t.art].w[3] / 90;
      if (nah) { if (!t.gesehen) { t.gesehen = true; t.wart = .45; t.akt || t.mache('jubel', .4); t.ausruf = 1.1; } if ((t.wart -= dt) < 0) { soll = Math.atan2(dx, dz) + (t.mut < 0 ? Math.PI : 0); tempo = gt * (t.mut < 0 ? 2.1 : 2.5); } else t.dreheZu(Math.atan2(dx, dz), dt, 9); }
      else { if (d > 13) t.gesehen = false; if (t.ziel) { const a = t.ziel.x - t.p.x, b = t.ziel.z - t.p.z; if (Math.hypot(a, b) < .3 || (t.dauer -= dt) < 0) { t.ziel = null; t.wart = zuf(1, 5); } else { soll = Math.atan2(a, b); tempo = gt; } } else if ((t.wart -= dt) < 0) { const f = t.w.flecken[Math.floor(Math.random() * t.w.flecken.length)], a = Math.random() * 6.28, q = Math.hypot(f.x - t.p.x, f.z - t.p.z) < 16 ? f : t.p; t.ziel = { x: q.x + Math.cos(a) * zuf(1, 5), z: q.z + Math.sin(a) * zuf(1, 5) }; t.dauer = 6; } }
      if (soll !== null) { t.dreheZu(soll, dt); const x = t.p.x + Math.sin(t.ry) * tempo * dt, z = t.p.z + Math.cos(t.ry) * tempo * dt; if (frei(x, z, .45) !== null && Math.hypot(x - t.w.x, z - t.w.z) < t.w.r + 9) { t.p.x = x; t.p.z = z; } else { t.ziel = null; tempo = 0; if (nah && t.mut < 0) t.mut = 1; t.ry += 1.4; } }
      t.p.y += (G.stand(t.p.x, t.p.z, t.p.y + .3).h - t.p.y) * Math.min(dt * 12, 1); t.o.visible = d < 60; if (d < 45) t.bewege(dt, tempo); t.netz.castShadow = d < 24;
      if (t.ausruf > 0) t.ausruf -= dt; V.copy(t.p); V.y += t.hoch + t.flug + .28; V.project(kam); const an = d < 13 && V.z < 1 && Math.abs(V.x) < 1.05 && Math.abs(V.y) < 1.05 && frei_; t.schild.classList.toggle('da', an); t.schild.classList.toggle('ausruf', t.ausruf > 0); if (an) t.schild.style.transform = `translate(-50%,-100%) translate(${((V.x * .5 + .5) * innerWidth).toFixed(1)}px,${((.5 - V.y * .5) * innerHeight).toFixed(1)}px)`;
      if (frei_ && this.ruhe <= 0 && d < .75 + t.dick * .7 && Math.abs(held.p.y - t.p.y) < 1.8) kontakt = t;
    } return kontakt;
  }
}
export class Begleiter {
  constructor(szene) { this.szene = szene; this.t = null; }
  setze(art, held) { if (this.t?.art === art) return; if (this.t) this.t.weg(); this.t = null; if (!art) return; this.t = new Tier(art); this.t.p.copy(held.p); this.t.p.x += 1; this.szene.add(this.t.o); }
  zeige(v, held) { this.aus = !v; if (!this.t) return; this.t.o.visible = v; if (v) { const a = held.ry + 2.6; this.t.p.set(held.p.x + Math.sin(a) * 1.5, held.p.y, held.p.z + Math.cos(a) * 1.5); this.t.ry = held.ry; } }
  bewege(dt, held) {
    const t = this.t; if (!t || !t.o.visible) return; const ab = 1.25 + t.dick * .8, zx = held.p.x - Math.sin(held.ry) * ab + Math.cos(held.ry) * .75, zz = held.p.z - Math.cos(held.ry) * ab - Math.sin(held.ry) * .75, dx = zx - t.p.x, dz = zz - t.p.z, d = Math.hypot(dx, dz); if (Math.hypot(held.p.x - t.p.x, held.p.z - t.p.z) > 16) { t.p.set(zx, held.p.y, zz); return; }
    let tempo = 0; this.los = held.tempo > .4 || d > 2.6 || this.los && d > .5; if (this.los && d > .15) { tempo = Math.min(d * 2.6, Math.max(held.tempo * 1.25, 2.6)); t.dreheZu(Math.atan2(dx, dz), dt, 9); t.p.x += dx / d * tempo * dt; t.p.z += dz / d * tempo * dt; G.schiebe(t.p, .3); } else t.dreheZu(Math.atan2(held.p.x - t.p.x, held.p.z - t.p.z), dt, 3);
    const s = G.stand(t.p.x, t.p.z, t.p.y + .5); t.p.y += (Math.max(s.h, held.p.y - 1.2 > s.h ? held.p.y - .4 : s.h) - t.p.y) * Math.min(dt * 11, 1); t.bewege(dt, tempo); t.netz.castShadow = true;
  }
}
