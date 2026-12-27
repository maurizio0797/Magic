// Baut aus einer Karte eine sichtbare Welt: Boden, Haeuser, Pflanzen, Dinge zum Benutzen.
import * as THREE from 'three';
import * as S from '../stoffe.js';
import { schein } from '../welt.js';
import { baueBoden, hoehen, STUFE } from './boden.js';
import * as B from './bau.js';
import { STEINE } from './karte.js';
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
export class Flamme { constructor(s = .4, f1 = '#ff7a1a', f2 = '#ffe06a') { this.o = new THREE.Group(); this.a = new THREE.Mesh(flammenForm(), new THREE.MeshBasicMaterial({ color: f1, fog: false })); this.b = new THREE.Mesh(flammenForm(), new THREE.MeshBasicMaterial({ color: f2, fog: false })); this.b.scale.setScalar(.58); this.b.position.z = .14; this.o.add(this.a, this.b); this.g = glutBild(f1); this.g.scale.setScalar(5); this.g.position.y = .5; this.g.material.opacity = .6; this.o.add(this.g); this.s = s; this.r = Math.random() * 9; this.an = 0; this.o.visible = false; } bewege(t, dt, an) { this.an += ((an ? 1 : 0) - this.an) * (1 - Math.exp(-dt * 6)); this.o.visible = this.an > .02; const k = this.s * this.an, w = Math.sin(t * 11 + this.r) * .10 + Math.sin(t * 17.3 + this.r * 2) * .07; this.o.scale.set(k * (1 - w * .5), k * (1 + w), k * (1 - w * .5)); this.o.rotation.z = Math.sin(t * 7 + this.r) * .10; } }

