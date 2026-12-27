"""Baut alle Wesen: python bau.py ZIELORDNER [Name ...]  ->  wesen.bin und wesen.json"""
import sys, os, json, numpy as np
from multiprocessing import Pool
from form import Wesen
from wesen import ALLE

def eins(n):
    w = Wesen(n); ALLE[n](w); gross = n in ('Dionyx', 'Loderbock', 'Kronenhirsch', 'Emsturm'); k, a, N = w.bauen(13000 if gross else 8500); return n, k, a, N, w.kn
if __name__ == '__main__':
    ziel = sys.argv[1]; namen = sys.argv[2:] or list(ALLE)
    with Pool(4) as p: R = p.map(eins, namen, 1)
    J, B = {}, bytearray()
    def leg(x, t):
        while len(B) % 4: B.append(0)
        o = len(B); B.extend(np.ascontiguousarray(x.astype(t)).tobytes()); return o
    for n, (P, Q, C, I, W, F), (AP, AN, AU, AI, AW, AF), N, kn in R:
        s = float(max(np.abs(P).max(), np.abs(AP).max())); i16 = lambda x: np.round(x / s * 32767); i8 = lambda x: np.round(np.clip(x, -1, 1) * 127); u8 = lambda x: np.round(np.clip(x, 0, 1) * 255)
        J[n] = dict(s=s, n=len(P), f=len(F), p=leg(i16(P), 'i2'), q=leg(i8(Q), 'i1'), c=leg(u8(C), 'u1'), i=leg(I, 'u1'), w=leg(u8(W), 'u1'), t=leg(F, 'u2'), an=len(AP), af=len(AF), ap=leg(i16(AP), 'i2'), aq=leg(i8(AN), 'i1'), au=leg(u8(AU[:, :2]), 'u1'), am=leg(np.c_[AU[:, 2], AU[:, 3]], 'i1'), ai=leg(AI, 'u1'), aw=leg(u8(AW), 'u1'), at=leg(AF, 'u2'),
                    k=[[b, *[round(v, 4) for v in kn[b][0]], N.index(kn[b][1]) if kn[b][1] else -1] for b in N], hoch=round(float(P[:, 1].max()), 3), breit=round(float(np.abs(P[:, 0]).max()), 3), lang=[round(float(P[:, 2].min()), 3), round(float(P[:, 2].max()), 3)])
        print(f'{n:14} {len(P):6} Punkte {len(F):6} Dreiecke  hoch {J[n]["hoch"]:.2f}')
    open(os.path.join(ziel, 'wesen.bin'), 'wb').write(B); json.dump(J, open(os.path.join(ziel, 'wesen.json'), 'w'), separators=(',', ':')); print(len(B) // 1024, 'KB')
