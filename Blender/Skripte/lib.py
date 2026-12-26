import bpy, bmesh, math, random, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator as P, CubicSpline
pi=math.pi; sin=math.sin; cos=math.cos
class G: M=Matrix(); node='body'; parts=[]; mats={}; seed=1
def lin(h):
    if not isinstance(h,str): return tuple(h[:3])
    h=h.lstrip('#'); return tuple((lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (0,2,4))
def mix(a,b,t): a,b=lin(a),lin(b); t=max(0,min(1,t)); return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
def mul(a,k): return tuple(min(1,x*k) for x in lin(a))
def curve(pts,kind=P):
    f=P([p[0] for p in pts],[p[1] for p in pts]); return lambda t: float(f(max(pts[0][0],min(pts[-1][0],t))))
def nimg(name,fn,n=256):
    y,x=np.mgrid[0:n,0:n]/n*2*pi; h=fn(x,y)
    dx=np.roll(h,-1,1)-np.roll(h,1,1); dy=np.roll(h,-1,0)-np.roll(h,1,0)
    v=np.dstack([-dx,-dy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True)
    a=np.dstack([v*.5+.5,np.ones_like(h)]).astype('f4')
    im=bpy.data.images.new(name,n,n); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(a.ravel()); im.pack(); return im
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); G.mats={}; G.parts=[]; G.M=Matrix()
    def m(n,rough,metal=0,var=.25,vs=9,bump=.3,bs=60,kind='NOISE',edge=.5,stretch=(1,1,1),rv=.15):
        mt=bpy.data.materials.new(n)
        try: mt.use_nodes=True
        except Exception: pass
        t=mt.node_tree; N=t.nodes; L=t.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED')
        def mth(op,a,b_,cl=False):
            q=N.new('ShaderNodeMath'); q.operation=op; q.use_clamp=cl
            for i,x in enumerate((a,b_)):
                if isinstance(x,(int,float)): q.inputs[i].default_value=x
                else: L.new(x,q.inputs[i])
            return q.outputs[0]
        tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L.new(tc.outputs['Object'],mp.inputs[0])
        n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=vs; n1.inputs['Detail'].default_value=6; L.new(mp.outputs[0],n1.inputs['Vector'])
        if kind=='WEAVE':
            w=[]
            for d in ('X','Z'):
                q=N.new('ShaderNodeTexWave'); q.bands_direction=d; q.inputs['Scale'].default_value=bs; q.inputs['Distortion'].default_value=.6; L.new(tc.outputs['Object'],q.inputs['Vector']); w.append(q.outputs[1])
            fine=mth('MULTIPLY',w[0],w[1])
        elif kind=='VORO':
            q=N.new('ShaderNodeTexVoronoi'); q.feature='DISTANCE_TO_EDGE'; q.inputs['Scale'].default_value=bs; L.new(mp.outputs[0],q.inputs['Vector']); fine=mth('MULTIPLY',q.outputs[0],3,True)
        else:
            q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=bs; q.inputs['Detail'].default_value=5; L.new(mp.outputs[0],q.inputs['Vector']); fine=q.outputs[0]
        c=N.new('ShaderNodeVertexColor'); c.layer_name='Col'
        g=N.new('ShaderNodeNewGeometry'); pt=mth('MULTIPLY',mth('SUBTRACT',g.outputs['Pointiness'],.5),7*edge)
        k=mth('ADD',mth('ADD',1-var/2,mth('MULTIPLY',mth('SUBTRACT',n1.outputs[0],.5),var*2.4)),mth('ADD',pt,mth('MULTIPLY',fine,var*.7)))
        k=mth('MAXIMUM',mth('MINIMUM',k,1.7),.3)
        vm=N.new('ShaderNodeVectorMath'); vm.operation='SCALE'; L.new(c.outputs[0],vm.inputs[0]); L.new(k,vm.inputs['Scale']); L.new(vm.outputs[0],b.inputs['Base Color'])
        L.new(mth('ADD',rough-rv/2,mth('MULTIPLY',n1.outputs[0],rv),True),b.inputs['Roughness']); b.inputs['Metallic'].default_value=metal
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.004
        L.new(mth('ADD',fine,mth('MULTIPLY',n1.outputs[0],.8)),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
        G.mats[n]=mt
    m('cloth',.88,0,.30,7,.16,70,'WEAVE',.7); m('leather',.55,0,.35,14,.25,150,'VORO',.9); m('stone',.85,0,.4,8,.9,25,edge=.8)
    m('wood',.75,0,.6,14,.9,40,edge=.9,stretch=(3,3,.5)); m('metal',.3,1,.25,20,.12,90,edge=.6,rv=.3); m('skin',.5,0,.1,14,.1,120,edge=.25)
    m('face',.52,0,.08,14,.06,120,edge=.2); m('nail',.35,0,.05,14,0,120,edge=0); m('lid',.5,0,.05,14,.05,120,edge=0)
    m('hair',.5,0,.35,30,.55,70,edge=.5,stretch=(3,3,.35)); m('gloss',.12,0,.05,5,0,10,edge=0); m('eye',.4,0,0,5,0,10,edge=0,rv=0); m('crystal',.12,0,.2,8,0,20,edge=.6); m('moss',.95,0,.5,20,.9,60,edge=.6)
def glow(c,s=4):
    n='glow_%s_%s'%(c,s)
    if n not in G.mats:
        mt=bpy.data.materials.new(n)
        try: mt.use_nodes=True
        except Exception: pass
        b=next(x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); l=(*lin(c),1)
        b.inputs['Base Color'].default_value=l; b.inputs['Emission Color'].default_value=l; b.inputs['Emission Strength'].default_value=s; b.inputs['Roughness'].default_value=.3
        G.mats[n]=mt
    return n
def mesh(V,F,C,mat,UV=None,smooth=True,solid=0,flip=False):
    me=bpy.data.meshes.new('m'); me.from_pydata([tuple(G.M@Vector(v)) for v in V],[],F)
    if flip: me.flip_normals()
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    if callable(C): cs=[C(i) for i in range(len(V))]
    else: cs=[lin(C)]*len(V)
    ca.data.foreach_set('color',np.array([(*c,1) for c in cs],'f4').ravel())
    uv=me.uv_layers.new(name='UVMap')
    idx=np.zeros(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',idx)
    if UV is None: UV=[((v[0]+v[1]*.7)*2.2,v[2]*2.2) for v in V]
    uv.data.foreach_set('uv',np.array(UV,'f4')[idx].ravel())
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons))
    o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(G.mats[mat] if isinstance(mat,str) else mat)
    if solid:
        s=o.modifiers.new('s','SOLIDIFY'); s.thickness=solid; s.offset=-1 if solid>0 else 1; s.thickness=abs(solid); bake(o)
    G.parts.append((G.node,o)); return o
def bake(o):
    d=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(d)); o.modifiers.clear(); o.data=me
