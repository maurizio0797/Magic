// Baeume, Buesche, Gras und Blumen.
import { THREE, Bau, L } from './form.js';
import { zufall } from './stoffe.js';
const RINDE = '#9a6444', V = new THREE.Vector3();
// Krone aus runden Wolken. Das Licht faellt wie auf eine einzige grosse Form, darum bleibt es ruhig.
function krone(B, kugeln, farbe = '#ffffff', mitte = [0, 2.1, 0], misch = .55) {
  let u = 1e9, o = -1e9; for (const [, y, , r] of kugeln) { u = Math.min(u, y - r); o = Math.max(o, y + r); } const c = new THREE.Vector3(...mitte);
  for (const [x, y, z, r, s = .92] of kugeln) { const g = new THREE.SphereGeometry(r, 14, 10), uv = g.attributes.uv, p = g.attributes.position; g.scale(1, s, 1); g.translate(x, y, z); for (let i = 0; i < p.count; i++) uv.setXY(i, 1, (p.getY(i) - u) / (o - u)); B.geo(g, L.laub, farbe, 1, { eigen: 1, norm: (p, n) => { V.copy(p).sub(c).normalize(); n.multiplyScalar(1 - misch).addScaledVector(V, misch).normalize(); } }); }
}
function stamm(B, h, r0 = .24, r1 = .14, farbe = RINDE) { B.dreh(0, 0, 0, [[r0 * 1.75, -.12], [r0 * 1.15, .10], [r0 * .85, .35], [r1, h]], L.holz, farbe, 9, 1.2); for (let i = 0; i < 3; i++) { const a = i * 2.1 + .6; B.kugel(Math.cos(a) * r0 * 1.15, .02, Math.sin(a) * r0 * 1.15, .13, L.glatt, farbe, [1.3, .75, 1.3], 0); } }
export const BAEUME = {
  rund: B => { stamm(B, 1.35); krone(B, [[0, 2.15, 0, 1.0], [-.72, 1.72, .22, .62], [.74, 1.78, .16, .60], [.10, 1.60, .66, .60], [-.36, 2.75, .02, .62], [.42, 2.62, .12, .56], [0, 1.85, -.6, .6]]); },
  breit: B => { stamm(B, 1.2, .3, .2); for (const s of [-1, 1]) B.bei(s * .16, .95, 0, [0, 0, -s * .75], () => B.rund(0, 0, 0, .11, .07, .85, L.holz, RINDE, 7)); krone(B, [[0, 2.0, 0, .95], [-1.05, 1.85, .12, .66], [1.08, 1.92, .05, .64], [-.52, 1.62, .62, .55], [.55, 1.66, .60, .58], [-.55, 2.5, -.05, .62], [.52, 2.55, 0, .60], [0, 2.75, .1, .5]], '#ffffff', [0, 1.7, 0]); },
  hoch: B => { stamm(B, 1.2, .2, .12, '#a87450'); krone(B, [[0, 1.65, 0, .66], [.12, 2.35, .04, .68], [-.16, 2.95, 0, .56], [.06, 3.5, 0, .42], [-.36, 1.95, .26, .42], [.4, 1.85, .22, .42]], '#ffffff', [0, 2.2, 0]); },
  tanne: B => { stamm(B, .8, .2, .15, '#8a5638'); [[1.12, 1.35, .45], [.92, 1.25, 1.18], [.70, 1.10, 1.88], [.46, .95, 2.52]].forEach(([r, h, y], i) => { const n = 20, g = new THREE.LatheGeometry([[0, .06], [r * .55, -.02], [r, 0], [r * .97, .09], [r * .60, h * .36], [r * .28, h * .70], [.02, h]].map(q => new THREE.Vector2(...q)), n), p = g.attributes.position, uv = g.attributes.uv; for (let k = 0; k < p.count; k++) { const d = Math.hypot(p.getX(k), p.getZ(k)) / r, a = Math.atan2(p.getZ(k), p.getX(k)); if (d > .5) { const w = Math.cos(a * 5 + i * 1.3) * (d - .5) * 2; p.setY(k, p.getY(k) - .10 * w - .05); p.setX(k, p.getX(k) * (1 + .07 * w)); p.setZ(k, p.getZ(k) * (1 + .07 * w)); } uv.setXY(k, 1, .25 + p.getY(k) / h * .62); } g.computeVertexNormals(); g.translate(0, y, 0); B.geo(g, L.laub, '#ffffff', 1, { eigen: 1 }); }); },
  busch: B => krone(B, [[0, .42, 0, .50], [.42, .30, .10, .34], [-.42, .32, .08, .35], [.06, .26, .36, .32]], '#ffffff', [0, .1, 0]),
  hecke: B => krone(B, [[-.42, .42, 0, .40], [.02, .50, .02, .42], [.44, .42, 0, .39]], '#ffffff', [0, 0, 0], .5),
};
// Punkte in der Krone fuer Blueten und Fruechte
const auf = (B, liste, r, f, s = [1, 1, 1]) => { for (const [x, y, z] of liste) B.kugel(x, y, z, r, L.glatt, f, s, 0, 1, { linie: .7 }); };
BAEUME.apfel = B => { BAEUME.rund(B); auf(B, [[-.62, 1.75, .84], [.38, 1.55, 1.24], [.82, 2.05, .70], [-.10, 2.35, 1.02], [-.82, 2.45, .50], [.38, 2.85, .66], [0, 1.95, 1.08]], .115, '#ff4a4f'); };
BAEUME.bluehbusch = B => { BAEUME.busch(B); auf(B, [[-.36, .50, .36], [.10, .72, .42], [.40, .46, .38], [.10, .36, .68], [-.12, .90, .16], [.44, .62, .1], [-.6, .5, .2]], .085, '#ff8fc0'); };
BAEUME.beerenbusch = B => { BAEUME.busch(B); auf(B, [[-.36, .50, .36], [.10, .66, .46], [.40, .46, .38], [.16, .36, .66], [-.12, .90, .16], [.44, .62, .1], [-.6, .42, .24], [-.16, .4, .52]], .065, '#4a5ae8'); };
BAEUME.bluehhecke = B => { BAEUME.hecke(B); auf(B, [[-.5, .62, .32], [-.1, .8, .26], [.3, .6, .36], [.6, .66, .26], [-.25, .36, .42], [.12, .42, .43]], .07, '#ffd0e4'); };

