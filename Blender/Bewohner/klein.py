"""Macht eine GLB kleiner: Normalen, Gewichte, UV und Drehungen brauchen keine 32 Bit.  python klein.py <datei.glb> ..."""
import sys,json,struct,numpy as np
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def klein(f):
    d=open(f,'rb').read(); L=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+L]); b=d[28+L:]; ac,bv=j['accessors'],j['bufferViews']
    if 'KHR_mesh_quantization' in j.get('extensionsUsed',[]): return
    def lies(i): a=ac[i]; v=bv[a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); n=N[a['type']]; return np.frombuffer(b,CT[a['componentType']],a['count']*n,o).reshape(-1,n)
    D={i:lies(i) for i in range(len(ac))}; ziel={}
    def setz(i,x,ct,pad=0): ac[i].update(componentType=ct,normalized=True); ac[i].pop('min',None); ac[i].pop('max',None); D[i]=np.hstack([x,np.zeros((len(x),pad),x.dtype)]) if pad else x
    for m in j['meshes']:
        for p in m['primitives']:
            A=p['attributes']; i=A['NORMAL']; setz(i,np.round(np.clip(D[i],-1,1)*127).astype('i1'),5120,1); ziel[i]=34962
            for k in A:
                if k!='NORMAL': ziel[A[k]]=34962
                if k.startswith('TEXCOORD') and D[A[k]].min()>=0 and D[A[k]].max()<=1: setz(A[k],np.round(D[A[k]]*65535).astype('<u2'),5123)
            i=A['WEIGHTS_0']; w=D[i]/np.maximum(D[i].sum(1,keepdims=True),1e-9); q=np.floor(w*255).astype('i4'); r=255-q.sum(1); o=np.argsort(-(w*255-q),1)
            for s in range(4): q[np.arange(len(q)),o[:,s]]+=(r>s)
            assert (q.sum(1)==255).all(); setz(i,q.astype('u1'),5121); ziel[p['indices']]=34963
    fertig=set()
    for a in j.get('animations',[]):
        for c in a['channels']:
            i=a['samplers'][c['sampler']]['output']
            if c['target']['path']=='rotation' and i not in fertig: fertig.add(i); setz(i,np.round(np.clip(D[i],-1,1)*32767).astype('<i2'),5122)
    out=bytearray(); nv=[]
    def dazu(x,**k): out.extend(b'\0'*(-len(out)%4)); nv.append(dict(buffer=0,byteOffset=len(out),byteLength=len(x),**k)); out.extend(x); return len(nv)-1
    alt={im['bufferView']:im for im in j.get('images',[])}
    for v,im in alt.items(): q=bv[v]; im['bufferView']=dazu(b[q.get('byteOffset',0):q.get('byteOffset',0)+q['byteLength']])
    gl={}
    for i,a in enumerate(ac):
        x=D[i].tobytes(); k=(x,ziel.get(i)); a.pop('byteOffset',None)
        if k not in gl: gl[k]=dazu(x,**({'target':ziel[i]} if i in ziel else {}),**({'byteStride':4} if D[i].dtype==np.int8 else {}))
        a['bufferView']=gl[k]
    j['bufferViews']=nv; out.extend(b'\0'*(-len(out)%4)); j['buffers']=[{'byteLength':len(out)}]
    for k in('extensionsUsed','extensionsRequired'): j[k]=sorted({*j.get(k,[]),'KHR_mesh_quantization'})
    t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); g=struct.pack('<4sII',b'glTF',2,28+len(t)+len(out))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(out),b'BIN\0')+bytes(out); open(f,'wb').write(g); print(f.split('/')[-1],'%.2f -> %.2f MB'%(len(d)/1e6,len(g)/1e6))
if __name__=='__main__': [klein(f) for f in sys.argv[1:]]
