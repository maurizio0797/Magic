"""Macht bewegte Tiere (Quaternius, CC0) schlank: ein Netz, Farbe im Eckpunkt, nur die noetigen Bewegungen.

python3 Modelle/tiere.py quellordner zielordner
"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from packe import lies
CLIPS = {'Idle': 'Steht', 'Idle_2': 'Schaut', 'Eating': 'Frisst', 'Walk': 'Geht', 'Gallop': 'Rennt'}
H = lambda s: [int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]
FARBEN = {   # Farben, passend zur bunten Welt. Was fehlt, wird aus dem Original aufgehellt.
    'Cow': dict(Main='#4a3f52', Main_Light='#fff6ea', Muzzle='#ffb0a8', Horns='#ffe6b0', Hooves='#6a5060'),
    'Horse': dict(Main='#c47a44', Main_Dark='#9a5834', Main_Light='#e8ae74', Hair='#5a3440', Muzzle='#7a4a40', Hooves='#5a4550'),
    'Horse_White': dict(Main='#fff4e6', Main_Dark='#e6d6d8', Main_Light='#ffffff', Hair='#f0c878', Muzzle='#f0b8b0', Hooves='#8a7078'),
    'Donkey': dict(Main='#a898b0', Main_Dark='#8a7a96', Main_Light='#f4e8e0', Hair='#5e4e68', Muzzle='#f4e8e0', Hooves='#5a4a5c'),
    'Alpaca': dict(Main='#ffe9c8', Main_Dark='#e8c89c', Muzzle='#c89a80', Main_Light='#fff8ec', Hooves='#8a6a5c'),
    'Deer': dict(Main='#d98a4a', Main_Dark='#a8623a', Main_Light='#ffe8c4', Muzzle='#6a4038', Hooves='#5a3a38'),
    'Stag': dict(Main='#c47840', Main_Light='#ffe0b4', Horns='#f0d098', Muzzle='#5a3834', Hooves='#5a3a38'),
    'Fox': dict(Main='#ff8a3a', Main_Light='#fff4e4', Black='#4a3040', Grey='#6a5058'),
    'ShibaInu': dict(Main='#f0a04c', Main_Light='#fff4e0'),
    'Husky': dict(Main='#6f7a9c', Main_Light='#ffffff'),
}
def tier(name, von, nach):
    g, acc, _ = lies(f'{von}/{name}.gltf'); n = g['nodes']; netz = next(i for i, x in enumerate(n) if 'skin' in x); haut = g['skins'][n[netz]['skin']]; P, N, C, J, W, I = [], [], [], [], [], []; s = 0
    for p in g['meshes'][n[netz]['mesh']]['primitives']:
        a = p['attributes']; m = g['materials'][p['material']]; P.append(acc(a['POSITION'])); N.append(acc(a['NORMAL'])); J.append(acc(a['JOINTS_0'])); w = acc(a['WEIGHTS_0']); W.append(w / w.sum(1, keepdims=True)); I.append(acc(p['indices']).ravel() + s); s += len(P[-1])
        h = FARBEN.get(name, {}).get(m['name']); f = np.array(H(h)) if h else None; lin = np.where(f <= .04045, f / 12.92, ((f + .055) / 1.055) ** 2.4) if h else np.array(m['pbrMetallicRoughness']['baseColorFactor'][:3]); C.append(np.tile(lin, (len(P[-1]), 1)))
    aus = {'asset': {'version': '2.0', 'generator': 'tiere.py'}, 'scene': 0, 'scenes': g['scenes'], 'nodes': [{k: v for k, v in x.items() if k not in ('extras', 'extensions')} for x in n], 'accessors': [], 'bufferViews': [], 'animations': []}; b = bytearray()
    def dazu(d, ct, ty, norm=False, grenzen=False):
        b.extend(b'\0' * (-len(b) % 4)); aus['bufferViews'].append({'buffer': 0, 'byteOffset': len(b), 'byteLength': d.nbytes}); b.extend(d.tobytes()); a = {'bufferView': len(aus['bufferViews']) - 1, 'componentType': ct, 'count': len(d), 'type': ty}
        if norm: a['normalized'] = True
        if grenzen: a['min'], a['max'] = np.atleast_1d(d.min(0)).tolist(), np.atleast_1d(d.max(0)).tolist()
        aus['accessors'].append(a); return len(aus['accessors']) - 1
    F = lambda l, t: np.concatenate(l).astype(t); at = {'POSITION': dazu(F(P, '<f4'), 5126, 'VEC3', grenzen=True), 'NORMAL': dazu(F(N, '<f4'), 5126, 'VEC3'), 'COLOR_0': dazu(np.c_[F(C, 'f8') * 65535, np.full(s, 65535)].round().astype('<u2'), 5123, 'VEC4', True), 'JOINTS_0': dazu(F(J, 'u1'), 5121, 'VEC4'), 'WEIGHTS_0': dazu((F(W, 'f8') * 65535).round().astype('<u2'), 5123, 'VEC4', True)}
    aus['meshes'] = [{'name': name, 'primitives': [{'attributes': at, 'indices': dazu(F(I, '<u2'), 5123, 'SCALAR')}]}]; aus['skins'] = [{'joints': haut['joints'], 'inverseBindMatrices': dazu(acc(haut['inverseBindMatrices']).astype('<f4'), 5126, 'MAT4')}]
    for a in g['animations']:
        kurz = a['name'].split('|')[-1]
        if kurz not in CLIPS: continue
        q = {'name': CLIPS[kurz], 'channels': [], 'samplers': []}; zeit = {}
        for c in a['channels']:
            sa, pf, kn = a['samplers'][c['sampler']], c['target']['path'], c['target']['node']; t = acc(sa['input']).ravel(); v = acc(sa['output']); wahl = np.unique(np.r_[np.arange(0, len(t), 2 if kurz != 'Gallop' else 1), len(t) - 1]); ruhe = np.array(n[kn].get(pf, {'translation': [0, 0, 0], 'rotation': [0, 0, 0, 1], 'scale': [1, 1, 1]}[pf]))
            if np.abs(v - ruhe).max() < 2e-3: continue
            if np.abs(v - v[0]).max() < 5e-4: wahl = np.array([0])
            k = tuple(wahl); zeit[k] = zeit.get(k) or [dazu(t[wahl].astype('<f4'), 5126, 'SCALAR', grenzen=True)]
            if pf == 'rotation': d = v[wahl].copy(); d[1:] *= np.cumprod(np.sign((d[1:] * d[:-1]).sum(1) + 1e-12))[:, None]; o = dazu((d / np.linalg.norm(d, axis=1, keepdims=True) * 32767).round().astype('<i2'), 5122, 'VEC4', True)
            else: o = dazu(v[wahl].astype('<f4'), 5126, 'VEC3')
            q['channels'].append({'sampler': len(q['samplers']), 'target': {'node': kn, 'path': pf}}); q['samplers'].append({'input': zeit[k][0], 'output': o})
        aus['animations'].append(q)
    b.extend(b'\0' * (-len(b) % 4)); aus['buffers'] = [{'byteLength': len(b)}]; j = json.dumps(aus, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(f'{nach}/{name}.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + b); print(name, (len(j) + len(b)) // 1024, 'KB', len(aus['animations']), 'Bewegungen', [m['name'] for m in g['materials']])

if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    for name in FARBEN: tier(name, sys.argv[1], sys.argv[2])