// Halme: gebogene Blaetter aus je drei Stuecken, unten dunkel, oben hell
function halme(liste, unten, oben) {
  const P = [], C = [], I = [], u = new THREE.Color(unten), o = new THREE.Color(oben), m = u.clone().lerp(o, .5);
  for (const [x, z, h, b, a, k] of liste) { const s = Math.sin(a), c = Math.cos(a), n = P.length / 3; [[0, 1, u], [.42, .95, m], [.42, .95, o], [.78, .55, o], [1, 0, o]].forEach(([t, w, f]) => { const r = t * t * k; for (const q of [-1, 1]) { P.push(x + s * r + c * b * w * q, t * h, z + c * r - s * b * w * q); C.push(f.r, f.g, f.b); } }); for (const j of [0, 2, 3]) { const q = n + j * 2; I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(I); return g;
}
const strauss = (n, h, b, weit, biege, s) => { const r = zufall(s); return Array.from({ length: n }, (_, i) => { const a = i / n * 6.283 + r() * .7, d = weit * Math.sqrt(r()); return [Math.cos(a) * d, Math.sin(a) * d, h * (.72 + r() * .5), b, 1.57 - a, biege * (.6 + r() * .8)]; }); };
export const GRAS = {
  bueschel: () => halme(strauss(6, .30, .040, .10, .18, 19), '#4f9f3c', '#a5e268'),
  hoch: () => halme(strauss(17, .74, .055, .42, .26, 9), '#2f8040', '#8fdc5c'),
  schilf: () => halme(strauss(9, 1.15, .045, .24, .22, 31), '#3a8a4a', '#a8dc6a'),
  weizen: () => halme(strauss(14, .85, .045, .40, .12, 5), '#c98a30', '#ffdf70'),
};
export function blume(farbe, art = 0) {
  const r = zufall(farbe.charCodeAt(2) * 7 + art * 13 + 3), g = halme(strauss(5, .2, .035, .2, .14, 77), '#4f9f3c', '#97dc5c'), P = [...g.attributes.position.array], C = [...g.attributes.color.array], I = [...g.index.array], f = new THREE.Color(farbe), d = f.clone().multiplyScalar(.78), m = new THREE.Color(art === 1 ? '#8a4a24' : '#ffd84a'), st = new THREE.Color('#5cae44');
  const ecke = (x, y, z, c) => { P.push(x, y, z); C.push(c.r, c.g, c.b); return P.length / 3 - 1; };
  for (const [x, z] of [[-.24, -.16], [.20, -.10], [-.02, .24]]) { const h = .30 + r() * .16, w = r() * 6, R = art === 1 ? .17 : .125, n = art === 1 ? 8 : 5; I.push(ecke(x - .018, 0, z, st), ecke(x + .018, 0, z, st), ecke(x, h, z, st));
    for (let i = 0; i < n; i++) { const a = w + i / n * 6.283, q = 3.1416 / n * .98, c = ecke(x, h, z, d), bl = [-1, -.55, 0, .55, 1].map((k, j) => ecke(x + Math.cos(a + q * k) * R * [.62, .97, 1.05, .97, .62][j], h + .045, z + Math.sin(a + q * k) * R * [.62, .97, 1.05, .97, .62][j] * .92 + .02, f)); for (let j = 0; j < 4; j++) I.push(c, bl[j], bl[j + 1]); }
    const c = ecke(x, h + .06, z + .015, m), kr = Array.from({ length: 7 }, (_, i) => ecke(x + Math.cos(i * 1.0472) * R * .36, h + .052, z + .015 + Math.sin(i * 1.0472) * R * .34, m)); for (let i = 0; i < 6; i++) I.push(c, kr[i], kr[i + 1]); }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); o.setIndex(I); return o;
}
export const pflanze = n => { const B = new Bau(); BAEUME[n](B); return B.fertig(); };
