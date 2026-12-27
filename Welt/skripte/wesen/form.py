"""Knetet Figuren aus weichen Formen (Distanzfeldern) und macht daraus Netze mit Knochen.
Achsen: x = links (vom Wesen aus), y = oben, z = vorne. Masse in Metern."""
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification

def rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def drehung(w):
    a, b, c = np.radians(w); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X

class Teil:
    """art: 'e' Ellipsoid, 'c' Kegel mit runden Enden"""
    def __init__(s, art, a, b, r, farbe, kn, k=.05, rot=(0, 0, 0), g=0, f2=None, glut=0.):
        s.art, s.a, s.b, s.r, s.kn, s.k, s.g, s.glut = art, np.array(a, float), np.array(b, float), np.array(r, float), kn, k, g, glut
        s.rot = drehung(rot); s.f = rgb(farbe); s.f2 = rgb(f2) if f2 else s.f
    def dist(s, P):
        if s.art == 'e':
            q = (P - s.a) @ s.rot; k0 = np.linalg.norm(q / s.r, axis=-1); k1 = np.linalg.norm(q / s.r ** 2, axis=-1); return np.where(k0 < 1e-3, -min(s.r), k0 * (k0 - 1) / np.maximum(k1, 1e-9))
        if s.art == 'b': q = np.abs((P - s.a) @ s.rot) - s.r + .045; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - .045
        h = s.t(P); return np.linalg.norm(P - s.a - h[..., None] * (s.b - s.a), axis=-1) - (s.r[0] + (s.r[1] - s.r[0]) * h)
    def t(s, P):
        if s.art in 'eb': q = (P - s.a) @ s.rot; return np.clip(q[..., 1] / s.r[1] * .5 + .5, 0, 1)
        d = s.b - s.a; return np.clip((P - s.a) @ d / max(d @ d, 1e-12), 0, 1)
    def farbe(s, P): t = s.t(P)[..., None]; return s.f * (1 - t) + s.f2 * t
    def kasten(s):
        if s.art in 'eb': e = np.sqrt((s.rot ** 2 * s.r ** 2).sum(1)); return s.a - e, s.a + e
        return np.minimum(s.a - s.r[0], s.b - s.r[1]), np.maximum(s.a + s.r[0], s.b + s.r[1])

def spiegel(n): return n[:-1] + 'R' if n.endswith('L') else n

