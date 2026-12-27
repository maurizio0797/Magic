// Baukasten: Haeuser, Moebel, Baeume und Dinge. Alles aus einfachen Koerpern, im gemeinsamen Stoff.
import * as THREE from 'three';
import * as S from './stoffe.js';
import { loch, LOCH, LOCHT } from './boden.js';
export const L = { farbe: 0, holz: 1, ziegel: 2, sand: 3, rot: 4, blau: 5, pflaster: 6, fenster: 7, bretter: 8, metall: 9, gras: 10, erde: 11, fels: 12, rinde: 13, laub: 14, stroh: 15, bunt: 16, stoff: 17 };
const F = new THREE.Color(), V = new THREE.Vector3(), M4 = new THREE.Matrix4();
const zuf = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
export class Bau {
  constructor() { this.P = []; this.N = []; this.U = []; this.C = []; this.I = []; this.m = new THREE.Matrix4(); }
  setz(x = 0, y = 0, z = 0, ry = 0, s = 1) { this.m.makeRotationY(ry).setPosition(x, y, z); if (s !== 1) this.m.scale(V.setScalar(s)); return this; }
  geo(g, lage, farbe, k = .4) {      // k = Wiederholung der Oberflaeche je Einheit
    F.set(farbe); const c = [F.r, F.g, F.b].map(v => Math.sqrt(Math.min(1, v))), p = g.attributes.position, n = g.attributes.normal, z = this.P.length / 3, v = new THREE.Vector3(), w = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(this.m);
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); w.fromBufferAttribute(n, i); const a = Math.abs(w.x), b = Math.abs(w.y), d = Math.abs(w.z), u = lage === L.fenster && g.attributes.uv ? [g.attributes.uv.getX(i), g.attributes.uv.getY(i)] : b > a && b > d ? [v.x * k, -v.z * k] : a > d ? [v.z * k, v.y * k] : [v.x * k, v.y * k]; v.applyMatrix4(this.m); w.applyMatrix3(nm).normalize(); this.P.push(v.x, v.y, v.z); this.N.push(w.x, w.y, w.z); this.U.push(...u); this.C.push(...c, lage / 255); }
    if (g.index) for (const i of g.index.array) this.I.push(z + i); else for (let i = 0; i < p.count; i++) this.I.push(z + i); return this;
  }
  kasten(x, y, z, b, h, t, lage, farbe, k, o = {}) { const g = new THREE.BoxGeometry(b, h, t); if (o.rz) g.rotateZ(o.rz); if (o.rx) g.rotateX(o.rx); if (o.ry) g.rotateY(o.ry); g.translate(x, y + h / 2, z); return this.geo(g, lage, farbe, k); }
  rund(x, y, z, r0, r1, h, lage, farbe, n = 12, k) { const g = new THREE.CylinderGeometry(r1, r0, h, n); g.translate(x, y + h / 2, z); return this.geo(g, lage, farbe, k); }
  kugel(x, y, z, r, lage, farbe, s = [1, 1, 1], n = 2, rau = 0, k) { let g = new THREE.IcosahedronGeometry(r, n); if (rau) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i); const f = 1 + rau * (Math.sin(V.x * 5 / r * .5 + x) * Math.sin(V.y * 4 / r * .5 + z) + Math.sin(V.z * 6 / r * .5 + y)) * .5; p.setXYZ(i, V.x * f, V.y * f, V.z * f); } g.computeVertexNormals(); const q = g.attributes.position, m = g.attributes.normal; for (let i = 0; i < q.count; i++) { V.fromBufferAttribute(q, i).normalize(); m.setXYZ(i, m.getX(i) * .4 + V.x * .6, m.getY(i) * .4 + V.y * .6, m.getZ(i) * .4 + V.z * .6); } } g.scale(...s); g.translate(x, y, z); return this.geo(g, lage, farbe, k); }
  flaeche(p, lage, farbe, k = .4) { // Viereck aus vier Punkten (gegen den Uhrzeiger)
    const [a, b, c, d] = p.map(q => new THREE.Vector3(...q)), g = new THREE.BufferGeometry(), n = b.clone().sub(a).cross(d ? d.clone().sub(a) : c.clone().sub(a)).normalize(), e = d ? [a, b, c, a, c, d] : [a, b, c]; g.setAttribute('position', new THREE.Float32BufferAttribute(e.flatMap(q => q.toArray()), 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(e.flatMap(() => n.toArray()), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute((d ? [0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1] : [0, 0, 1, 0, .5, 1]), 2)); return this.geo(g, lage, farbe, k);
  }
  fertig() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.U, 2)); g.setAttribute('color', new THREE.Uint8BufferAttribute(this.C.map(v => Math.round(v * 255)), 4, true)); g.setIndex(this.I); g.computeBoundingSphere(); return g; }
}
const mitLoch = (m, key) => { const alt = m.onBeforeCompile; m.customProgramCacheKey = () => key; m.onBeforeCompile = (s, r) => { alt.call(m, s, r); Object.assign(s.uniforms, loch); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + LOCH).replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n' + LOCHT('vP')); }; return m; };
let ST;
export const stoffe = () => ST ||= { welt: mitLoch(S.weltStoff(), 'weltL'), laub: mitLoch(S.laubStoff(), 'laubL'), linie: linieL(), blatt: blattStoff() };
function linieL() {
  const m = new THREE.MeshBasicMaterial({ color: '#2b1b3d', side: THREE.BackSide, fog: false }); m.customProgramCacheKey = () => 'linieL';
  m.onBeforeCompile = s => { Object.assign(s.uniforms, loch, { uZeit: S.zeit }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; uniform float uZeit;').replace('#include <project_vertex>', `vec4 w_=vec4(transformed,1.); vec3 n_=normalize(normal);
    #ifdef USE_INSTANCING
    w_=instanceMatrix*w_; n_=normalize(mat3(instanceMatrix)*n_);
    #endif
    w_=modelMatrix*w_; w_.xyz+=normalize(mat3(modelMatrix)*n_)*.028; vP=w_.xyz; vec4 mvPosition=viewMatrix*w_; gl_Position=projectionMatrix*mvPosition;`); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;\n' + LOCH).replace('#include <clipping_planes_fragment>', LOCHT('vP')); }; return m;
}
function blattStoff() {              // Halme, Blumen: Farbe am Eckpunkt, wiegt sich und weicht aus
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, side: THREE.DoubleSide }); m.customProgramCacheKey = () => 'blatt';
  return S.mitHimmel(m, s => { Object.assign(s.uniforms, { uZeitV: S.zeit, uHeld: loch.uHeld }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uZeitV; uniform vec3 uHeld;').replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
      { vec3 o_=(instanceMatrix*vec4(0.,0.,0.,1.)).xyz; float k=transformed.y; transformed.x+=sin(uZeitV*1.6+o_.x*.9+o_.z*.6)*.10*k; vec2 d=o_.xz-uHeld.xz; float n=smoothstep(.95,.2,length(d)); transformed.xz+=normalize(d+.001)*n*k*.8; transformed.y*=1.-n*.45; }
      #endif`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal=vec3(0.,1.,0.);'); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;'); });
}
export function netz(geo, { linie = true, schatten = true, stoff } = {}) { const o = new THREE.Mesh(geo, stoff || stoffe().welt); o.castShadow = schatten; o.receiveShadow = true; if (linie) { const l = new THREE.Mesh(geo, stoffe().linie); l.userData.linie = true; o.add(l); } return o; }