function kristallStoff(f) { const m = new THREE.MeshStandardMaterial({ color: f, roughness: .25, flatShading: true, fog: false }); m.emissive.set(f); return m; }
export class Ort {
  constructor(K, regeln) { this.K = K; this.regeln = regeln; this.g = new THREE.Group(); const h = this.h = hoehen(K); this.schar = {}; this.an = []; this.teile = new Map(); this.zuletzt = [1e9, 0]; K.innen ? this.innen() : this.aussen(); this.dinge(); for (const s of Object.values(this.schar)) s.fertig(); }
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
      else if (formen.leiste[art]) { const s = { laterne: .55, bank: .62, fass: .82, kisten: .62, stand1: .56, stand2: .56, stand3: .56 }[art] || .6; if (['laterne', 'bank', 'fass'].includes(art)) this.viel(art, () => { const q = formen.leiste[art].clone(); return q; }, st.welt, { linie: true }).dazu(x, y, z, s, art === 'laterne' ? 0 : art === 'fass' ? r() * 6 : 0); else { const q = formen.leiste[art].clone(); q.deleteAttribute('ton'); q.computeBoundingBox(); q.translate(-(q.boundingBox.max.x + q.boundingBox.min.x) / 2, 0, -(q.boundingBox.max.z + q.boundingBox.min.z) / 2); stell(q, s); } if (art === 'laterne') (this.lampen ||= []).push([x, y + 1.9, z]); }
    }
    for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) { const b = K.boden(x, y), e = y0(K.ebene(x, y)), X = x + .5, Z = y + .5, i = K.i(x, y);
      if (b === '"') this.viel('hoch', B.hochgras, st.blatt, { schatten: false }).dazu(X, e, Z, 1, r() * 6.28, .85 + r() * .3); else if (b === '*') { const f = ['#ff5f7e', '#ffd23f', '#ffffff', '#b98cff', '#ff9a4a'][Math.floor(r() * 5)]; this.viel('bl' + f, () => B.blumen(f), st.blatt, { schatten: false }).dazu(X, e, Z, 1.15, r() * 6.28); } else if (b === '.' && !K.fest[i] && r() < .55) this.viel('gras', B.grasbuschel, st.blatt, { schatten: false }).dazu(x + r(), e, y + r(), .8 + r() * .7, r() * 6.28);
      if (b === 's') { const m = B.netz(hol('treppe', B.treppe)); m.position.set(X, e, Z); g.add(m); } }
  }
  portal(x, z) { const o = this.form('portal', x, z, 6.8, 2.8, .50); const m = this.wirbel = new THREE.Mesh(new THREE.CircleGeometry(1.45, 48), new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: { ...S.himmelUniformen, uAn: { value: 0 } }, vertexShader: 'varying vec2 vU; void main(){ vU=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec2 vU; uniform float uAn; ${S.HIMMEL} void main(){ float r=length(vU),a=atan(vU.y,vU.x); float s=rauschen(vec2(a*2.5+log(r+.05)*4.-uZeit*1.2,r*5.-uZeit*.8)); float t=rauschen(vec2(cos(a+r*5.-uZeit)*3.,sin(a+r*5.-uZeit)*3.+r*4.)); vec3 c=mix(vec3(.18,.05,.55),vec3(.10,.65,.95),s); c=mix(c,vec3(1.,.85,.45),smoothstep(.58,.9,t)); c=mix(vec3(1.),c,smoothstep(0.,.4,r)); float e=smoothstep(1.,.86,r); gl_FragColor=vec4(c,e*uAn*step(r,uAn*1.1)); }` })); m.position.set(x - .16, 1.75, z + .1); this.g.add(m); }
  innen() {
    const K = this.K, b = new B.Bau(), hol = K.zone === 9, stein = K.g.includes('t'), w = hol ? [L.fels, '#8a7a88', '#5a4c5c'] : K.kirche || K.name === 'kloster' ? [L.sand, '#ffe9cc', '#c8a888'] : K.name === 'schmiede' ? [L.ziegel, '#ffc8a8', '#a8705a'] : K.name === 'muehle' ? [L.bretter, '#e0b080', '#9a6a44'] : [L.farbe, { zauberhaus: '#8fb0e8', hanne: '#ffc890', laden: '#a8d890' }[K.name], '#7a5038'];
    const hell = K.name === 'zauberhaus' ? '#e0a062' : '#e8b070';
    for (let y = 0; y < K.h; y++) for (let x = 0; x < K.b; x++) { const c = K.boden(x, y), X = x + .5, Z = y + .5; if (c === 'V') continue;
      if (c === 'W') { const sued = K.boden(x, y + 1), nord = K.boden(x, y - 1), offen = sued !== 'W' && sued !== 'V' && K.in(x, y + 1), H = offen ? hol ? 1.35 : 1.9 : nord !== 'W' && K.in(x, y - 1) && nord !== 'V' ? .32 : offen ? 1.9 : hol ? 1.35 : 1.9, hh = !offen && nord === 'W' && !hol && (x === 0 || x === K.b - 1) ? 1.9 : H; const V = y === K.h - 1 ? .3 : hh; b.kasten(X, -.1, Z, 1, V + .1, 1, w[0], w[1], .5); b.kasten(X, V, Z, 1.0, .06, 1.0, L.farbe, hol ? '#2c2032' : w[2]); if (offen && !hol) { b.kasten(X, 0, Z + .5, 1, .3, .05, L.holz, w[2], 1); b.kasten(X, V - .12, Z + .5, 1, .12, .06, L.holz, w[2], 1); if (x % 3 === 2 && y === 0 && !'RO'.includes(' ')) { b.kasten(X, .72, Z + .5, .72, .8, .05, L.holz, '#fff6e2', 1); b.flaeche([[X - .28, .8, Z + .54], [X + .28, .8, Z + .54], [X + .28, 1.44, Z + .54], [X - .28, 1.44, Z + .54]], K.kirche ? L.bunt : L.fenster, '#ffffff'); } } continue; }
      if (c === 'o') { b.flaeche([[x, -.4, y + 1], [x + 1, -.4, y + 1], [x + 1, -.4, y], [x, -.4, y]], L.fels, '#3a5a78', .5); if (K.boden(x, y - 1) !== 'o') b.flaeche([[x, -.4, y], [x + 1, -.4, y], [x + 1, 0, y], [x, 0, y]], L.fels, '#6a5c70', .5); for (const s of [0, 1]) if (K.boden(x + (s ? 1 : -1), y) !== 'o') b.flaeche(s ? [[x + 1, -.4, y], [x + 1, -.4, y + 1], [x + 1, 0, y + 1], [x + 1, 0, y]].reverse() : [[x, -.4, y + 1], [x, -.4, y], [x, 0, y], [x, 0, y + 1]].reverse(), L.fels, '#6a5c70', .5); (this.teich ||= []).push([x, y]); continue; }
      const n = (x * 7 + y * 13) % 5 * .02; b.flaeche([[x, 0, y + 1], [x + 1, 0, y + 1], [x + 1, 0, y], [x, 0, y]], hol ? L.erde : stein ? K.name === 'schmiede' ? L.pflaster : L.farbe : L.holz, hol ? '#cbb0a4' : stein ? K.name === 'schmiede' ? '#e0d4d0' : (x + y) % 2 ? '#efe4d8' : '#c9b8c8' : new THREE.Color(hell).offsetHSL(0, 0, n - .03 + (y % 2) * .02), hol ? .45 : .8);
    }
    const teppich = (x, y, u, t, f, f2) => { b.kasten(x, .0, y, u, .025, t, L.farbe, f2); b.kasten(x, .012, y, u - .22, .025, t - .22, L.stoff, f, .8); };
    if (K.name === 'zauberhaus') teppich(5.5, 5, 5.2, 3.2, '#ff9a8a', '#8a3a5a'); if (K.name === 'hanne') teppich(4.5, 4.2, 4, 2.8, '#a8e08a', '#3f7a4a'); if (K.name === 'laden') teppich(4.5, 5.6, 2.6, 2, '#ffd880', '#a8683c'); if (K.kirche) { b.kasten(6.5, 0, 10.6, 1.6, .02, 7.2, L.farbe, '#b83a4a'); b.rund(6.5, 0, 6.5, 2.1, 2.1, .02, L.farbe, '#e8b84a', 40); b.rund(6.5, .012, 6.5, 1.85, 1.85, .02, L.farbe, '#4a5ab0', 40); } if (K.name === 'kloster') teppich(7.5, 6.4, 3.4, 3.6, '#c0a0ff', '#5a3a8a'); if (K.tuer.size && !hol) { const [i] = [...K.tuer.keys()], x = i % K.b, y = Math.floor(i / K.b); b.kasten(x + .5, .005, y + .3, .9, .03, .7, L.stoff, '#e06a5a', 1); }
    const n = B.netz(b.fertig(), { linie: false }); this.g.add(n);
    if (this.teich) { const m = new THREE.Mesh(new THREE.PlaneGeometry(4.0, 3.0).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#2f8fd8', transparent: true, opacity: .8, roughness: .2 })); const xs = this.teich.map(t => t[0]), ys = this.teich.map(t => t[1]); m.scale.set((Math.max(...xs) - Math.min(...xs) + 1) / 4, 1, (Math.max(...ys) - Math.min(...ys) + 1) / 3); m.position.set((Math.max(...xs) + Math.min(...xs) + 1) / 2, -.12, (Math.max(...ys) + Math.min(...ys) + 1) / 2); this.g.add(m); }
    for (const o of K.obj) { const m = B.netz(geoMoebel(o.art)); m.position.set(o.x, 0, o.z); if (o.art === 'hocker' || o.art === 'fass' || o.art === 'fels') m.rotation.y = o.x * 2.3; this.g.add(m); if (o.art === 'lampe') (this.lampen ||= []).push([o.x, 1.15, o.z]); }
  }
  dinge() {
    const { K, regeln: R } = this; for (const d of K.ding) {
      const o = new THREE.Group(), y = K.ebene(d.x, d.y) * STUFE; o.position.set(d.x + .5, y, d.y + .5); this.g.add(o); const t = { o, d, y }; this.teile.set(d.id, t); const nimm = (n, k) => { const m = B.netz(geoDing(n)); if (k) m.scale.setScalar(k); o.add(m); return m; };
      if (d.art === 'stein') { const s = STEINE[d.n]; t.sockel = this.klein('steinsockel', .30); o.add(t.sockel); const m = t.m = kristallStoff(s.farbe); t.k = new THREE.Group(); for (const [x, z, q, a] of [[0, 0, 1, 0], [.2, .1, .52, -.35], [-.19, .08, .6, .32], [.03, -.17, .45, .1]]) { const g = new THREE.CylinderGeometry(.13, .17, .72, 6), c = new THREE.ConeGeometry(.13, .24, 6); for (const [e, h] of [[g, .36], [c, .84]]) { const n = new THREE.Mesh(e, m); n.position.set(0, h, 0); n.castShadow = true; const l = new THREE.Mesh(e, B.stoffe().linie); n.add(l); const w = new THREE.Group(); w.add(n); w.position.set(x, 0, z); w.rotation.z = a; w.scale.setScalar(q); t.k.add(w); } } t.k.position.y = .36; o.add(t.k); t.glut = glutBild(s.farbe); t.glut.position.y = .95; o.add(t.glut); t.an = R.st.steine[d.n] ? 1 : 0; t.f = new THREE.Color(s.farbe); }
      else if (d.art === 'dorn') { nimm('dorn'); o.rotation.y = d.x * 1.7 + d.y; }
      else if (d.art === 'fackel') { nimm('fackel'); t.flamme = new Flamme(.42); t.flamme.o.position.y = .86; o.add(t.flamme.o); }
      else if (d.art === 'kerze') { nimm('kerze'); t.flamme = new Flamme(.24, '#ff9a2a', '#fff0a0'); t.flamme.o.position.y = .84; o.add(t.flamme.o); }
      else if (d.art === 'keim') { t.a = nimm('keim'); t.b = nimm('ranke'); t.b.visible = R.erledigt(d); t.a.visible = !t.b.visible; }
      else if (d.art === 'schieb') nimm(K.name === 'muehle' ? 'zahnrad' : 'felsblock');
      else if (d.art === 'schalter') t.m = nimm('schalter');
      else if (d.art === 'gitter') t.m = nimm('gitter');
      else if (d.art === 'hebel') { nimm('hebel'); t.h = new THREE.Group(); const b = new B.Bau(); b.rund(0, 0, 0, .045, .045, .7, L.holz, '#c98a52', 8, 1); b.kugel(0, .74, 0, .12, L.farbe, '#ff5a4f'); t.h.add(B.netz(b.fertig())); t.h.position.y = .25; t.h.rotation.z = R.st.flag['muehle.hebel'] ? -.7 : .7; o.add(t.h); }
      else if (d.art === 'schild') nimm('schild');
      else if (d.art === 'saeule') { nimm('saeule'); const f = ['#a9b9ff', '#ff7a30', '#6dff8c', '#7fdcff'][d.h]; t.m = kristallStoff(f); t.kugel = new THREE.Mesh(new THREE.IcosahedronGeometry(.24, 1), t.m); t.kugel.position.y = 1.65; t.kugel.add(new THREE.Mesh(t.kugel.geometry, B.stoffe().linie)); o.add(t.kugel); t.glut = glutBild(f); t.glut.position.y = 1.65; o.add(t.glut); t.f = new THREE.Color(f); t.an = 0; }
      else if (d.art === 'leiter') nimm(d.hoch ? 'leiter' : 'loch');
      else if (d.art === 'splitter') { t.k = new THREE.Group(); const b = new B.Bau(); for (let i = 0; i < 5; i++) { const g = new THREE.ConeGeometry(.1, .26, 4); g.translate(0, .2, 0); g.rotateZ(i * 1.2566); b.geo(g, L.farbe, '#ffd23f'); } b.kugel(0, 0, 0, .13, L.farbe, '#ffe98a', [1, 1, .8], 1); t.k.add(B.netz(b.fertig())); t.k.position.y = .5; o.add(t.k); t.glut = glutBild('#ffd23f'); t.glut.position.y = .5; t.glut.scale.setScalar(1.6); t.glut.material.opacity = .5; o.add(t.glut); }
      else o.visible = false;
      if ('dorn splitter'.includes(d.art) && R.erledigt(d)) o.visible = false; if (d.art === 'gitter' && R.erledigt(d)) o.position.y = -1.3;
    }
  }
  klein(n, s) { const q = hol('k_' + n + s, () => { const g = formen.leiste[n].clone(); g.deleteAttribute('ton'); g.scale(s, s, s); return g; }); return B.netz(q); }
  teil(d) { return this.teile.get(d.id); }
  zeige(x, z, b, t) { if (Math.hypot(x - this.zuletzt[0], z - this.zuletzt[1]) < 1 && this.zuletzt[2] === b) return; this.zuletzt = [x, z, b]; for (const s of Object.values(this.schar)) s.zeige(x, z, b + 2.5, t + 2.5); }
  eisdecke(x, y) { const m = this.eisStoff ||= new THREE.MeshStandardMaterial({ color: '#d8f6ff', roughness: .15, emissive: '#5fc4f0', emissiveIntensity: .25, flatShading: true }); const g = new THREE.CylinderGeometry(.56, .5, .16, 7); const o = new THREE.Mesh(g, m); o.rotation.y = x * 1.3 + y; o.position.set(x + .5, -.13, y + .5); o.scale.set(1.04, 1, 1.04); o.receiveShadow = true; this.g.add(o); return o; }
  bewege(t, dt, st) {
    if (this.rad && st.flag['muehle.hebel']) this.rad.children[0].rotation.z = t * .7; if (this.wirbel) { const u = this.wirbel.material.uniforms.uAn; u.value += ((st.flag.tor ? 1 : 0) - u.value) * (1 - Math.exp(-dt * 1.4)); this.wirbel.visible = u.value > .01; }
    for (const q of this.teile.values()) { const { d } = q;
      if (d.art === 'stein') { const w = st.steine[d.n]; q.an += ((w ? 1 : 0) - q.an) * (1 - Math.exp(-dt * 2)); const p = .5 + .5 * Math.sin(t * 2 + d.x); q.m.color.copy(q.f).lerp(GRAU, 1 - (.25 + .75 * q.an)); q.m.emissive.copy(q.f).multiplyScalar(.06 + q.an * (.55 + p * .25)); q.k.rotation.y = t * .35 * q.an; q.k.position.y = .36 + q.an * (.12 + Math.sin(t * 1.6 + d.y) * .05); q.glut.material.opacity = q.an * (.45 + p * .15) + .06 * p; q.glut.scale.setScalar(2.2 + q.an * 2.6); }
      else if (d.art === 'saeule') { const w = this.regeln.erledigt(d); q.an += ((w ? 1 : 0) - q.an) * (1 - Math.exp(-dt * 3)); q.m.color.copy(q.f).lerp(GRAU, .6 * (1 - q.an)); q.m.emissive.copy(q.f).multiplyScalar(.05 + .6 * q.an); q.kugel.position.y = 1.5 + q.an * (.2 + Math.sin(t * 2 + d.x) * .06); q.kugel.rotation.y = t; q.glut.material.opacity = q.an * .6; q.glut.scale.setScalar(3); }
      else if (d.art === 'splitter') { q.k.rotation.y = t * 2 + d.x; q.k.position.y = .5 + Math.sin(t * 2.4 + d.y) * .08; if (q.o.visible && this.regeln.erledigt(d)) q.o.visible = false; }
      else if (q.flamme) q.flamme.bewege(t, dt, this.regeln.erledigt(d));
      else if (d.art === 'schieb') { q.o.position.x += (d.x + .5 - q.o.position.x) * (1 - Math.exp(-dt * 9)); q.o.position.z += (d.y + .5 - q.o.position.z) * (1 - Math.exp(-dt * 9)); if (d.kn === undefined) d.kn = 0; q.o.children[0].rotation.y = (q.o.position.x + q.o.position.z) * .8; }
      else if (d.art === 'gitter') q.o.position.y += ((this.regeln.erledigt(d) ? -1.3 : 0) - q.o.position.y) * (1 - Math.exp(-dt * 3)); else if (d.art === 'schalter') q.m.position.y += ((this.K.ding.some(e => e.art === 'schieb' && e.x === d.x && e.y === d.y) ? -.035 : 0) - q.m.position.y) * .2; }
  }
}
const GRAU = new THREE.Color('#8a8a9c');