class Wesen:
    def __init__(s, name): s.name, s.t, s.p, s.hart, s.abz, s.kn, s.fein = name, [], [], [], [], {}, {}
    def knochen(s, n, ort, eltern=None, m=False):
        s.kn[n] = (list(map(float, ort)), eltern)
        if m: s.kn[spiegel(n)] = ([-ort[0], ort[1], ort[2]], spiegel(eltern) if eltern else None)
    def e(s, ort, r, farbe, kn='koerper', m=False, **o):
        r = (r,) * 3 if np.isscalar(r) else r; s.t.append(Teil('e', ort, ort, r, farbe, kn, **o))
        if m: o = dict(o); w = o.get('rot', (0, 0, 0)); o['rot'] = (w[0], -w[1], -w[2]); s.t.append(Teil('e', (-ort[0], *ort[1:]), (-ort[0], *ort[1:]), r, farbe, spiegel(kn), **o))
    def kiste(s, ort, r, farbe, kn='koerper', **o): s.t.append(Teil('b', ort, ort, r, farbe, kn, **o))
    def c(s, a, b, ra, rb, farbe, kn='koerper', m=False, **o):
        s.t.append(Teil('c', a, b, (ra, rb), farbe, kn, **o))
        if m: s.t.append(Teil('c', (-a[0], *a[1:]), (-b[0], *b[1:]), (ra, rb), farbe, spiegel(kn), **o))
    def kette(s, pkt, r, farbe, kn, m=False, **o):
        f2 = o.pop('f2', None); n = len(pkt) - 1; A, B = rgb(farbe), rgb(f2 or farbe); hx = lambda c: '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in c)
        for i in range(n): s.c(pkt[i], pkt[i + 1], r[i], r[i + 1], hx(A + (B - A) * i / n), kn if isinstance(kn, str) else kn[min(i, len(kn) - 1)], m, f2=hx(A + (B - A) * (i + 1) / n), **o)
    def malen(s, ort, r, farbe, m=False, rot=(0, 0, 0), g=0, weich=.012, glut=0.):
        r = (r,) * 3 if np.isscalar(r) else r; q = Teil('e', ort, ort, r, farbe, '', rot=rot, g=g, glut=glut); q.weich = weich; s.p.append(q)
        if m: q = Teil('e', (-ort[0], *ort[1:]), (-ort[0], *ort[1:]), r, farbe, '', rot=(rot[0], -rot[1], -rot[2]), g=g, glut=glut); q.weich = weich; s.p.append(q)
    def malen_c(s, a, b, r, farbe, m=False, g=0, weich=.01, glut=0.):
        for v in ((1, -1) if m else (1,)): q = Teil('c', (a[0] * v, *a[1:]), (b[0] * v, *b[1:]), (r, r), farbe, '', g=g, glut=glut); q.weich = weich; s.p.append(q)
    # harte Teile: Dreiecke mit Kanten
    def netz(s, tri, farbe, kn, glut=0., f2=None):
        tri = np.array(tri, float); y = tri[..., 1]; t = ((y - y.min()) / max(np.ptp(y), 1e-9))[..., None]; s.hart.append((tri, rgb(farbe) * (1 - t) + rgb(f2 or farbe) * t, kn, glut))
    def kristall(s, ort, h, r, farbe, kn, rot=(0, 0, 0), n=6, m=False, **o):
        R = drehung(rot); q = lambda x, y, z: np.array(ort) + R @ np.array([x, y, z]); T = []
        ring = lambda y, w: [q(np.cos(i * 2 * np.pi / n) * w, y, np.sin(i * 2 * np.pi / n) * w) for i in range(n)]; A, B, sp, fu = ring(0, r * .8), ring(h * .62, r), q(0, h, 0), q(0, -h * .12, 0)
        for i in range(n): j = (i + 1) % n; T += [[A[i], B[i], B[j]], [A[i], B[j], A[j]], [B[i], sp, B[j]], [A[j], fu, A[i]]]
        s.netz(T, farbe, kn, **o)
        if m: s.netz(np.array([[t[0], t[2], t[1]] for t in T]) * [-1, 1, 1], farbe, spiegel(kn), **o)
    def stern(s, ort, R, r, d, farbe, kn, rot=(0, 0, 0), n=5, m=False, **o):
        D = drehung(rot); q = lambda x, y, z: np.array(ort) + D @ np.array([x, y, z]); P = [q(np.cos(a) * w, np.sin(a) * w, 0) for a, w in ((np.pi / 2 + i * np.pi / n, r if i % 2 else R) for i in range(2 * n))]; T = []
        for i in range(2 * n): j = (i + 1) % (2 * n); T += [[q(0, 0, d), P[i], P[j]], [q(0, 0, -d), P[j], P[i]]]
        s.netz(T, farbe, kn, **o)
        if m: s.netz(np.array([[t[0], t[2], t[1]] for t in T]) * [-1, 1, 1], farbe, spiegel(kn), **o)
    def blatt(s, ort, l, b, farbe, kn, rot=(0, 0, 0), dick=.012, m=False, bug=.25, **o):   # Blatt oder Feder, Spitze nach oben
        D = drehung(rot); q = lambda x, y, z: np.array(ort) + D @ np.array([x, y, z]); U = [(0, 0), (.18, .62), (.42, 1), (.68, .82), (.88, .38), (1, 0)]; T = []
        z = lambda t: -bug * l * t * t
        for v in (1, -1):
            for i in range(5):
                (t0, w0), (t1, w1) = U[i], U[i + 1]; a, c = q(0, t0 * l, z(t0) + dick), q(0, t1 * l, z(t1) + dick); e, f = q(v * w0 * b, t0 * l, z(t0)), q(v * w1 * b, t1 * l, z(t1)); a2, c2 = q(0, t0 * l, z(t0) - dick), q(0, t1 * l, z(t1) - dick)
                for t in ([a, f, c], [a, e, f], [a2, c2, f], [a2, f, e]): T.append(t if v < 0 else [t[0], t[2], t[1]])
        s.netz(T, farbe, kn, **o)
        if m: s.netz(np.array([[t[0], t[2], t[1]] for t in T]) * [-1, 1, 1], farbe, spiegel(kn), **o)
    def punkt(s, ort, r, farbe, kn, auf=0, m=False, g=8, dick=.32, **o):   # flacher Knopf auf der Haut
        X = np.array([ort], float)
        for _ in range(25): X -= s.normal(X, auf) * np.clip(s.feld(X, auf), -.03, .03)[:, None]
        n = s.normal(X, auf)[0]; a = np.cross(n, [0, 0, 1] if abs(n[2]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a)
        for v in ((1, -1) if m else (1,)): t = Teil('e', X[0], X[0], (r, r * dick, r), farbe, kn if v > 0 else spiegel(kn), k=.001, g=g, **o); t.a = X[0] * [v, 1, 1]; R = np.stack([a, n, np.cross(a, n)], 1); t.rot = R if v > 0 else (R * np.array([[-1], [1], [1]])) @ np.diag([-1, 1, 1]); s.t.append(t)
    def auge(s, x, y, w, h, z=.9, richt=None, m=True): s.abz.append(('auge', x, y, w, h, z, richt, m))
    def mund(s, x, y, w, h, z=1.4): s.abz.append(('mund', x, y, w * 1.25, h * 1.25, z, None, False))

    # ---- rechnen
    def feld(s, P, g):
        d = None
        for t in s.t:
            if t.g != g: continue
            e = t.dist(P); d = e if d is None else (lambda h: np.minimum(d, e) - h * h * t.k * .25)(np.maximum(t.k - np.abs(d - e), 0) / t.k)
        return d
    def normal(s, P, g, e=.002): 
        n = np.stack([s.feld(P + v, g) - s.feld(P - v, g) for v in np.eye(3) * e], -1); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    def bemalt(s, P, g):
        T = [t for t in s.t if t.g == g]; D = np.stack([t.dist(P) for t in T], 1); w = np.exp(-(D - D.min(1, keepdims=True)) / .008); w /= w.sum(1, keepdims=True)
        c = sum(w[:, i, None] * t.farbe(P) for i, t in enumerate(T)); gl = sum(w[:, i] * t.glut for i, t in enumerate(T))
        for q in s.p:
            if q.g not in (g, None): continue
            a = 1 / (1 + np.exp(np.clip(q.dist(P) / q.weich * 4, -40, 40))); c = c * (1 - a[:, None]) + q.farbe(P) * a[:, None]; gl = gl * (1 - a) + q.glut * a
        return c, gl
    def gewicht(s, P, g=None):
        N = list(s.kn); W = np.full((len(P), len(N)), 1e9)
        for t in s.t:
            if g is None or t.g == g: i = N.index(t.kn); W[:, i] = np.minimum(W[:, i], t.dist(P))
        W = np.exp(-np.maximum(W - W.min(1, keepdims=True), 0) / s.weich); I = np.argsort(-W, 1)[:, :4]; V = np.take_along_axis(W, I, 1); 
        if I.shape[1] < 4: I = np.pad(I, ((0, 0), (0, 4 - I.shape[1]))); V = np.pad(V, ((0, 0), (0, 4 - V.shape[1])))
        return I, V / V.sum(1, keepdims=True)
    def bauen(s, ziel=6500):
        N = list(s.kn); lo = np.min([t.kasten()[0] for t in s.t], 0); hi = np.max([t.kasten()[1] for t in s.t], 0); s.weich = .055 * np.max(hi - lo) ; gruppen = sorted({t.g for t in s.t}); P, Q, C, I, W, F = [], [], [], [], [], []; off = 0; roh = []
        for g in gruppen:
            T = [t for t in s.t if t.g == g]; a = np.min([t.kasten()[0] for t in T], 0) - .03; b = np.max([t.kasten()[1] for t in T], 0) + .03; duenn = min(min(t.r) for t in T); z = min(np.max(b - a) / 84, max(duenn * .62, np.max(b - a) / 150)); n = np.ceil((b - a) / z).astype(int) + 1
            G = np.stack(np.meshgrid(*[a[i] + np.arange(n[i]) * z for i in range(3)], indexing='ij'), -1); D = np.concatenate([s.feld(G[i:i + 8].reshape(-1, 3), g).reshape(-1, *n[1:]) for i in range(0, n[0], 8)]); v, f, *_ = marching_cubes(D, 0); roh.append((g, v * z + a, f[:, ::-1]))
        fl = [np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() ** .8 for _, v, f in roh]
        for (g, v, f), a in zip(roh, fl):
            z = max(int(ziel * a / sum(fl)), 260)
            if len(f) > z: v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=z, agg=2)
            v = v.astype(float)
            for _ in range(3): d = np.nan_to_num(s.feld(v, g)); v -= s.normal(v, g) * np.clip(d, -.012, .012)[:, None]
            nn = s.normal(v, g); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = f if (np.einsum('ij,ij->i', fn, nn[f[:, 0]]) > 0).mean() > .5 else f[:, ::-1]
            c, gl = s.bemalt(v, g); i, w = s.gewicht(v, g); P.append(v); Q.append(nn); C.append(np.c_[c, gl]); I.append(i); W.append(w); F.append(f + off); off += len(v)
        for tri, c, kn, gl in s.hart:
            n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); m = len(tri) * 3
            P.append(tri.reshape(-1, 3)); Q.append(np.repeat(n, 3, 0)); C.append(np.c_[c.reshape(-1, 3), np.full(m, gl)]); i = np.zeros((m, 4), int); i[:, 0] = N.index(kn); w = np.zeros((m, 4)); w[:, 0] = 1; I.append(i); W.append(w); F.append(np.arange(m).reshape(-1, 3) + off); off += m
        k = [np.concatenate(x) for x in (P, Q, C, I, W, F)]
        # Augen und Mund: Scheiben, die sich an die Haut legen
        AP, AN, AU, AI, AW, AF = [], [], [], [], [], []; off = 0
        voll = lambda X: np.min([s.feld(X, g) for g in gruppen], 0)
        for art, x, y, w, h, z0, richt, m in s.abz:
            for v in ((1, -1) if m else (1,)):
                U = np.stack(np.meshgrid(np.linspace(-1, 1, 11), np.linspace(-1, 1, 11), indexing='ij'), -1).reshape(-1, 2); d = np.array(richt or (0, 0, -1.), float); d = d * [v, 1, 1]; d /= np.linalg.norm(d); re = np.cross([0, 1, 0], -d); re /= np.linalg.norm(re); ob = np.cross(-d, re)
                M = np.array([[x * v, y, 3.]])
                for _ in range(90): M += np.array([0, 0, -1.]) * np.maximum(voll(M), 0)[:, None] * .9
                M = M[0] if abs(voll(M)[0]) < .02 else np.array([x * v, y, .2]); st = M - d * z0 + re * U[:, :1] * w + ob * U[:, 1:] * h; X = st.copy()
                for _ in range(70): X += d * np.maximum(voll(X), 0)[:, None] * .9
                e = np.stack([voll(X + q) - voll(X - q) for q in np.eye(3) * .003], -1); e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); X += e * .003 - d * .002; X[np.abs(voll(X)) > .05] = M
                q = np.arange(121).reshape(11, 11); A, B, Cc, Dd = q[:-1, :-1].ravel(), q[1:, :-1].ravel(), q[1:, 1:].ravel(), q[:-1, 1:].ravel(); f = np.concatenate([np.c_[A, B, Cc], np.c_[A, Cc, Dd]])
                gut = np.abs(voll(X)) < .03; f = f[gut[f].all(1)]
                i, ww = s.gewicht(X); AP.append(X); AN.append(e); AU.append(np.c_[(U[:, 0] * v * .5 + .5), U[:, 1] * .5 + .5, np.full(121, 0 if art == 'auge' else 1), np.full(121, v)]); AI.append(i); AW.append(ww); AF.append(f + off); off += 121
        return k, [np.concatenate(x) for x in (AP, AN, AU, AI, AW, AF)], N