// ---------------------------------------------------------------- Haeuser (5 x 4 Felder, Mitte = 0, Tuer vorn in der Mitte)
const DACH = { rot: ['#fff0e4', L.rot], blau: ['#eaf4ff', L.blau] }, HOLZ = '#7a4a2c', HELL = '#fff6e2';
export function haus({ stil, farbe, dach, r = .5 }, zusatz = '') {
  const B = new Bau(), [df, dl] = DACH[dach], w = stil === 0 ? L.ziegel : stil === 2 ? L.sand : L.farbe, z0 = -1.75, z1 = 1.32, b = 2.25, h = 1.95, first = 3.4, zm = (z0 + z1) / 2, k = .55;
  B.kasten(0, -.1, zm, b * 2 + .16, .42, z1 - z0 + .16, L.sand, '#efeaff', .6); B.kasten(0, .2, zm, b * 2, h - .2, z1 - z0, w, stil === 0 ? '#fff2ea' : farbe, .5);
  for (const s of [-1, 1]) B.flaeche(s > 0 ? [[b, h, z1], [b, h, z0], [b, first - .12, zm]] : [[-b, h, z0], [-b, h, z1], [-b, first - .12, zm]], w, stil === 0 ? '#fff2ea' : farbe, .5);
  // Dach mit Ueberstand
  const u = .22, x = b + .22, st = (first - h) / (z1 - zm), yT = h - u * st, d = .14; B.flaeche([[-x, yT, z1 + u], [x, yT, z1 + u], [x, first, zm], [-x, first, zm]], dl, df, k); B.flaeche([[x, yT, z0 - u], [-x, yT, z0 - u], [-x, first, zm], [x, first, zm]], dl, df, k); B.flaeche([[-x, yT - d, z1 + u], [x, yT - d, z1 + u], [x, yT, z1 + u], [-x, yT, z1 + u]], L.holz, HELL, 1);
  for (const s of [-1, 1]) for (const [za, zb] of [[z1 + u, zm], [z0 - u, zm]]) { const p = [[s * x, yT - d, za], [s * x, first - d, zb], [s * x, first, zb], [s * x, yT, za]]; B.flaeche(p, L.holz, HELL, 1); B.flaeche([...p].reverse(), L.holz, HELL, 1); } B.kasten(0, first - .05, zm, x * 2 + .06, .13, .22, dl, df, k); B.flaeche([[-x, yT - d, z1 + u], [-x, yT - d, z1], [x, yT - d, z1], [x, yT - d, z1 + u]], L.holz, HOLZ);
  // Fachwerk
  const v = z1 + .02; if (stil !== 0) { for (const px of [-b + .06, -.62, .62, b - .06]) B.kasten(px, .3, v, .14, h - .45, .08, L.holz, HOLZ, 1); B.kasten(0, h - .27, v, b * 2, .14, .1, L.holz, HOLZ, 1); if (stil === 1) for (const s of [-1, 1]) B.kasten(s * 1.43, .3, v, b - .7, .11, .07, L.holz, HOLZ, 1); for (const s of [-1, 1]) for (const pz of [z0 + .06, zm, z1 - .06]) B.kasten(s * b, .3, pz, .08, h - .3, .14, L.holz, HOLZ, 1); }
  // Tuer, Fenster
  const tf = ['#b8463a', '#3f7fae', '#5a9a4a', '#a8743c'][Math.floor(r * 4)]; B.kasten(0, .02, v, .98, 1.32, .1, L.holz, HELL, 1); B.kasten(0, .05, v + .05, .76, 1.18, .08, L.bretter, tf, .8); B.kugel(.25, .62, v + .12, .05, L.metall, '#ffd860', [1, 1, 1], 1); B.kasten(0, -.02, v + .28, 1.1, .12, .5, L.sand, '#efeaff', .8);
  const fen = (x, y, z, w = .72, h = .74) => { B.kasten(x, y - .06, z, w + .16, h + .14, .08, L.farbe, HELL, 1); B.flaeche([[x - w / 2, y, z + .05], [x + w / 2, y, z + .05], [x + w / 2, y + h, z + .05], [x - w / 2, y + h, z + .05]], L.fenster, '#ffffff'); };
  for (const s of [-1, 1]) { fen(s * 1.43, .72, v + .02); B.kasten(s * 1.43, .52, v + .14, .92, .16, .2, L.holz, '#a8683c', 1); for (let i = 0; i < 5; i++) B.kugel(s * 1.43 - .36 + i * .18, .74, v + .16, .095, L.farbe, ['#ff6f8e', '#ffd84a', '#ffffff', '#ff9a4a', '#c78bff'][(i + Math.floor(r * 5)) % 5], [1, .8, 1], 1); }
  // Gaube und Schornstein
  if (stil !== 2) { const gx = r < .5 ? -.9 : .9, gz = z1 - .18, gy = h + .16; B.kasten(gx, gy, gz - .35, .86, .7, .8, w, stil === 0 ? '#fff2ea' : farbe, .5); fen(gx, gy + .12, gz + .07, .46, .46); for (const s of [-1, 1]) B.flaeche(s > 0 ? [[gx, gy + 1.12, gz + .2], [gx + .62, gy + .58, gz + .2], [gx + .62, gy + .58, gz - .95], [gx, gy + 1.12, gz - .95]] : [[gx, gy + 1.12, gz - .95], [gx - .62, gy + .58, gz - .95], [gx - .62, gy + .58, gz + .2], [gx, gy + 1.12, gz + .2]], dl, df, k); B.flaeche([[gx - .43, gy + .68, gz + .06], [gx + .43, gy + .68, gz + .06], [gx, gy + 1.08, gz + .06]], w, farbe, .5); }
  B.kasten(r < .5 ? 1.35 : -1.35, 2.5, zm - .35, .46, 1.25, .46, L.ziegel, '#fff4ee', 1); B.kasten(r < .5 ? 1.35 : -1.35, 3.72, zm - .35, .6, .12, .6, L.sand, '#efeaff', 1);
  if (zusatz === 'laden') { for (let i = 0; i < 6; i++) B.flaeche([[-2.2 + i * .733, 1.18, v + .75], [-2.2 + (i + 1) * .733, 1.18, v + .75], [-2.2 + (i + 1) * .733, 1.62, v + .05], [-2.2 + i * .733, 1.62, v + .05]], L.farbe, i % 2 ? '#fff3df' : '#4fae5c'); }
  if (zusatz === 'schmiede') { B.kasten(1.75, 1.3, v + .4, .1, .1, .8, L.holz, HOLZ); B.kasten(1.75, .9, v + .6, .09, .16, .5, L.metall, '#5a5668'); B.kasten(1.75, .78, v + .6, .09, .14, .2, L.metall, '#5a5668'); }
  if (zusatz === 'zauberhaus') { B.kugel(0, 2.62, v + .35, .2, L.farbe, '#ffd23f', [1, 1, 1], 1); for (let i = 0; i < 5; i++) { const g = new THREE.ConeGeometry(.12, .34, 4); g.translate(0, .28, 0); g.rotateZ(i * 1.2566); g.translate(0, 2.62, v + .35); B.geo(g, L.farbe, '#ffd23f'); } B.kasten(0, 1.95, v + .33, .07, .6, .07, L.holz, HOLZ); }
  return B.fertig();
}

