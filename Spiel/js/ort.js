// Baut aus einer Karte eine sichtbare Welt: Boden, Haeuser, Pflanzen, Dinge.
import * as THREE from 'three';
import * as S from './stoffe.js';
import { schein } from './stoffe.js';
import { baueBoden, hoehen, STUFE } from './boden.js';
import * as B from './bau.js';
const { L } = B, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), SK = new THREE.Vector3(), OBEN = new THREE.Vector3(0, 1, 0);
const vorrat = {}, hol = (n, f) => vorrat[n] ||= f();
export const formen = { leiste: null };   // Bauteile aus bauten.glb
const geoDing = n => hol('d_' + n, () => B.baue(B.DINGE[n])), geoMoebel = n => hol('m_' + n, () => B.baue(B.MOEBEL[n]));

class Schar {                             // viele gleiche Dinge, gezeichnet wird nur, was nah ist
  constructor(gruppe, geo, stoff, { linie = false, schatten = true, weit = 15 } = {}) { this.l = []; this.geo = geo.clone(); this.stoff = stoff; this.linie = linie; this.schatten = schatten; this.weit = weit; this.gruppe = gruppe; }
  dazu(x, y, z, s = 1, ry = 0, sy = s) { this.l.push([x, z, new THREE.Matrix4().compose(P.set(x, y, z), Q.setFromAxisAngle(OBEN, ry), SK.set(s, sy, s)).toArray()]); }
  fertig() { const n = this.l.length; if (!n) return this; const g = this.geo; g.setAttribute('ton', new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3)); this.i = [new THREE.InstancedMesh(g, this.stoff, n)]; if (this.linie) { const l = new THREE.InstancedMesh(g, B.stoffe().linie, n); l.instanceMatrix = this.i[0].instanceMatrix; this.i.push(l); } this.i[0].castShadow = this.schatten; this.i[0].receiveShadow = true; for (const i of this.i) { i.frustumCulled = false; this.gruppe.add(i); } return this; }
  zeige(x, z, b, t) { if (!this.i) return; const a = this.i[0].instanceMatrix; let c = 0; for (const [X, Z, m] of this.l) if (Math.abs(X - x) < b && Z - z < t && z - Z < t * 1.35) a.array.set(m, c++ * 16); for (const i of this.i) i.count = c; a.needsUpdate = true; }
}
const glutBild = f => { const m = new THREE.SpriteMaterial({ map: schein, color: f, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }); return new THREE.Sprite(m); };
const flammenForm = () => hol('flamme', () => { const g = new THREE.SphereGeometry(.5, 12, 10); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) + .5, k = y < .35 ? 1 : 1 - ((y - .35) / .65) ** 1.3; p.setXYZ(i, p.getX(i) * k * .8, y * 1.35, p.getZ(i) * k * .8); } return g; });
class Flamme { constructor(s = .4, f1 = '#ff7a1a', f2 = '#ffe06a') { this.o = new THREE.Group(); this.a = new THREE.Mesh(flammenForm(), new THREE.MeshBasicMaterial({ color: f1, fog: false })); this.b = new THREE.Mesh(flammenForm(), new THREE.MeshBasicMaterial({ color: f2, fog: false })); this.b.scale.setScalar(.58); this.b.position.z = .14; this.o.add(this.a, this.b); this.g = glutBild(f1); this.g.scale.setScalar(5); this.g.position.y = .5; this.g.material.opacity = .6; this.o.add(this.g); this.s = s; this.r = Math.random() * 9; } bewege(t) { const k = this.s, w = Math.sin(t * 11 + this.r) * .10 + Math.sin(t * 17.3 + this.r * 2) * .07; this.o.scale.set(k * (1 - w * .5), k * (1 + w), k * (1 - w * .5)); this.o.rotation.z = Math.sin(t * 7 + this.r) * .10; } }