def grid(f,nu,nv,mat,col,closed=False,solid=0,uvs=(4,4),flip=False,smooth=True):
    V=[];UV=[];CC=[]
    cu=nu if closed else nu+1
    for j in range(nv+1):
        for i in range(cu):
            u,v=i/nu,j/nv; V.append(f(u,v)); UV.append((u*uvs[0],v*uvs[1])); CC.append(lin(col(u,v)) if callable(col) else lin(col))
    F=[]
    for j in range(nv):
        for i in range(nu):
            a=j*cu+i; b=j*cu+(i+1)%cu; F.append((a,b,b+cu,a+cu))
    o=mesh(V,F,lambda i:CC[i],mat,UV,smooth,solid,flip)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bm.to_mesh(o.data); bm.free()   # weld poles, else decimate tears holes there
    return o
def spline(pts):
    pts=np.array(pts,float)
    if len(pts)==2: return lambda t: pts[0]*(1-t)+pts[1]*t
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; s=CubicSpline(d/d[-1],pts); return lambda t:s(t)
def tube(pts,r,mat,col,n=10,m=None,flat=1,up=(0,-1,0.01),loop=False,uvs=None,twist=0,ridge=0):
    """r: number or fn(t). flat: thickness/width ratio, thin axis along 'up'"""
    f=spline(pts) if not callable(pts) else pts; m=m or max(6,len(pts)*6 if not callable(pts) else 32); rf=r if callable(r) else (lambda t:r)
    V=[];CC=[];UV=[]; up=np.array(up,float)
    for j in range(m+1):
        t=j/m; p=f(t); e=1e-3; T=f(min(1,t+e))-f(max(0,t-e)); T=T/(np.linalg.norm(T)+1e-12)
        S=np.cross(T,up); S/=np.linalg.norm(S)+1e-9; N=np.cross(S,T); R=max(rf(t),1e-4)
        for i in range(n):
            a=2*pi*i/n+twist*t; k=1+ridge*(cos(a*3))
            V.append(tuple(p+S*cos(a)*R*k+N*sin(a)*R*flat*k)); UV.append(((i/n)*(uvs or 1),t*(uvs or 1)*2)); CC.append(lin(col(t) if callable(col) else col))
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)]
    if not loop: F+=[tuple(range(n))[::-1],tuple(m*n+i for i in range(n))]
    return mesh(V,F,lambda i:CC[i],mat,UV,True,0,True)