// ---------------------------------------------------------------- Baeume
export function baum(v) {
  const B = new Bau(), r = zuf(77 + v * 31), auf = (c, d) => '#' + new THREE.Color(c).lerp(new THREE.Color('#fffbd0'), d).getHexString();
  if (v === 1) { B.rund(0, -.1, 0, .22, .16, .8, L.rinde, '#e8d4c4', 8, .8); const f = ['#86c4a4', '#94d0a8', '#a4dcae', '#bce8b8']; [[.95, 1.15, .45], [.80, 1.1, 1.15], [.60, 1.0, 1.85], [.38, .85, 2.5]].forEach(([q, h, y], i) => { const g = new THREE.ConeGeometry(q, h, 11, 2); const p = g.attributes.position; for (let k = 0; k < p.count; k++) { const a = Math.atan2(p.getZ(k), p.getX(k)), d = Math.hypot(p.getX(k), p.getZ(k)); if (d > q * .8) p.setY(k, p.getY(k) + Math.sin(a * 5 + i) * .09); } g.computeVertexNormals(); g.translate(0, y + h / 2, 0); B.geo(g, L.laub, f[i], .7); }); return B.fertig(); }
  const f = v === 2 ? '#d0e494' : '#a8d89c'; B.rund(0, -.1, 0, .26, .17, 1.05, L.rinde, '#e8d4c4', 9, .8); for (let i = 0; i < 4; i++) { const a = i * 1.57 + .5; B.setz(Math.cos(a) * .22, 0, Math.sin(a) * .22, -a); B.kugel(0, 0, 0, .16, L.rinde, '#e8d4c4', [1.3, .7, .7], 1); } B.setz();
  const K = v === 2 ? [[0, 1.75, 0, .92], [.45, 1.45, .3, .55], [-.5, 1.5, .2, .55], [0, 2.4, -.1, .62], [.1, 1.45, .55, .5]] : [[0, 1.6, 0, .95], [.52, 1.42, .28, .6], [-.55, 1.45, .22, .6], [.05, 1.4, .58, .55], [.28, 2.15, .02, .62], [-.3, 2.1, -.1, .6]];
  for (const [x, y, z, q] of K) B.kugel(x, y, z, q, L.laub, auf(f, (y - 1.4) * .32 + r() * .06), [1, .92, 1], 2, .10, .55); return B.fertig();
}
export function busch(c = '#a4d49c') { const B = new Bau(); for (const [x, y, z, q] of [[0, .36, 0, .42], [.27, .27, .12, .3], [-.27, .28, .1, .3], [.02, .24, .28, .28]]) B.kugel(x, y, z, q, L.laub, c, [1, .95, 1], 2, .1, .7); return B.fertig(); }
export function hecke() { const B = new Bau(); for (const [x, z] of [[-.27, 0], [.27, 0], [0, .05]]) B.kugel(x, .42, z, .42, L.laub, '#98cc98', [.95, 1.05, .85], 2, .07, .7); for (const [x, y, z] of [[-.3, .7, .25], [.2, .5, .36], [.35, .82, .1]]) B.kugel(x, y, z, .055, L.farbe, '#ffd0e4', [1, 1, 1], 1); return B.fertig(); }
export function fels(c = '#c9c2c6', s = 1) { const B = new Bau(); B.kugel(0, .3 * s, 0, .47 * s, L.fels, c, [1, .85, .92], 1, .28, .7); B.kugel(.3 * s, .14, .24, .2 * s, L.fels, c, [1, .8, 1], 1, .25, .7); return B.fertig(); }
export function salzfels() { const B = new Bau(), r = zuf(5); for (let i = 0; i < 6; i++) { const a = i * 1.05, h = i ? .45 + r() * .35 : 1.0, g = new THREE.ConeGeometry(.24, h, 5); g.translate(0, h / 2, 0); g.rotateX(i ? .32 : 0); g.rotateY(-a + 1.57); g.translate(i ? Math.cos(a) * .22 : 0, 0, i ? Math.sin(a) * .22 : 0); B.geo(flach(g), L.farbe, ['#ffffff', '#dff2ff', '#f4e8ff'][i % 3], .5); } return B.fertig(); }
const flach = g => { const q = g.toNonIndexed(); q.computeVertexNormals(); return q; };
const halme = (n, h, br, farben, spitze, r, weit = .44) => { const P = [], C = []; for (let i = 0; i < n; i++) { const a = r() * 6.28, x = (r() - .5) * 2 * weit, z = (r() - .5) * 2 * weit, k = h * (.75 + r() * .5), s = Math.sin(a) * br, c = Math.cos(a) * br, n1 = (r() - .5) * .3, n2 = (r() - .5) * .3; P.push(x - c, 0, z - s, x + c, 0, z + s, x + n1, k, z + n2); const u = new THREE.Color(farben[i % farben.length]), o = new THREE.Color(spitze); C.push(...u.toArray(), ...u.toArray(), ...o.toArray()); } return [P, C]; };
const blattGeo = ([P, C]) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); return g; };
export const hochgras = () => blattGeo(halme(34, .62, .062, ['#17642c', '#1f7a34', '#125a30'], '#6cc044', zuf(9)));
export const grasbuschel = () => blattGeo(halme(7, .2, .035, ['#4fa83c'], '#9fd862', zuf(19), .16));
export function blumen(farbe) { const r = zuf(farbe.charCodeAt(2) * 7 + 3), [P, C] = halme(10, .2, .03, ['#3c9a34'], '#8bd650', r, .34), f = new THREE.Color(farbe), m = new THREE.Color('#ffe37a'); for (const [x, z] of [[-.22, -.2], [.2, -.08], [-.05, .22], [.28, .28]]) { const h = .24 + r() * .1; for (let i = 0; i < 5; i++) { const a = i * 1.2566 + r(), b = a + 1.05; P.push(x, h, z, x + Math.cos(a) * .115, h + .045, z + Math.sin(a) * .115, x + Math.cos(b) * .115, h + .045, z + Math.sin(b) * .115); C.push(...m.toArray(), ...f.toArray(), ...f.toArray()); } } return blattGeo([P, C]); }