export class Ort {
  constructor(K) { this.K = K; this.g = new THREE.Group(); const h = this.h = hoehen(K); this.schar = {}; this.teile = []; this.zuletzt = [1e9, 0]; K.innen ? this.innen() : this.aussen(); this.dinge(); for (const s of Object.values(this.schar)) s.fertig(); }
  fuss(x, z) { return this.h.fuss(x, z); }
  viel(n, geo, stoff, o) { return this.schar[n] ||= new Schar(this.g, geo(), stoff, o); }
  form(name, x, z, b, t, hoch, { ry = 0, y = 0, linie = true } = {}) {   // Bauwerk aus bauten.glb auf Feldmass bringen
    const o = new THREE.Group(); for (const [n, st] of [[name, 'welt'], [name + '_laub', 'laub']]) { const q = formen.leiste[n]; if (!q) continue; const g = q.clone(); g.deleteAttribute('ton'); g.rotateY(ry); g.computeBoundingBox(); const bb = g.boundingBox; if (st === 'welt' || !this.mass) this.mass = [b / (bb.max.x - bb.min.x), hoch, t / (bb.max.z - bb.min.z), (bb.max.x + bb.min.x) / 2, (bb.max.z + bb.min.z) / 2]; const [sx, sy, sz, mx, mz] = this.mass; g.translate(-mx, 0, -mz); g.scale(sx, sy, sz); g.computeBoundingSphere(); o.add(B.netz(g, { linie: linie && st === 'welt', stoff: B.stoffe()[st] })); } this.mass = null; o.position.set(x, y, z); this.g.add(o); return o;
  }
  aussen() {
    const K = this.K, { g } = this, st = B.stoffe(), y0 = e => e * STUFE, r = (() => { let s = 99; return () => (s = (s * 16807) % 2147483647) / 2147483647; })(); g.add(baueBoden(K)); const name = { 7: 'zauberhaus' };
    for (const o of K.obj) {
      const { art, x, z } = o, y = y0(o.e), stell = (geo, k = 1, ry = 0) => { const m = B.netz(geo); m.position.set(x, y, z); m.scale.setScalar(k); m.rotation.y = ry; g.add(m); return m; };
      if (art === 'baum') this.viel('baum' + o.v, () => B.baum(o.v), st.welt, { linie: true }).dazu(x + (r() - .5) * .3, y, z + (r() - .5) * .3, .92 + r() * .26, r() * 6.28);
      else if (art === 'busch') this.viel('busch', () => B.busch(), st.welt, { linie: true }).dazu(x + (r() - .5) * .12, y, z, .92 + r() * .3, r() * 6.28);
      else if (art === 'hecke') this.viel('hecke', B.hecke, st.welt, { linie: true }).dazu(x, y, z, 1, r() < .5 ? 0 : 3.14);
      else if (art === 'fels') this.viel('fels', () => B.fels(), st.welt, { linie: true }).dazu(x, y, z, .95 + r() * .15, r() * 6.28);
      else if (art === 'salzfels') this.viel('salzfels', B.salzfels, st.welt).dazu(x, y, z, .95 + r() * .2, r() * 6.28);
      else if (art === 'haus') { const t = K.tuer.get(K.i(o.x - .5, o.z + 1.5)); stell(B.haus(o, t?.zu || '')); }
      else if (art === 'bruecke') stell(B.bruecke());
      else if (art === 'hoehle') stell(B.hoehlenTor());
      else if (art === 'dionysius') this.form(art, x, z + .1, 17.4, 6.7, .235);
      else if (art === 'basilika') this.form(art, x, z, 12.4, 8.6, .175);
      else if (art === 'falkenhof') this.form(art, x, z, 11.8, 12.6, .30);
      else if (art === 'bentlage') this.form(art, x, z, 16.6, 12.7, .27);
      else if (art === 'gradierwerk') this.form(art, x, z, 16.8, 3.6, .24, { y });
      else if (art === 'muehle') this.form(art, x, z, 4.9, 6.7, .25);
      else if (art === 'rad') { const q = this.rad = new THREE.Group(), w = this.form('muehlrad', 0, 0, 2.9, .75, .3625); q.add(w); q.position.set(65.35, .75, 29.5); q.rotation.y = Math.PI / 2; g.add(q); }
      else if (art === 'zauberbaum') { this.form(art, x, z - .2, 3.4, 3, .30, { y }); }
      else if (art === 'portal') this.portal(x, z);
      else if (art === 'brunnen') this.form(art, x, z, 2.9, 2.9, .40);
      else if (formen.leiste[art]) { const s = { laterne: .55, bank: .62, fass: .82, kisten: .62, stand1: .56, stand2: .56, stand3: .56 }[art] || .6; if (['laterne', 'bank', 'fass'].includes(art)) this.viel(art, () => { const q = formen.leiste[art].clone(); return q; }, st.welt, { linie: true }).dazu(x, y, z, s, art === 'laterne' ? 0 : art === 'fass' ? r() * 6 : 0); else { const q = formen.leiste[art].clone(); q.deleteAttribute('ton'); q.computeBoundingBox(); q.translate(-(q.boundingBox.max.x + q.boundingBox.min.x) / 2, 0, -(q.boundingBox.max.z + q.boundingBox.min.z) / 2); stell(q, s); } }
    }
    for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) { const b = K.boden(x, y), e = y0(K.ebene(x, y)), X = x + .5, Z = y + .5, i = K.i(x, y);
      if (b === '"') this.viel('hoch', B.hochgras, st.blatt, { schatten: false }).dazu(X, e, Z, 1, r() * 6.28, .85 + r() * .3); else if (b === '*') { const f = ['#ff5f7e', '#ffd23f', '#ffffff', '#b98cff', '#ff9a4a'][Math.floor(r() * 5)]; this.viel('bl' + f, () => B.blumen(f), st.blatt, { schatten: false }).dazu(X, e, Z, 1.15, r() * 6.28); } else if (b === '.' && !K.fest[i] && r() < .55) this.viel('gras', B.grasbuschel, st.blatt, { schatten: false }).dazu(x + r(), e, y + r(), .8 + r() * .7, r() * 6.28);
      if (b === 'B') this.viel('steg', () => geoDing('steg'), st.welt, { linie: true }).dazu(X, .02, Z);
      if (b === 's') { const m = B.netz(hol('treppe', B.treppe)); m.position.set(X, e, Z); g.add(m); } }
  }
  portal(x, z) { const o = this.form('portal', x, z, 6.8, 2.8, .50); const m = new THREE.Mesh(new THREE.CircleGeometry(1.45, 48), new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: S.himmelUniformen, vertexShader: 'varying vec2 vU; void main(){ vU=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec2 vU; ${S.HIMMEL} void main(){ float r=length(vU),a=atan(vU.y,vU.x); float s=rauschen(vec2(a*2.5+log(r+.05)*4.-uZeit*1.2,r*5.-uZeit*.8)); float t=rauschen(vec2(cos(a+r*5.-uZeit)*3.,sin(a+r*5.-uZeit)*3.+r*4.)); vec3 c=mix(vec3(.18,.05,.55),vec3(.10,.65,.95),s); c=mix(c,vec3(1.,.85,.45),smoothstep(.58,.9,t)); c=mix(vec3(1.),c,smoothstep(0.,.4,r)); float e=smoothstep(1.,.86,r); gl_FragColor=vec4(c,e); }` })); m.position.set(x - .16, 1.75, z + .1); this.g.add(m); }
  innen() {
    const K = this.K, b = new B.Bau(), hol = K.hoehle, stein = K.g.includes('t'), w = hol ? [L.fels, '#8a7a88', '#5a4c5c'] : K.kirche || K.name === 'kloster' ? [L.sand, '#ffe9cc', '#c8a888'] : K.name === 'schmiede' ? [L.ziegel, '#ffc8a8', '#a8705a'] : K.name === 'muehle' ? [L.bretter, '#e0b080', '#9a6a44'] : [L.farbe, { zauberhaus: '#8fb0e8', hanne: '#ffc890', laden: '#a8d890' }[K.name], '#7a5038'];
    const hell = K.name === 'zauberhaus' ? '#e0a062' : '#e8b070';
    for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) { const c = K.boden(x, y), X = x + .5, Z = y + .5; if (c === 'V') continue;
      if (c === 'W') { const sued = K.boden(x, y + 1), nord = K.boden(x, y - 1), offen = sued !== 'W' && sued !== 'V' && K.in(x, y + 1), H = offen ? hol ? 1.35 : 1.9 : nord !== 'W' && K.in(x, y - 1) && nord !== 'V' ? .32 : offen ? 1.9 : hol ? 1.35 : 1.9, hh = !offen && nord === 'W' && !hol && (x === 0 || x === K.b - 1) ? 1.9 : H; const V = y === K.h - 1 ? .3 : hh; b.kasten(X, -.1, Z, 1, V + .1, 1, w[0], w[1], .5); b.kasten(X, V, Z, 1.0, .06, 1.0, L.farbe, hol ? '#2c2032' : w[2]); if (offen && !hol) { b.kasten(X, 0, Z + .5, 1, .3, .05, L.holz, w[2], 1); b.kasten(X, V - .12, Z + .5, 1, .12, .06, L.holz, w[2], 1); if (x % 3 === 2 && y === 0 && !'RO'.includes(' ')) { b.kasten(X, .72, Z + .5, .72, .8, .05, L.holz, '#fff6e2', 1); b.flaeche([[X - .28, .8, Z + .54], [X + .28, .8, Z + .54], [X + .28, 1.44, Z + .54], [X - .28, 1.44, Z + .54]], K.kirche ? L.bunt : L.fenster, '#ffffff'); } } continue; }
      const n = (x * 7 + y * 13) % 5 * .02; b.flaeche([[x, 0, y + 1], [x + 1, 0, y + 1], [x + 1, 0, y], [x, 0, y]], hol ? L.erde : stein ? K.name === 'schmiede' ? L.pflaster : L.farbe : L.holz, hol ? '#cbb0a4' : stein ? K.name === 'schmiede' ? '#e0d4d0' : (x + y) % 2 ? '#efe4d8' : '#c9b8c8' : new THREE.Color(hell).offsetHSL(0, 0, n - .03 + (y % 2) * .02), hol ? .45 : .8);
    }
    const teppich = (x, y, u, t, f, f2) => { b.kasten(x, .0, y, u, .025, t, L.farbe, f2); b.kasten(x, .012, y, u - .22, .025, t - .22, L.stoff, f, .8); };
    if (K.name === 'zauberhaus') teppich(5.5, 5, 5.2, 3.2, '#ff9a8a', '#8a3a5a'); if (K.name === 'hanne') teppich(4.5, 4.2, 4, 2.8, '#a8e08a', '#3f7a4a'); if (K.name === 'laden') teppich(4.5, 5.6, 2.6, 2, '#ffd880', '#a8683c'); if (K.kirche) { b.kasten(6.5, 0, 10.6, 1.6, .02, 7.2, L.farbe, '#b83a4a'); b.rund(6.5, 0, 6.5, 2.1, 2.1, .02, L.farbe, '#e8b84a', 40); b.rund(6.5, .012, 6.5, 1.85, 1.85, .02, L.farbe, '#4a5ab0', 40); } if (K.name === 'kloster') teppich(7.5, 6.4, 3.4, 3.6, '#c0a0ff', '#5a3a8a'); if (K.tuer.size && !hol) { const [i] = [...K.tuer.keys()], x = i % K.b, y = Math.floor(i / K.b); b.kasten(x + .5, .005, y + .3, .9, .03, .7, L.stoff, '#e06a5a', 1); }
    const n = B.netz(b.fertig(), { linie: false }); this.g.add(n);
    for (const o of K.obj) { const m = B.netz(geoMoebel(o.art)); m.position.set(o.x, 0, o.z); if (o.art === 'hocker' || o.art === 'fass' || o.art === 'fels') m.rotation.y = o.x * 2.3; this.g.add(m); }
  }
  dinge() {
    const { K } = this; for (const d of K.ding) {
      if (d.art === 'tuer') continue; const o = new THREE.Group(), t = { d }; o.position.set(d.x + .5, K.ebene(d.x, d.y) * STUFE, d.y + .5); this.g.add(o); if (d.art !== 'stein') o.add(B.netz(geoDing(d.art)));
      if (d.art === 'stein') {
        const u = d.wild ? -.1 : .36, m = t.m = new THREE.MeshStandardMaterial({ color: d.farbe, roughness: .25, flatShading: true, fog: false }); t.f = new THREE.Color(d.farbe); t.k = new THREE.Group(); if (!d.wild) o.add(this.klein('steinsockel', .30));
        for (const [x, z, q, a] of [[0, 0, 1, 0], [.2, .1, .52, -.35], [-.19, .08, .6, .32], [.03, -.17, .45, .1]]) { const w = new THREE.Group(); for (const [e, h] of [[new THREE.CylinderGeometry(.13, .17, .72, 6), .36], [new THREE.ConeGeometry(.13, .24, 6), .84]]) { const n = new THREE.Mesh(e, m); n.position.y = h; n.castShadow = true; n.add(new THREE.Mesh(e, B.stoffe().linie)); w.add(n); } w.position.set(x, 0, z); w.rotation.z = a; w.scale.setScalar(q); t.k.add(w); }
        t.k.position.y = t.u = u; o.add(t.k); t.glut = glutBild(d.farbe); t.glut.position.y = u + .6; t.glut.scale.setScalar(d.wild ? 3.2 : 4.8); o.add(t.glut);
      } else if (d.art === 'fackel') { t.flamme = new Flamme(.42); t.flamme.o.position.y = .86; o.add(t.flamme.o); }
      else if (d.art === 'kerze') { t.flamme = new Flamme(.24, '#ff9a2a', '#fff0a0'); t.flamme.o.position.y = .84; o.add(t.flamme.o); }
      if (t.k || t.flamme) this.teile.push(t);
    }
  }
  klein(n, s) { const q = hol('k_' + n + s, () => { const g = formen.leiste[n].clone(); g.deleteAttribute('ton'); g.scale(s, s, s); return g; }); return B.netz(q); }
  zeige(x, z, b, t) { if (Math.hypot(x - this.zuletzt[0], z - this.zuletzt[1]) < 1 && this.zuletzt[2] === b) return; this.zuletzt = [x, z, b]; for (const s of Object.values(this.schar)) s.zeige(x, z, b + 2.5, t + 2.5); }
  bewege(t) {
    if (this.rad) this.rad.children[0].rotation.z = t * .7;
    for (const q of this.teile) { const { d } = q; if (q.flamme) { q.flamme.bewege(t); continue; } const p = .5 + .5 * Math.sin(t * 2 + d.x); q.m.emissive.copy(q.f).multiplyScalar(.61 + p * .25); q.glut.material.opacity = .45 + p * .2; if (!d.wild) { q.k.rotation.y = t * .35; q.k.position.y = q.u + .12 + Math.sin(t * 1.6 + d.y) * .05; } }
  }
}