def ell(c,r,mat,col,n=24,fn=None,rot=None):
    c=Vector(c); r=(r,r,r) if not hasattr(r,'__len__') else r; R=rot or Matrix()
    def f(u,v):
        a=2*pi*u; b=pi*v; d=Vector((sin(b)*sin(a)*r[0],-sin(b)*cos(a)*r[1],cos(b)*r[2]))
        if fn: d=fn(d)
        return tuple(c+R@d)
    return grid(f,n,max(6,n//2),mat,col,True,flip=True)
def torus(c,R,r,mat,col,axis='Z',sx=1,sy=1,n=40,tw=8,rot=None):
    X=rot or (Matrix.Rotation(pi/2,4,'X') if axis=='Y' else Matrix.Rotation(pi/2,4,'Y') if axis=='X' else Matrix()); c=Vector(c)
    def f(u,v):
        a=2*pi*u;b=2*pi*v; return tuple(c+X@Vector(((R+r*cos(b))*cos(a)*sx,(R+r*cos(b))*sin(a)*sy,r*sin(b))))
    return grid(f,n,tw,mat,col,True)
def gem(c,r,h,mat,col,n=6,rot=None,top=.45):
    c=Vector(c); R=rot or Matrix(); V=[Vector((0,0,-h))]+[Vector((r*sin(2*pi*i/n),-r*cos(2*pi*i/n),-h*.15)) for i in range(n)]+[Vector((r*.95*sin(2*pi*i/n),-r*.95*cos(2*pi*i/n),h*top)) for i in range(n)]+[Vector((0,0,h))]
    F=[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+i,1+(i+1)%n,1+n+(i+1)%n,1+n+i) for i in range(n)]+[(1+n+i,1+n+(i+1)%n,2*n+1) for i in range(n)]
    VV=[];FF=[]
    for q in F:
        FF.append(tuple(range(len(VV),len(VV)+len(q)))); VV+=[tuple(c+R@V[k]) for k in q]
    return mesh(VV,FF,lambda i:mul(col,.75+.5*((i*7)%5)/4),mat,None,False)
def rock(c,r,mat,col,seed=0,flatten=(1,1,1),n=12):
    rr=random.Random(seed); ph=[(Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized(),rr.uniform(.72,.95)) for _ in range(16)]
    def fn(d):
        q=d.normalized(); k=1.0
        for a,h in ph:
            x=q.dot(a)
            if x>0: k=min(k,h/x)
        q=q*k*r; return Vector((q.x*flatten[0],q.y*flatten[1],q.z*flatten[2]))
    o=ell(c,1,mat,lambda u,v:mul(col,.8+.35*(1-v)),n*2,fn); o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons)); return o
def fuse(objs,vox,mat,col,smooth=6,dec=None):
    """merge objects into one organic surface"""
    keep=[]
    for o in objs:
        G.parts=[p for p in G.parts if p[1]!=o]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=objs[0]; m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
    if dec: d=o.modifiers.new('d','DECIMATE'); d.ratio=dec
    bake(o); me=o.data
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    ca.data.foreach_set('color',np.array([(*lin(col(v.co) if callable(col) else col),1) for v in me.vertices],'f4').ravel())
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    me.materials.clear(); me.materials.append(G.mats[mat]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    G.parts.append((G.node,o)); return o
def star(n=5,ri=.42): return [(sin(pi*i/n)*(1 if i%2==0 else ri),cos(pi*i/n)*(1 if i%2==0 else ri)) for i in range(2*n)]
def plate(c,pts,s,th,mat,col,rot=None):
    """extruded flat shape, facing -Y"""
    c=Vector(c); R=rot or Matrix(); n=len(pts); V=[tuple(c+R@Vector((x*s,-th,z*s))) for x,z in pts]+[tuple(c+R@Vector((x*s,th,z*s))) for x,z in pts]
    V+=[tuple(c+R@Vector((0,-th*2.2,0))),tuple(c+R@Vector((0,th*2.2,0)))]
    F=[(i,(i+1)%n,2*n) for i in range(n)]+[((i+1)%n+n,i+n,2*n+1) for i in range(n)]+[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)]
    return mesh(V,F,col,mat,None,False,flip=True)