// ---------------------------------------------------------------- Bauteile der Welt
export function bruecke() { const B = new Bau(), n = 16, y = t => .06 + .55 * Math.sin(Math.PI * t); for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n, x0 = -4 + a * 8, x1 = -4 + b * 8; B.flaeche([[x0, y(a), 1], [x1, y(b), 1], [x1, y(b), -1], [x0, y(a), -1]], L.pflaster, '#fff8f0', .5); for (const s of [-1, 1]) { const z = s * 1.1, u = i > 1 && i < 6 ? -.95 + Math.sin((i - 1.5) / 4 * Math.PI) * .95 : i > 9 && i < 14 ? -.95 + Math.sin((i - 9.5) / 4 * Math.PI) * .95 : -1; const g = new THREE.BoxGeometry(.5, y(a) + .42 - u, .2); g.translate((x0 + x1) / 2, (y(a) + .42 + u) / 2, z); B.geo(g, L.sand, '#efeaff', .6); B.kasten((x0 + x1) / 2, y(a) + .40, z, .5, .1, .3, L.sand, '#efeaff', .6); } } for (const x of [-3.9, 0, 3.9]) for (const s of [-1, 1]) { const q = y((x + 4) / 8); B.kasten(x, q - .2, s * 1.1, .42, 1.0, .42, L.sand, '#efeaff', .6); B.kugel(x, q + .95, s * 1.1, .2, L.sand, '#efeaff', [1, 1, 1], 2, 0, .6); } return B.fertig(); }
export function treppe() { const B = new Bau(); for (let i = 0; i < 4; i++) B.kasten(0, 0, .375 - i * .25, 1, (i + 1) * .2625, .25, L.sand, '#efeaff', .7); return B.fertig(); }
export function hoehlenTor() { const B = new Bau(), n = 9; for (let i = 0; i <= n; i++) { const a = Math.PI * i / n, x = -Math.cos(a) * .82, y = Math.sin(a) * 1.02; B.kugel(x, y + .1, -.2, .30 + (i % 3) * .035, L.fels, ['#f0e8f0', '#d8d0dc', '#f8f0f0'][i % 3], [1, 1, 1.25], 1, .2, .6); } B.kasten(0, 0, -.38, 1.5, 1.05, .1, L.farbe, '#150d1c'); B.kasten(0, .006, -.05, 1.1, .012, .6, L.farbe, '#4a3a3c'); return B.fertig(); }

