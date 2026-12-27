// Baukasten: runde Kaesten, Daecher, Kugeln. Alles bekommt Farbe, Muster und eine Tuschelinie.
import * as THREE from 'three';
import { L, weltStoff, linienStoff, halmStoff } from './stoffe.js';
export { L };
const F = new THREE.Color(), V = new THREE.Vector3(), W = new THREE.Vector3(), M = new THREE.Matrix4(), EINS = new THREE.Vector3(1, 1, 1), Q = new THREE.Quaternion(), EU = new THREE.Euler();
const klemm = (v, a) => Math.max(-a, Math.min(a, v));
export class Bau {
  constructor() { this.rauch = []; this.P = []; this.N = []; this.R = []; this.U = []; this.C = []; this.I = []; this.m = new THREE.Matrix4(); }
  setz(x = 0, y = 0, z = 0, ry = 0, s = 1) { this.m.makeRotationY(ry).setPosition(x, y, z); if (s !== 1) this.m.scale(V.setScalar(s)); return this; }
  bei(x, y, z, ry, f, s = 1) { const alt = this.m.clone(); this.m.multiply(M.compose(V.set(x, y, z), Q.setFromEuler(Array.isArray(ry) ? EU.set(...ry) : EU.set(0, ry, 0)), W.setScalar(s))); f(this); this.m.copy(alt); return this; }
  // k = Muster je Meter, linie = Dicke der Tuschelinie (0 = keine), eigen = das Muster nutzt die eigenen Bildpunkte der Form
  geo(g, art, farbe, k = 1, { linie = 1, eigen = false, norm } = {}) {
    const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv, z = this.P.length / 3, nm = new THREE.Matrix3().getNormalMatrix(this.m), c = f => { F.set(f); return [F.r, F.g, F.b].map(v => Math.sqrt(Math.min(1, v))); }, fest = typeof farbe !== 'function' && c(farbe);
    const nach = new Map(), key = i => `${Math.round(p.getX(i) * 2e3)},${Math.round(p.getY(i) * 2e3)},${Math.round(p.getZ(i) * 2e3)}`; if (linie) for (let i = 0; i < p.count; i++) { const e = nach.get(key(i)) || nach.set(key(i), []).get(key(i)), a = [n.getX(i), n.getY(i), n.getZ(i)]; if (!e.some(b => a[0] * b[0] + a[1] * b[1] + a[2] * b[2] > .98)) e.push(a); }
    for (let i = 0; i < p.count; i++) {
      V.fromBufferAttribute(p, i); W.fromBufferAttribute(n, i); const a = Math.abs(W.x), b = Math.abs(W.y), d = Math.abs(W.z); this.U.push(...(eigen && uv ? [uv.getX(i) * (eigen === 1 ? 1 : k), uv.getY(i) * (eigen === 1 ? 1 : k)] : b > a && b > d ? [V.x * k, -V.z * k] : a > d ? [V.z * k, V.y * k] : [V.x * k, V.y * k]));
      V.applyMatrix4(this.m); this.P.push(V.x, V.y, V.z); if (norm) norm(V.fromBufferAttribute(p, i), W); W.applyMatrix3(nm).normalize(); this.N.push(W.x, W.y, W.z); this.C.push(...(fest || c(farbe(i))), (typeof art === 'function' ? art(i) : art) / 255);
      if (!linie) { this.R.push(0, 0, 0); continue; } const e = nach.get(key(i)); W.set(0, 0, 0); for (const q of e) W.add(V.set(...q)); W.normalize(); let kl = 1; for (const q of e) kl = Math.min(kl, W.dot(V.set(...q))); W.applyMatrix3(nm).normalize().multiplyScalar(linie / Math.max(.6, kl)); this.R.push(W.x, W.y, W.z);
    }
    if (g.index) for (const i of g.index.array) this.I.push(z + i); else for (let i = 0; i < p.count; i++) this.I.push(z + i); return this;
  }
  qualm(x, y, z) { this.rauch.push(new THREE.Vector3(x, y, z).applyMatrix4(this.m).toArray()); }
  // Kasten mit runden Kanten. y = Unterkante. eng = oben schmaler
  kasten(x, y, z, b, h, t, art, farbe, k = 1, { r = Math.min(.05, b * .2, h * .2, t * .2), rx = 0, ry = 0, rz = 0, eng = 0, linie = 1 } = {}) {
    const g = new THREE.BoxGeometry(b, h, t, 3, 3, 3), p = g.attributes.position, n = g.attributes.normal, H = [b / 2, h / 2, t / 2], q = [0, 0, 0];
    for (let i = 0; i < p.count; i++) { const v = [p.getX(i), p.getY(i), p.getZ(i)].map((c, a) => Math.abs(c) > H[a] - 1e-4 ? c : Math.sign(c) * (H[a] - r)); V.set(...v.map((c, a) => q[a] = klemm(c, H[a] - r))); W.set(...v).sub(V); const l = W.length() || 1; W.divideScalar(l); V.addScaledVector(W, r); if (eng) { const e = 1 - eng * (V.y / h + .5); V.x *= e; V.z *= e; } p.setXYZ(i, V.x, V.y, V.z); if (r) n.setXYZ(i, W.x, W.y, W.z); }
    if (rx) g.rotateX(rx); if (ry) g.rotateY(ry); if (rz) g.rotateZ(rz); g.translate(x, y + h / 2, z); return this.geo(g, art, farbe, k, { linie });
  }
  rund(x, y, z, r0, r1, h, art, farbe, n = 12, k = 1, o) { const g = new THREE.CylinderGeometry(r1, r0, h, n); g.translate(x, y + h / 2, z); return this.geo(g, art, farbe, k, o); }
  kugel(x, y, z, r, art, farbe, s = [1, 1, 1], n = 2, k = 1, o) { const g = new THREE.SphereGeometry(r, 6 + n * 4, 4 + n * 3); g.scale(...s); g.translate(x, y, z); return this.geo(g, art, farbe, k, o); }
  dreh(x, y, z, profil, art, farbe, n = 16, k = 1, o) { const g = new THREE.LatheGeometry(profil.map(([a, b]) => new THREE.Vector2(a, b)), n); g.translate(x, y, z); return this.geo(g, art, farbe, k, o); }
  // Flache Figur mit Dicke, zeigt nach +z
  platt(punkte, tief, art, farbe, k = 1, o = {}) { const s = new THREE.Shape(); punkte.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); for (const l of o.loch || []) s.holes.push(new THREE.Path(l.map(([x, y]) => new THREE.Vector2(x, y)))); const g = new THREE.ExtrudeGeometry(s, { depth: tief, bevelEnabled: false, curveSegments: 1 }); return this.geo(g, art, farbe, k, o); }
  bild(b, h, art, farbe, x = 0, y = 0, z = 0) { const g = new THREE.PlaneGeometry(b, h); g.translate(x, y + h / 2, z); return this.geo(g, art, farbe, 1, { linie: 0, eigen: 1 }); }
  // Gebogene Platte mit Dicke: f(u, v) liefert den Punkt, uv(u, v) das Muster in Metern
  platte(f, nu, nv, dick, art, farbe, { rand = farbe, uv, linie = 1, k = 1 } = {}) {
    const P = [], N = [], U = [], I = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), e = 1e-3, oben = [], n = (u, v) => { const s = Math.min(u + e, 1), t = Math.min(v + e, 1); a.set(...f(s, v)).sub(c.set(...f(s - e, v))); b.set(...f(u, t)).sub(c.set(...f(u, t - e))); return a.clone().cross(b).normalize(); };
    if (n(.5, .5).y < -.3) { const f0 = f, u0 = uv; f = (u, v) => f0(1 - u, v); if (uv) uv = (u, v) => u0(1 - u, v); }   // Oberseite nach oben drehen
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const u = i / nu, v = j / nv, p = f(u, v), m = n(u, v); oben.push([p, m]); P.push(...p); N.push(m.x, m.y, m.z); U.push(...(uv ? uv(u, v) : [p[0], v])); } const z = (nu + 1) * (nv + 1), w = nu + 1;
    for (const [p, m] of oben) { P.push(p[0] - m.x * dick, p[1] - m.y * dick, p[2] - m.z * dick); N.push(-m.x, -m.y, -m.z); U.push(0, 0); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = j * w + i; I.push(q, q + 1, q + w, q + 1, q + w + 1, q + w, z + q, z + q + w, z + q + 1, z + q + 1, z + q + w, z + q + w + 1); }
    const saum = (l, um) => { for (let i = 0; i < l.length - 1; i++) { const [p, q] = [l[i], l[i + 1]], A = [0, 1, 2].map(d => P[p * 3 + d]), B = [0, 1, 2].map(d => P[q * 3 + d]), D = [0, 1, 2].map(d => P[(z + p) * 3 + d]), E_ = [0, 1, 2].map(d => P[(z + q) * 3 + d]), s = P.length / 3; a.set(...B).sub(c.set(...A)); b.set(...D).sub(c.set(...A)); a.cross(b).normalize().multiplyScalar(um ? 1 : -1); for (const X of [A, B, D, E_]) { P.push(...X); N.push(a.x, a.y, a.z); U.push(0, 0); } um ? I.push(s, s + 1, s + 2, s + 1, s + 3, s + 2) : I.push(s, s + 2, s + 1, s + 1, s + 2, s + 3); } };
    const R = (n, g) => Array.from({ length: n + 1 }, (_, i) => g(i)); saum(R(nu, i => i), false); saum(R(nu, i => nv * w + i), true); saum(R(nv, j => j * w), true); saum(R(nv, j => j * w + nu), false);
    const g = new THREE.BufferGeometry(); for (const [n_, d, s] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2]]) g.setAttribute(n_, new THREE.Float32BufferAttribute(d, s)); g.setIndex(I); return this.geo(g, i => i < z ? art : 0, rand === farbe ? farbe : i => i < z ? farbe : rand, k, { linie, eigen: true });
  }
  fertig() { const g = new THREE.BufferGeometry(); for (const [n, d, s] of [['position', this.P, 3], ['normal', this.N, 3], ['aussen', this.R, 3], ['uv', this.U, 2]]) g.setAttribute(n, new THREE.Float32BufferAttribute(d, s)); g.setAttribute('farbe', new THREE.Uint8BufferAttribute(this.C.map(v => Math.round(v * 255)), 4, true)); g.setIndex(this.I); g.computeBoundingSphere(); g.computeBoundingBox(); g.userData.rauch = this.rauch; return g; }
}
let ST; export const stoffe = () => ST ||= { welt: weltStoff(), linie: linienStoff(), halm: halmStoff() };
export function netz(geo, { linie = true, schatten = true } = {}) { const o = new THREE.Mesh(geo, stoffe().welt); o.castShadow = schatten; o.receiveShadow = true; if (linie) { const l = new THREE.Mesh(geo, stoffe().linie); l.userData.linie = true; o.add(l); } return o; }
export const baue = (f, ...a) => { const B = new Bau(); f(B, ...a); return B.fertig(); };
export const flach = g => { const q = g.index ? g.toNonIndexed() : g; q.computeVertexNormals(); return q; };
export { THREE, EINS };
