"""Packt freie 3D-Modelle in eine Datei fuer das Spiel: nur Form, Farbe und Muster, ohne Bilder.

python3 Modelle/packe.py liste.txt ziel.glb      Zeile in der Liste: name = pfad/zum/modell.gltf
Die Farbe steht im Eckpunkt (0 bis 255), die vierte Zahl sagt, welches Muster aus stoffe.js darauf kommt.
"""
import base64, io, json, os, struct, sys
import numpy as np
from PIL import Image

ART = [('roof', 0), ('wood', 1), ('plank', 1), ('metal', 9), ('gold', 9), ('stone', 14), ('brick', 14), ('hay', 10)]   # Teil vom Materialnamen -> Muster
TYP = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; ZAHL = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def lies(pfad):
    d = open(pfad, 'rb').read(); ort = os.path.dirname(pfad); bin0 = None
    if d[:4] == b'glTF': n = struct.unpack('<I', d[12:16])[0]; g = json.loads(d[20:20 + n]); bin0 = d[28 + n:]
    else: g = json.loads(d)
    def hol(u): return base64.b64decode(u.split(',', 1)[1]) if u.startswith('data:') else open(os.path.join(ort, u.replace('%20', ' ')), 'rb').read()
    puffer = [hol(b['uri']) if 'uri' in b else bin0 for b in g['buffers']]
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = np.dtype('<' + TYP[a['componentType']]); k = ZAHL[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or t.itemsize * k
        r = np.ndarray((a['count'], k), t, puffer[v['buffer']], o, (s, t.itemsize)).copy()
        return r.astype('f4') / np.iinfo(t).max if a.get('normalized') else r
    def bild(i):
        m = g['images'][i]; b = hol(m['uri']) if 'uri' in m else (lambda v: puffer[v['buffer']][v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])(g['bufferViews'][m['bufferView']])
        return np.asarray(Image.open(io.BytesIO(b)).convert('RGB')) / 255.
    return g, acc, bild

srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055)
def frisch(c, hell):   # heller und kraeftiger, damit alles zur bunten Welt passt
    c = np.clip(c, 0, 1) ** hell; g = c @ np.array([.3, .55, .15]); return np.clip(g[:, None] + (c - g[:, None]) * (1 + (1 - hell) * .55), 0, 1)

def matrix(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    x, y, z, w = n.get('rotation', [0, 0, 0, 1]); M = np.eye(4)
    M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * n.get('scale', [1, 1, 1]); M[:3, 3] = n.get('translation', [0, 0, 0]); return M

def modell(pfad, nur=None, ohne=None):
    g, acc, bild = lies(pfad); P, N, C, I = [], [], [], []; hell = .62 if 'mintdotgg' in pfad else .86
    def geh(i, M, an):
        n = g['nodes'][i]; M = M @ matrix(n); an = an or bool(nur and nur in n.get('name', '')) or not nur
        if ohne and ohne in n.get('name', ''): return
        if 'mesh' in n and an:
            for p in g['meshes'][n['mesh']]['primitives']:
                a = p['attributes']; v = acc(a['POSITION']); k = acc(a['NORMAL']); idx = acc(p['indices']).ravel().astype('u4') if 'indices' in p else np.arange(len(v), dtype='u4'); m = g['materials'][p['material']] if 'material' in p else {}; q = m.get('pbrMetallicRoughness', {}); f = np.array(q.get('baseColorFactor', [1, 1, 1, 1])[:3])
                c = srgb(np.tile(f, (len(v), 1)))
                if 'baseColorTexture' in q:
                    b = bild(g['textures'][q['baseColorTexture']['index']]['source']); uv = acc(a['TEXCOORD_0'])
                    c = c * (b.mean((0, 1)) if 'megakit' in pfad else b[np.clip((uv[:, 1] % 1.000001 * b.shape[0]).astype(int), 0, b.shape[0] - 1), np.clip((uv[:, 0] % 1.000001 * b.shape[1]).astype(int), 0, b.shape[1] - 1)])
                name = m.get('name', '').lower(); art = next((z for s, z in ART if s in name), 0)
                P.append((np.c_[v, np.ones(len(v))] @ M.T)[:, :3]); R = np.linalg.inv(M[:3, :3]).T; k = k @ R.T; N.append(k / np.maximum(np.linalg.norm(k, axis=1), 1e-9)[:, None]); C.append(np.c_[frisch(c, hell) * 255, np.full(len(v), art)]); I.append(idx + sum(map(len, P[:-1])))
        for j in n.get('children', []): geh(j, M, an)
    for i in g['scenes'][g.get('scene', 0)]['nodes']: geh(i, np.eye(4), False)
    P, N, C, I = np.concatenate(P), np.concatenate(N), np.concatenate(C).round(), np.concatenate(I)
    z = np.c_[P.round(4), (N * 127).round(), C]; u, inv = np.unique(z, axis=0, return_inverse=True); return u[:, :3].astype('<f4'), np.c_[u[:, 3:6], np.zeros(len(u))].astype('i1'), u[:, 6:].astype('u1'), inv.ravel()[I].astype('<u4')

def packe(liste, ziel):
    g = {'asset': {'version': '2.0', 'generator': 'packe.py'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'buffers': []}; b = b''
    for name, pfad, nur, ohne in liste:
        P, N, C, I = modell(pfad, nur, ohne); I = I.astype('<u2') if len(P) < 65536 else I; ids = []
        for d, ct, ty, nm, z in ((P, 5126, 'VEC3', False, 34962), (N, 5120, 'VEC3', True, 34962), (C, 5121, 'VEC4', True, 34962), (I, 5123 if I.dtype == '<u2' else 5125, 'SCALAR', False, 34963)):
            r = d.tobytes(); v = {'buffer': 0, 'byteOffset': len(b), 'byteLength': len(r), 'target': z}
            if ct == 5120: v['byteStride'] = 4
            a = {'bufferView': len(g['bufferViews']), 'componentType': ct, 'count': len(d), 'type': ty}
            if nm: a['normalized'] = True
            if ct == 5126: a['min'], a['max'] = d.min(0).tolist(), d.max(0).tolist()
            ids.append(len(g['accessors'])); g['accessors'].append(a); g['bufferViews'].append(v); b += r + b'\0' * (-len(r) % 4)
        g['scenes'][0]['nodes'].append(len(g['nodes'])); g['nodes'].append({'name': name, 'mesh': len(g['meshes'])}); g['meshes'].append({'name': name, 'primitives': [{'attributes': {'POSITION': ids[0], 'NORMAL': ids[1], 'COLOR_0': ids[2]}, 'indices': ids[3]}]})
    g['buffers'] = [{'byteLength': len(b)}]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(ziel, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + b); return len(b)

if __name__ == '__main__':
    liste = []
    for z in open(sys.argv[1]):   # name = pfad [nur=Teil] [ohne=Teil]
        z = z.split('#')[0].strip()
        if z: name, r = [s.strip() for s in z.split('=', 1)]; pfad, *o = r.split(' | '); o = dict(s.split('=') for s in o); liste.append((name, pfad.strip(), o.get('nur'), o.get('ohne')))
    print(len(liste), 'Modelle,', packe(liste, sys.argv[2]) // 1024, 'KB')