// ---------------------------------------------------------------- Moebel
export const MOEBEL = {
  bett: B => { B.kasten(0, 0, 0, .86, .3, .96, L.holz, '#c98a52', 1); B.kasten(0, .3, .06, .8, .16, .84, L.farbe, '#5b8fe0'); B.kasten(0, .46, -.05 + .2, .82, .05, .6, L.stoff, '#7fb0ff', 1); B.kasten(0, .42, -.32, .6, .14, .24, L.farbe, '#ffffff'); B.kasten(0, 0, -.46, .9, .85, .08, L.holz, '#a86a3c', 1); },
  tisch: B => { B.kasten(0, .5, 0, 1, .09, 1, L.holz, '#d89a5c', 1); B.kasten(0, 0, 0, .7, .5, .7, L.holz, '#8a5530', 1); B.rund(.12, .59, .1, .1, .12, .13, L.farbe, '#ff8a6a', 10); B.kasten(-.2, .59, -.12, .34, .06, .26, L.farbe, '#6aa8e8'); },
  hocker: B => { B.rund(0, 0, 0, .2, .26, .34, L.holz, '#b8743f', 10, 1); B.rund(0, .34, 0, .28, .28, .07, L.farbe, '#e86a5a', 12); },
  regal: B => { B.kasten(0, 0, -.18, .98, 1.55, .5, L.holz, '#9a5f34', 1); const r = zuf(3), f = ['#e0584a', '#4a8fe0', '#58b060', '#f0b83c', '#a068d0', '#f2ead8']; for (let e = 0; e < 3; e++) { B.kasten(0, .12 + e * .47, .08, .86, .40, .06, L.farbe, '#3c2418'); let x = -.38; while (x < .36) { const b = .07 + r() * .06, h = .24 + r() * .1; B.kasten(x + b / 2, .13 + e * .47, .12, b * .9, h, .12, L.farbe, f[Math.floor(r() * 6)]); x += b; } } },
  theke: B => { B.kasten(0, 0, 0, 1, .62, .62, L.holz, '#b06f3e', 1); B.kasten(0, .62, 0, 1.02, .09, .78, L.holz, '#ecb878', 1); },
  kiste: B => { B.kasten(0, 0, 0, .74, .62, .74, L.bretter, '#e8b478', 1.3); B.kasten(0, .60, 0, .8, .08, .8, L.holz, '#a8683c', 1); },
  fass: B => { B.rund(0, 0, 0, .27, .33, .36, L.bretter, '#d89c62', 12, 1.2); B.rund(0, .36, 0, .33, .27, .36, L.bretter, '#d89c62', 12, 1.2); for (const y of [.12, .5]) B.rund(0, y, 0, .325, .325, .07, L.metall, '#7a7488', 12); },
  ofen: B => { B.kasten(0, 0, -.12, .96, 1.25, .7, L.ziegel, '#fff0e8', 1); B.kasten(0, 1.2, -.12, 1.06, .12, .8, L.sand, '#efeaff', 1); B.kasten(0, .16, .22, .56, .52, .05, L.farbe, '#1c1018'); B.kugel(0, .3, .25, .17, L.farbe, '#ff8a2a', [1.2, 1, .5], 1); B.kugel(0, .32, .29, .1, L.farbe, '#ffe06a', [1, 1.2, .5], 1); B.kasten(0, 1.3, -.2, .5, .7, .5, L.ziegel, '#fff0e8', 1); },
  pflanze: B => { B.rund(0, 0, 0, .2, .28, .36, L.farbe, '#d8784c', 12); for (let i = 0; i < 7; i++) { const a = i * .9; B.kugel(Math.cos(a) * .2, .55 + (i % 3) * .14, Math.sin(a) * .2, .2, L.laub, i % 2 ? '#a8dca0' : '#cdf0a8', [1, 1, 1], 1, .1, .8); } },
  kirchenbank: B => { B.kasten(0, .3, .05, 1, .09, .42, L.holz, '#c08048', 1); B.kasten(0, .3, .28, 1, .5, .08, L.holz, '#a86a3c', 1); B.kasten(0, 0, .1, .9, .3, .1, L.holz, '#8a5530', 1); },
  maschine: B => { for (const [x, y, q, f] of [[-.1, .75, .42, '#d8a050'], [.32, .36, .28, '#b87840'], [-.34, .28, .22, '#e8c070']]) { B.setz(x, y, .1); const g = new THREE.CylinderGeometry(q, q, .14, 16); g.rotateX(Math.PI / 2); B.geo(g, L.holz, f, 1); for (let i = 0; i < 9; i++) { const a = i * .698; const t = new THREE.BoxGeometry(.11, .13, .14); t.rotateZ(a); t.translate(-Math.sin(a) * (q + .04), Math.cos(a) * (q + .04), 0); B.geo(t, L.holz, f, 1); } const n = new THREE.CylinderGeometry(.07, .07, .2, 8); n.rotateX(Math.PI / 2); B.geo(n, L.metall, '#7a7488'); } B.setz(); B.kasten(0, 0, -.25, .98, 1.3, .3, L.bretter, '#c89058', 1); },
  amboss: B => { B.rund(0, 0, 0, .3, .28, .36, L.rinde, '#e8d4c4', 10, 1); B.kasten(0, .36, 0, .24, .16, .2, L.metall, '#6a6678'); B.kasten(0, .5, 0, .72, .17, .3, L.metall, '#8a869a'); const g = new THREE.ConeGeometry(.12, .3, 8); g.rotateZ(1.57); g.translate(-.48, .59, 0); B.geo(g, L.metall, '#8a869a'); },
  fels: B => { B.kugel(0, .34, 0, .5, L.fels, '#b8aab0', [1, .9, .92], 1, .28, .7); },
};
export const DINGE = {
  steg: B => { for (let i = 0; i < 4; i++) B.kasten(0, -.06, -.375 + i * .25, 1.02, .1, .21, L.holz, i % 2 ? '#ffd9a4' : '#f0c48c', 1); for (const s of [-1, 1]) B.kasten(s * .36, -.6, 0, .12, .54, .12, L.holz, '#8a5530', 1); },
  schild: B => { B.kasten(0, 0, 0, .12, .8, .1, L.holz, '#8a5530', 1); B.kasten(0, .42, .05, .84, .48, .1, L.holz, '#ffe4c0', 1); for (const y of [.54, .68]) B.kasten(0, y, .105, .56, .05, .02, L.farbe, '#7a4a2c'); },
  fackel: B => { B.rund(0, 0, 0, .26, .12, .2, L.sand, '#efeaff', 10); B.rund(0, .2, 0, .1, .1, .5, L.sand, '#efeaff', 8); B.rund(0, .68, 0, .16, .36, .2, L.metall, '#7a7488', 12); B.rund(0, .85, 0, .3, .3, .04, L.farbe, '#2a1c20', 12); },
  kerze: B => { B.rund(0, 0, 0, .28, .2, .16, L.metall, '#e8b84a', 12); B.rund(0, .16, 0, .13, .12, .66, L.farbe, '#fff4dc', 12); B.rund(0, .82, 0, .014, .014, .07, L.farbe, '#3a2820', 5); },
  leiter: B => { for (const s of [-1, 1]) B.kasten(s * .26, 0, -.1, .09, 1.7, .09, L.holz, '#c98a52', 1, { rx: -.12 }); for (let i = 0; i < 6; i++) B.kasten(0, .18 + i * .26, -.06 - i * .03, .52, .07, .07, L.holz, '#e0a868', 1); },
};
export const baue = (f, ...a) => { const B = new Bau(); f(B, ...a); return B.fertig(); };
