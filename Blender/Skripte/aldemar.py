from figur import *
import os, bmesh
from PIL import Image, ImageDraw, ImageFilter
# =================== ALDEMAR, star wizard ===================
PARTS=[p for p in os.environ.get('ALD','').split(',') if p]
def ON(k): return not PARTS or k in PARTS
NAVY,DK,LINING,GOLD,BRASS='#232a55','#171c3a','#234a86','#c9a55a','#a98c58'
LEA,LEA2,SKIN,BLUSH='#70492c','#40281a','#d7a07a','#c4614c'
HAIR,HAIR2='#808083','#c2c2c4'
BRD,BRD2='#8b8b8e','#d0d0d1'

# ---------- tools ----------
def unit(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def zrot(v): return Vector((0,0,1)).rotation_difference(Vector(unit(v))).to_matrix().to_4x4()
def yrot(v): return Vector((0,-1,0)).rotation_difference(Vector(unit(v))).to_matrix().to_4x4()
def frame(x,y,z):
    return Matrix(((x[0],y[0],z[0],0),(x[1],y[1],z[1],0),(x[2],y[2],z[2],0),(0,0,0,1)))
def fixn(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); return o
def _lst(n): return np.linspace(0,1,n+1) if isinstance(n,int) else np.array(n,float)
def _wrapuv(o,alt):
    """alt {face index:{vertex:uv}}: per-loop uv on the seam column of closed grids"""
    if not alt: return
    me=o.data; uv=me.uv_layers[0].data
    for fi,d in alt.items():
        for li in me.polygons[fi].loop_indices:
            vi=me.loops[li].vertex_index
            if vi in d: uv[li].uv=d[vi]
def sheet(f,us,vs,mat,col,th=.01,closed=False,uv=None,col_in=None,uv_in=(.5,.96),out=None):
    """cloth with real thickness from f(u,v); outer side carries col/uv, inner side col_in"""
    us=_lst(us); vs=_lst(vs); uv=uv or (lambda u,v:(u,v*.9))
    if closed: us=us[:-1]
    nu,nv=len(us),len(vs)
    P=np.array([[f(u,v) for u in us] for v in vs],float)
    du=(np.roll(P,-1,1)-np.roll(P,1,1)) if closed else np.gradient(P,axis=1)
    N=np.cross(du,np.gradient(P,axis=0)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12
    if out is None: D=(P-P.mean(axis=1,keepdims=True)) if closed else P*np.array([1,1,0.])
    elif callable(out): D=np.array([[out(p) for p in row] for row in P])
    else: D=np.broadcast_to(np.array(out,float),P.shape)
    if np.sum(N*D)<0: N=-N
    T=np.array([[th(u,v) if callable(th) else th for u in us] for v in vs])[:,:,None]
    Q=P-N*T; n=nu*nv
    V=[tuple(p) for p in P.reshape(-1,3)]+[tuple(p) for p in Q.reshape(-1,3)]
    co=[lin(col(u,v)) if callable(col) else lin(col) for v in vs for u in us]
    ci=col_in if col_in is not None else col
    ci=[lin(ci(u,v)) if callable(ci) else lin(ci) for v in vs for u in us]
    UV=[uv(u,v) for v in vs for u in us]+[uv_in]*n
    F=[];alt={}
    cu=nu if closed else nu-1
    for j in range(nv-1):
        for i in range(cu):
            a=j*nu+i; b=j*nu+(i+1)%nu
            if closed and i==nu-1: alt[len(F)]={b:uv(1,vs[j]),b+nu:uv(1,vs[j+1])}
            F.append((a,b,b+nu,a+nu)); F.append((a+n,a+nu+n,b+nu+n,b+n))
    for j in (0,nv-1):
        for i in range(cu):
            a=j*nu+i; b=j*nu+(i+1)%nu; F.append((a,b,b+n,a+n))
    if not closed:
        for i in (0,nu-1):
            for j in range(nv-1):
                a=j*nu+i; b=a+nu; F.append((a,b,b+n,a+n))
    C=co+ci; o=mesh(V,F,lambda i:C[i],mat,UV,True); _wrapuv(o,alt); return fixn(o)
def rings(f,nu,vs,mat,col,uv=None,caps=(1,1),smooth=True):
    """closed tube-like surface from f(u,v), u around; end caps as fans"""
    vs=_lst(vs); uv=uv or (lambda u,v:(u,v*.9)); V=[];UV=[];CC=[]
    for v in vs:
        for i in range(nu):
            u=i/nu; V.append(tuple(f(u,v))); UV.append(uv(u,v)); CC.append(lin(col(u,v)) if callable(col) else lin(col))
    F=[];alt={}
    for j in range(len(vs)-1):
        for i in range(nu):
            a=j*nu+i; b=j*nu+(i+1)%nu
            if i==nu-1: alt[len(F)]={b:uv(1,vs[j]),b+nu:uv(1,vs[j+1])}
            F.append((a,b,b+nu,a+nu))
    for e,j in ((0,0),(1,len(vs)-1)):
        if caps[e]:
            V.append(tuple(np.mean(V[j*nu:(j+1)*nu],axis=0))); UV.append(UV[j*nu]); CC.append(CC[j*nu]); k=len(V)-1
            F+=[(j*nu+i,j*nu+(i+1)%nu,k) for i in range(nu)]
    o=mesh(V,F,lambda i:CC[i],mat,UV,smooth); _wrapuv(o,alt); return fixn(o)
def strand(pts,w,col,th=.55,up=(0,-1,.01),n=9,m=14,base=.6,peak=.3,tip=.08,ridge=.2,mat='hair'):
    """tapered lock with three grooves along its length and a soft tip"""
    pr=curve([(0,base),(peak,1),(.78,.68),(.93,.34+tip),(1,tip)]); a=lin(col)
    return tube(pts,lambda t:w*pr(t),mat,lambda t:tuple(x*(.68+.5*t) for x in a),n,m,th,up,ridge=ridge)
def ball(c,r,mat,col,n=12): return ell(c,r,mat,col,n)
def chain(p,q,r,mat,col,sag=0):
    p,q=A(p,float),A(q,float); m=(p+q)/2+A([0,0,-sag]); return tube([p,m,q],r,mat,col,5,6)
def rectframe(c,w,h,r,mat,col,rot=None,prong=True):
    """buckle frame in the local XZ plane, facing -Y"""
    c=Vector(c); R=rot or Matrix(); k=.25
    pts=[(-w,-h+h*k),(-w,h-h*k),(-w+w*k,h),(w-w*k,h),(w,h-h*k),(w,-h+h*k),(w-w*k,-h),(-w+w*k,-h)]
    pp=[tuple(c+R@Vector((x,0,z))) for x,z in pts]
    def f(t):
        t=(t%1)*8; i=int(t)%8; a=A(pp[i]); b=A(pp[(i+1)%8]); return a+(b-a)*(t-i)
    tube(f,r,mat,col,6,32,loop=True,up=tuple(R@Vector((0,-1,.01))))
    if prong: tube([tuple(c+R@Vector((-w,-r*.6,0))),tuple(c+R@Vector((w*.9,-r*.9,0)))],r*.6,mat,col,5,2)

# ---------- embroidery textures ----------
class Canvas:
    """gold thread mask drawn in metric units on the (u,v) parametrisation of a sheet"""
    def __init__(s,W,H,su,sv,vs=.9,wrap=False):
        s.W,s.H,s.sv,s.vs,s.wrap=W,H,sv,vs,wrap; s.su=su if callable(su) else (lambda v:su)
        s.im=Image.new('L',(W,H),0); s.d=ImageDraw.Draw(s.im)
    def wpx(s,w,v=.5): return max(1,int(round(w*math.sqrt((s.W/s.su(v))*(s.H*s.vs/s.sv)))))
    def _sh(s): return (-1,0,1) if s.wrap else (0,)
    def uvline(s,pts,w,val=255):
        for k in s._sh(): s.d.line([((u+k)*s.W,(1-v*s.vs)*s.H) for u,v in pts],fill=val,width=s.wpx(w,pts[0][1]),joint='curve')
    def loc(s,u0,v0,pts,rot=0): return [(u0+(x*cos(rot)-z*sin(rot))/s.su(v0),v0+(x*sin(rot)+z*cos(rot))/s.sv) for x,z in pts]
    def line(s,u0,v0,pts,w,val=255,rot=0): s.uvline(s.loc(u0,v0,pts,rot),w,val)
    def fill(s,u0,v0,pts,val=255,rot=0):
        for k in s._sh(): s.d.polygon([((u+k)*s.W,(1-v*s.vs)*s.H) for u,v in s.loc(u0,v0,pts,rot)],fill=val)
    def dot(s,u0,v0,r,val=255): s.fill(u0,v0,[(r*cos(k*pi/6),r*sin(k*pi/6)) for k in range(12)],val)
    def ring(s,u0,v0,rx,rz,w,val=255,rot=0,a0=0,a1=2*pi): s.line(u0,v0,[(rx*cos(a0+(a1-a0)*k/40),rz*sin(a0+(a1-a0)*k/40)) for k in range(41)],w,val,rot)
    def star(s,u0,v0,r,n=4,ri=.36,val=255,rot=0): s.fill(u0,v0,[(x*r,z*r) for x,z in star(n,ri)],val,rot)
    def hband(s,v0,h,per=None,val=255,u0=0,u1=1):
        """ornament band along u; v0 lower edge, h height in metres"""
        dv=h/s.sv; per=per or h*1.1
        for f,w in ((.06,.06),(.19,.03),(.81,.03),(.94,.06)): s.uvline([(u,v0+dv*f) for u in np.linspace(u0,u1,80)],w*h,val)
        k=max(2,int(round(s.su(v0+dv/2)*(u1-u0)/per)))
        s.uvline([(u0+(u1-u0)*q,v0+dv*(.5+.17*sin(2*pi*k*q))) for q in np.linspace(0,1,k*12+1)],.045*h,val)
        for i in range(k):
            for q,sg in ((.25,-1),(.75,1)):
                u=u0+(u1-u0)*(i+q)/k; s.dot(u,v0+dv*(.5+sg*.13),.075*h,val)
            s.star(u0+(u1-u0)*(i+.5)/k,v0+dv*.5,.0*h,4,val=val)
    def vband(s,e,w,v0=0,v1=1,per=None,val=255):
        """ornament band along v at the edge u=e (0 or 1); w width in metres"""
        sg=1 if e==0 else -1; per=per or w*1.1; vv=np.linspace(v0,v1,90)
        for f,lw in ((.08,.06),(.2,.03),(.8,.03),(.92,.06)): s.uvline([(e+sg*f*w/s.su(v),v) for v in vv],lw*w,val)
        k=max(2,int(round(s.sv*(v1-v0)/per)))
        s.uvline([(e+sg*w*(.5+.17*sin(2*pi*k*q))/s.su(v0+(v1-v0)*q),v0+(v1-v0)*q) for q in np.linspace(0,1,k*12+1)],.045*w,val)
        for i in range(k):
            for q,g in ((.25,-1),(.75,1)):
                v=v0+(v1-v0)*(i+q)/k; s.dot(e+sg*w*(.5+g*.13)/s.su(v),v,.075*w,val)
    def scatter(s,n,seed,v0=0,v1=1,u0=0,u1=1,val=220,size=.012,keep=None):
        r=random.Random(seed)
        for i in range(n):
            u=r.uniform(u0,u1); v=r.uniform(v0,v1); k=r.random()
            if keep and not keep(u,v): continue
            if k<.45: s.dot(u,v,size*.3,val)
            elif k<.85: s.star(u,v,size*(.7+.6*r.random()),4,.3,val,r.random())
            else: s.star(u,v,size*1.1,5,.42,val,r.random())
    def planet(s,u,v,r,val=170):
        s.ring(u,v,r,r,r*.09,val); s.ring(u,v,r*1.9,r*.55,r*.09,val,.45,-.6,pi+.6); s.dot(u,v,r*.35,val)
    def orbits(s,u,v,r,val=170):
        s.dot(u,v,r*.16,val)
        for k in range(8): s.line(u,v,[(r*.22*cos(k*pi/4),r*.22*sin(k*pi/4)),(r*.34*cos(k*pi/4),r*.34*sin(k*pi/4))],r*.05,val)
        for q,(a,b) in enumerate(((.55,.42),(.8,.6),(1,.78))):
            s.ring(u,v,r*a,r*b,r*.045,val,.3); t=q*2.1+.7; x,z=r*a*cos(t),r*b*sin(t); s.dot(u+(x*cos(.3)-z*sin(.3))/s.su(v),v+(x*sin(.3)+z*cos(.3))/s.sv,r*.08,val)
    def moon(s,u,v,r,val=170,rot=.5):
        p=[(r*cos(a),r*sin(a)) for a in np.linspace(-1.9,1.9,24)]+[(r*.55+r*.95*cos(a)-r*.9,r*.95*sin(a)*1.0) for a in np.linspace(1.5,-1.5,20)]
        s.fill(u,v,[(x,z) for x,z in p[:24]]+[(r*.62*cos(a)+r*.42,r*.95*sin(a)) for a in np.linspace(1.75,-1.75,20)],val,rot)
    def constel(s,u,v,r,seed,val=170):
        q=random.Random(seed); P=[(r*(i-2)*.5+q.uniform(-.15,.15)*r,q.uniform(-.5,.5)*r) for i in range(5)]
        s.line(u,v,P,r*.05,val)
        for i,(x,z) in enumerate(P): s.star(u+x/s.su(v),v+z/s.sv,r*(.2 if i%2 else .14),4,.3,min(255,val+40),q.random())
    def image(s,name):
        a=np.asarray(s.im.filter(ImageFilter.GaussianBlur(.7)),'f4')[::-1]/255; im=bpy.data.images.new(name,s.W,s.H); im.colorspace_settings.name='Non-Color'
        im.pixels.foreach_set(np.repeat(a[:,:,None],4,2).ravel()); im.pack(); return im
def emb(name,base,cv,gold=GOLD,bump=1.6,metal=.55):
    """copy of a base material with gold thread (mask image over the UV map) stitched on top"""
    mt=G.mats[base].copy(); mt.name=name; t=mt.node_tree; N=t.nodes; L=t.links
    b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); bp=next(x for x in N if x.type=='BUMP')
    tex=N.new('ShaderNodeTexImage'); tex.image=cv.image(name); tex.extension='REPEAT'
    uvn=N.new('ShaderNodeUVMap'); uvn.uv_map='UVMap'; L.new(uvn.outputs[0],tex.inputs[0])
    src=b.inputs['Base Color'].links[0].from_socket
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(tex.outputs[0],mx.inputs[0]); L.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*lin(gold),1); L.new(mx.outputs[2],b.inputs['Base Color'])
    q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(tex.outputs[0],q.inputs[0]); q.inputs[1].default_value=metal; L.new(q.outputs[0],b.inputs['Metallic'])
    h=bp.inputs['Height'].links[0].from_socket
    q2=N.new('ShaderNodeMath'); q2.operation='MULTIPLY_ADD'; L.new(tex.outputs[0],q2.inputs[0]); q2.inputs[1].default_value=bump; L.new(h,q2.inputs[2]); L.new(q2.outputs[0],bp.inputs['Height'])
    G.mats[name]=mt; return name
def mats():
    for n,b in (('fein_skin','skin'),):
        m=G.mats[b].copy(); m.name=n; G.mats[n]=m

# ---------- body, robe, mantle ----------
def build_body(c):
    J=c.J; W(w_body(c))
    # inner robe
    fi=surf(c,[(.42,.255),(.6,.225),(.8,.19),(.93,.168),(1.08,.178),(1.2,.16),(1.29,.08)],.84,.045,7,zf=.9)
    z0,z1=.43,1.29
    cv=Canvas(1024,512,1.4,z1-z0,wrap=True); cv.hband(.012/(z1-z0),.055)
    sheet(lambda u,v:fi(2*pi*u+pi,z0+(z1-z0)*v+.01*sin(6*pi*u)*(1-v)**3),48,16,emb('emb_inner','cloth',cv),lambda u,v:mix('#262b52','#30376a',ss(0,.6,v)),.008,True,col_in='#1c2040')
    # coat
    pc=[(.375,.385),(.55,.33),(.75,.245),(.93,.188),(1.05,.198),(1.17,.19),(1.27,.09)]; rc=curve(pc)
    fc=surf(c,pc,.84,.07,9,1,zf=.93); c.fc=fc; z0,z1=.375,1.27
    wo=curve([(z0,.105),(.6,.085),(.93,.055),(1.1,.035),(1.27,.03)]); op=lambda z:math.asin(min(.9,wo(z)/rc(z)))
    hem=lambda th:.012*sin(3*th+.5)+.008*sin(7*th)
    def g(u,v):
        z=z0+(z1-z0)*v; a=op(z); th=a+(2*pi-2*a)*u; return fc(th,z+hem(th)*(1-v)**3)
    su=lambda v:(2*pi-2*op(z0+(z1-z0)*v))*rc(z0+(z1-z0)*v)*.93
    cv=Canvas(2048,1024,su,z1-z0)
    cv.hband(.004/(z1-z0),.075,.075)
    for e in (0,1): cv.vband(e,.07,.085/(z1-z0),1,.07)
    K=lambda u,v:.05<u<.95
    for u,v,k in ((.105,.27,'o'),(.895,.3,'p'),(.885,.47,'m'),(.11,.47,'c'),(.25,.3,'c'),(.75,.3,'o'),(.5,.3,'o'),(.37,.26,'p'),(.63,.27,'m'),(.31,.5,'m'),(.69,.5,'c'),(.5,.52,'p'),(.19,.16,'m'),(.81,.16,'c')):
        if k=='o': cv.orbits(u,v,.075)
        elif k=='p': cv.planet(u,v,.032)
        elif k=='m': cv.moon(u,v,.03)
        else: cv.constel(u,v,.08,int(u*100))
    cv.scatter(110,3,.11,.8,.06,.94,200,.011)
    sheet(g,80,24,emb('emb_coat','cloth',cv),lambda u,v:mix(mul(NAVY,.78),NAVY,ss(0,.5,v)),.011,False,col_in=LINING)
    belt(fc,.93,.05,'leather',LEA,.013,None)
    # belt buckle: ornate oval
    p=Vector(fc(0,.93,.03))
    torus(p,.04,.008,'metal',BRASS,'Y',sx=1,sy=.7,n=28); ell(p+Vector((0,.004,0)),(.036,.008,.024),'metal',mul(BRASS,.75),16); ell(p+Vector((0,-.006,0)),(.016,.008,.011),'metal',mul(BRASS,1.15),12)
    for a in range(6): ball(p+Vector((.026*cos(a*pi/3),-.008,.017*sin(a*pi/3))),.0045,'metal',mul(BRASS,1.2),8)
    for s in (1,-1): tube([tuple(fc(s*.28,.93,.022)),tuple(fc(s*.24,.93,.03))],.008,'metal',BRASS,6,2)
    # cloak hanging behind, bright lining
    pk=curve([(.30,.435),(.6,.365),(.93,.24),(1.15,.215),(1.25,.12)]); span=curve([(.30,1.62),(.9,1.4),(1.1,1.15),(1.25,1.0)])
    def fk(u,v):
        z=.30+.95*v; th=pi+span(z)*(2*u-1); k=pk(z)*(1+.045*(1-v)*sin(7*th+1)+.025*(1-v)*sin(13*th)); return (k*sin(th),-k*.93*cos(th)+.01,z+.015*sin(5*th)*(1-v)**2)
    cv=Canvas(1024,1024,lambda v:2*span(.30+.95*v)*pk(.30+.95*v)*.95,.95)
    cv.hband(.006/.95,.075,.075); cv.orbits(.5,.4,.15,200); cv.scatter(60,5,.1,.72,.04,.96,210,.014)
    for u,v,k in ((.2,.3,'m'),(.8,.3,'p'),(.25,.55,'c'),(.75,.55,'c'),(.5,.66,'m')):
        (cv.moon(u,v,.035,200) if k=='m' else cv.planet(u,v,.035,200) if k=='p' else cv.constel(u,v,.1,int(u*50),200))
    sheet(fk,40,16,emb('emb_cloak','cloth',cv),lambda u,v:mix(mul(NAVY,.7),NAVY,v),.012,False,col_in=LINING)
def build_mantle(c):
    W(w_cape(c)); mp=curve([(0,.09),(.2,.15),(.55,.26),(1,.355)]); mz=curve([(0,1.3),(.2,1.288),(.55,1.23),(1,1.115)])
    def man(u,v):
        a=2*pi*u; am=.028+.04*sin(a)**2; k=mp(v)*(1+am*v*sin(10*a+.5)+.02*v*sin(4*a)); sq=.9-.28*v
        return (k*sin(a),-k*sq*cos(a)+.005,mz(v)-.065*v*v*cos(a)**2+(.01+.022*sin(a)**2)*v*sin(10*a+.5+pi)-.02*v*v*sin(a)**2)
    c.man=man; L=.33
    cv=Canvas(2048,512,lambda v:2*pi*mp(v)*.85,L,wrap=True)
    cv.hband(1-.058/L,.05,.055); cv.uvline([(u,1-.075/L) for u in np.linspace(0,1,60)],.003)
    for i in range(14):
        u=(i+.5)/14
        if i%2: cv.star(u,.52,.026,8,.45,235,.0); cv.dot(u,.52,.006,0)
        else: cv.star(u,.6,.02,4,.3,235); cv.dot(u,.36,.005,230)
        cv.dot(u+.5/14,.44,.0045,230)
    sheet(man,90,13,emb('emb_mantle','cloth',cv),lambda u,v:mix('#2a3264',NAVY,v),.012,True,col_in=LINING)
    # turned collar: rolled folds round the neck
    W('chest')
    def co(u,v):
        a=2*pi*u; b=2*pi*v-pi/2; rr=.036*(1+.16*sin(5*a+1)*sin(b+1)+.08*sin(11*a+b)); R0=.112
        return ((R0+rr*cos(b))*sin(a),-(R0*.88+rr*cos(b))*cos(a)+.014,1.288+rr*sin(b)-.022*cos(a))
    fixn(grid(co,48,12,'cloth',lambda u,v:mix('#2d356a',NAVY,.5+.5*sin(2*pi*v)),True))
    # brooch
    a,v=.66,.5; p=A(man(a/2/pi,v)); n=unit(np.cross(A(man(a/2/pi+.01,v))-p,A(man(a/2/pi,v+.02))-p))
    if n[1]>0: n=-n
    X=yrot(n); p=Vector(p+n*.012); Y=X@Matrix.Rotation(pi/2,4,'X')
    ell(p,(.05,.012,.05),'metal',mul(BRASS,.8),20,rot=X); torus(p,.05,.009,'metal',BRASS,rot=Y,n=28); torus(p+X@Vector((0,-.008,0)),.024,.006,'metal',BRASS,rot=Y,n=18,tw=6)
    for i in range(8): ball(p+X@Vector((.037*cos(i*pi/4),-.011,.037*sin(i*pi/4))),.0065,'metal',mul(BRASS,1.2),8)
    ell(p+X@Vector((0,-.012,0)),(.019,.012,.019),glow('#9fe2ff',1.0),'#9fe2ff',12,rot=X)

# ---------- legs and boots ----------
def build_leg(c,s):
    x=c.fx*s; J=c.J; k=J['knee']; L='L' if s>0 else 'R'
    W(lambda v:(lambda a:{'thigh.'+L:1-a,'shin.'+L:a})(ss(k+.05,k-.05,v[2])))
    rr=curve([(0,.1),(.5,.097),(.74,.092),(.83,.064),(1,.06)])
    tube([(x*.75,0,J['hip']+.04),(x,0,.5),(x,.005,.36),(x,.012,.22)],lambda t:rr(t)*(1+.03*sin(40*t)),'cloth','#232130',14,16)
    W(lambda v:(lambda a:{'shin.'+L:1-a,'foot.'+L:a})(ss(.14,.06,v[2])))
    G.M=Matrix.Translation((x,0,0))@Matrix.Rotation(.3*s,4,'Z')
    b1,b2='#6b472b','#3a2417'
    o=[ell((0,-.112,.05),(.064,.078,.046),'leather',b1,16),ell((0,-.045,.066),(.057,.09,.064),'leather',b1,16),ell((0,.03,.07),(.054,.058,.068),'leather',b1,16),
       tube([(0,.025,.06),(0,.02,.15),(0,.012,.25)],lambda t:.056+.005*t,'leather',b1,16,8),
       torus((0,.012,.112),.053,.010,'leather',b1,n=20,tw=6),torus((0,.014,.142),.055,.009,'leather',b1,n=20,tw=6),torus((0,.0,.2),.055,.008,'leather',b1,n=20,tw=6)]
    fuse(o,.007,'leather',lambda v:mix(b2,b1,ss(.03,.16,v.z)*(1-.35*ss(.17,.2,v.z)*ss(.26,.2,v.z))),4,.32)
    # sole with heel and welt
    def out(a,k=1): return (.069*k*sin(a)*(1+.1*cos(a)),-.052-.145*k*cos(a))
    def zb(y): return .013*math.exp(-((y-.005)/.03)**2)+.012*ss(-.14,-.2,y)
    lev=[(0,.9,0),(.1,1,.006),(.6,1.01,.024),(.9,1,.033),(1,.93,.036)]
    def so(u,v):
        a=2*pi*u; i=min(len(lev)-2,int(v*(len(lev)-1)-1e-9)); f=v*(len(lev)-1)-i; kk=lev[i][1]*(1-f)+lev[i+1][1]*f; z=lev[i][2]*(1-f)+lev[i+1][2]*f
        px,py=out(a,kk); return (px,py,max(z,zb(py)*(1-v))+zb(py)*(1-v)*0)
    rings(so,40,len(lev)-1,'leather','#231811',caps=(1,1))
    tube(lambda t:A([*out(2*pi*t,1.0),.037]),.0055,'leather','#8d6b45',6,40,loop=True,up=(0,0,1))
    # brass toe cap
    def cap(d):
        k=1 if d.y<-.55 else .8
        return Vector((d.x*.067*k,d.y*.081*k,d.z*.049*k))
    ell((0,-.112,.05),1,'metal','#a58852',24,cap)
    tube(lambda t:A([.057*cos(pi*t),-.112-.081*.55-.002,.05+.041*sin(pi*t)]),.0045,'metal','#8a7040',5,16)
    # straps with buckles
    sheet(lambda u,v:(.0625*sin(2*pi*u),.018-.0625*cos(2*pi*u),.148+.03*v+.01*cos(2*pi*u)),24,2,'leather',b2,.006,True)
    a=s*.95; rectframe((.066*sin(a),.018-.066*cos(a),.163+.01*cos(a)),.014,.019,.0042,'metal',BRASS,Matrix.Rotation(a,4,'Z'))
    torus((0,-.035,.076),.064,.008,'leather',b2,'Y',sx=.98,sy=.95,n=24,tw=6)
    rectframe((s*.045,-.04,.118),.013,.015,.004,'metal',BRASS,Matrix.Rotation(s*.5,4,'Z')@Matrix.Rotation(-.9,4,'X'))
    # folded cuff with gold scrolls
    if 'emb_cuff' not in G.mats:
        cv=Canvas(512,256,.5,.13,wrap=True)
        for f in (.08,.9): cv.uvline([(u,f) for u in (0,1)],.004)
        for i in range(4):
            for m in (1,-1):
                pts=[(m*(.012+.03*(q/30)**.8*cos(q*.23)),.0+.035*(q/30)*sin(q*.23)) for q in range(31)]
                cv.line((i+.5)/4,.42,pts,.0035,240)
            cv.star((i+.5)/4,.72,.011,4,.3,240); cv.dot((i+1)/4,.5,.006,240)
        emb('emb_cuff','leather',cv)
    def cf(u,v):
        a=2*pi*u; r=.070+.027*v+.003*sin(3*a+s)+.004*sin(pi*v); return (r*sin(a),.014-r*cos(a),.205+.13*v+.014*cos(a)*v)
    sheet(cf,32,7,'emb_cuff','#5c3f27',.012,True,col_in=b2,uv=lambda u,v:(u+.5,v*.9))
    tube(lambda t:A(cf(t,1))+A([0,0,.002]),.007,'leather','#6a4a2e',6,32,loop=True,up=(0,0,1))
    tube(lambda t:A(cf(t,0)),.006,'leather',b2,6,32,loop=True,up=(0,0,1))
    G.M=Matrix()

# ---------- arms, sleeves, hands ----------
def finger(base,d,n,lens,angs,r,skin,glove,k=.88):
    """glove stub + bare finger (two visible phalanges, knuckles, nail). curls from d towards n. returns joints"""
    d=unit(d); n=unit(n-d*(n@d)); Jn=[A(base,float)]; D=[]; B=[]; a=0
    for L,q in zip(lens,angs):
        a+=q; D.append(d*cos(a)+n*sin(a)); B.append(-(n*cos(a)-d*sin(a))); Jn.append(Jn[-1]+D[-1]*L)
    lat=np.cross(d,n)
    p1=Jn[0]+D[0]*lens[0]*k
    tube([Jn[0]-D[0]*.016,p1],r*1.15,'leather',glove,10,3,up=lat)
    torus(tuple(p1),r*1.13,r*.3,'leather',mul(glove,.65),rot=zrot(D[0]),n=12,tw=6)
    pts=[Jn[0]+D[0]*lens[0]*.5,Jn[1],Jn[2],Jn[3]]; Ls=[np.linalg.norm(pts[i+1]-pts[i]) for i in range(3)]; t1=Ls[0]/sum(Ls); t2=(Ls[0]+Ls[1])/sum(Ls)
    def rf(t):
        kn=1+.1*(math.exp(-((t-t1)/.06)**2)+math.exp(-((t-t2)/.06)**2)); e=(t-.87)/.13
        return r*kn*(1-.1*t)*(math.sqrt(max(2e-3,1-e*e)) if e>0 else 1)
    tube(pts,rf,'skin',lambda t:mix(skin,'#c9745c',.3*(math.exp(-((t-t1)/.05)**2)+math.exp(-((t-t2)/.05)**2))+.35*ss(.8,1,t)),10,26,up=lat)
    l2=np.cross(B[2],D[2]); cc=Jn[3]-D[2]*r*1.0+B[2]*r*.74
    ell(tuple(cc),(r*.6,r*.22,r*.78),'skin','#f3dcd2',10,rot=frame(l2,B[2],D[2]))
    return Jn,B
def glove_trim(w,d,n,sT,Ks,k,dors):
    """wrist strap with stud, brass knuckle plate"""
    X=frame(sT,n,d) if np.linalg.det(np.array([sT,n,d]))>0 else frame(-sT,n,d)
    torus(tuple(w-d*.004),.036*k,.0075*k,'leather',LEA2,rot=X,sx=1.08,sy=.86,n=24,tw=6)
    b=w-d*.004-n*.036*k*.86
    ell(tuple(b),(.011*k,.006*k,.009*k),'metal',BRASS,10,rot=frame(sT,-n,np.cross(sT,-n)) if True else None)
    P=[A(q)+A(dq)*.0105*k for q,dq in zip(Ks,dors)]; P=[P[0]+(P[0]-P[1])*.3]+P+[P[-1]+(P[-1]-P[-2])*.3]
    tube(P,.0125*k,'metal',BRASS,8,16,.42,up=tuple(-A(dors[1])))
    for q,dq in zip(Ks,dors): ball(tuple(A(q)+A(dq)*.013*k),.0075*k,'metal',mul(BRASS,1.2),8)
def hand_L(c,k=.95):
    """relaxed open hand, back of the hand to the front"""
    s='L'; W('hand.'+s); E,w=A(c.arm[s][1]),A(c.arm[s][2]); d=unit(unit(w-E)+A([-.05,-.12,-.25])); n=A([-.4,.9,.12]); n=unit(n-d*(n@d)); sT=np.cross(n,d)
    o=[tube([w-d*.03,w+d*.03*k,w+d*.09*k],lambda t:(.03+.014*ss(0,.6,t))*k,'leather',LEA,12,8,.42,up=tuple(n)),
       ell(tuple(w+d*.036*k+sT*.027*k+n*.012*k),.021*k,'leather',LEA,10),tube([w-d*.06,w],lambda t:.037-.004*t,'leather',LEA,12,3)]
    off=(.031,.0105,-.0105,-.03); Lp=(.086,.091,.087,.079); spl=(.13,.03,-.08,-.2)
    lens=((.034,.024,.021),(.038,.027,.022),(.035,.025,.021),(.028,.019,.018)); angs=((.3,.5,.4),(.42,.62,.45),(.52,.68,.45),(.6,.7,.5)); rad=(.0105,.011,.0103,.0092)
    Ks=[];Bs=[];fl=[]
    for i in range(4):
        b=w+d*Lp[i]*k+sT*off[i]*k; o.append(ell(tuple(b-n*.003),.0125*k,'leather',LEA,8)); fl.append((b,unit(d+sT*spl[i])))
    fuse(o,.0035,'leather',lambda v:mix(LEA2,LEA,.75),3,.3)
    for i,(b,dd) in enumerate(fl):
        Jn,B=finger(b,dd,n,[q*k for q in lens[i]],angs[i],rad[i]*k,SKIN,LEA); Ks.append(Jn[0]); Bs.append(-n)
    finger(w+d*.03*k+sT*.038*k+n*.01*k,unit(d*.75+sT*.6+n*.2),unit(n*.7-sT*.55),[.03*k,.028*k,.025*k],(.1,.3,.35),.0122*k,SKIN,LEA)
    glove_trim(w,d,n,sT,Ks,k,Bs)
def hand_R(c,g,gz,rs,k=.95):
    """right hand closed round the vertical staff (radius rs) at g"""
    W('hand.R'); w=A(c.arm['R'][2]); gg=A([g[0],g[1],gz]); o=[]
    P=lambda ang,r,z=0: gg+A([r*cos(ang),r*sin(ang),z])
    ph0=math.radians(-100); rp=rs+.015*k
    arc=[P(math.radians(a),rp) for a in (-113,-83,-47,-13)]
    o.append(tube(arc+[w+A([0,0,.004]),],lambda t:(.016+.004*ss(.5,1,t))*k,'leather',LEA,12,14,2.75-.9*0,up=(0,0,1)))
    o.append(tube([w+(w-arc[-1])*-.2,w+unit(w-arc[-1])*.06],lambda t:.036,'leather',LEA,12,3))
    o.append(ell(tuple(P(math.radians(-20),rp+.002,.03*k)),.017*k,'leather',LEA,10))
    zs=(.0375,.0125,-.0125,-.0365); lens=((.034,.024,.021),(.038,.027,.022),(.035,.025,.021),(.028,.019,.018)); rad=(.0105,.011,.0103,.0092); dph=(0,-.03,0,.1)
    fl=[]
    for i in range(4):
        r=rad[i]*k; rw=rs+r+.0015; ph=ph0+dph[i]; b=P(ph,rw,zs[i]*k); al=[2*math.asin(min(.95,L*k/(2*rw))) for L in lens[i]]
        o.append(ell(tuple(P(ph,rw+.003,zs[i]*k)),.0128*k,'leather',LEA,8))
        fl.append((b,A([sin(ph),-cos(ph),0]),-A([cos(ph),sin(ph),0]),[L*k for L in lens[i]],(al[0]/2,(al[0]+al[1])/2,(al[1]+al[2])/2),r))
    fuse(o,.0035,'leather',lambda v:mix(LEA2,LEA,.75),3,.3)
    Ks=[];Bs=[]
    for b,d,n,L,an,r in fl:
        Jn,B=finger(b,d,n,L,an,r,SKIN,LEA); Ks.append(Jn[0]); Bs.append(-n)
    # thumb the other way round, above the index finger
    r=.0122*k; rw=rs+r+.0015; ph=math.radians(-23); L=[.03*k,.028*k,.025*k]; al=[2*math.asin(min(.95,q/(2*rw))) for q in L]
    ph=math.radians(-62); finger(P(ph,rw+.004,.04*k),unit(A([-.25*sin(ph),.25*cos(ph),1])),-A([cos(ph),sin(ph),0]),[q*.9 for q in L],(.02,.22,.3),r,SKIN,LEA)
    d=unit(arc[-1]-w); n=unit(gg-w-d*((gg-w)@d)); n[2]=0; n=unit(n-d*(n@d)); sT=np.cross(d,n)
    glove_trim(w,d,n,sT,Ks,k,Bs)
def build_arm(c,s,end):
    S,E,w=[A(q,float) for q in c.arm[s]]; sg=1 if s=='L' else -1
    W(w_arm(c,s))
    tube([S,E],.052,'cloth','#22264a',10,4)
    tube([E,(E+w)/2,w+(w-E)*.02],lambda t:.05-.014*t,'leather',LEA,12,8)
    for q in (.62,.8):
        p=E+(w-E)*q; torus(tuple(p),.05-.014*q+.002,.005,'leather',LEA2,rot=zrot(w-E),n=18,tw=6)
    e=E+(w-E)*end; f=spline([S-A([sg*.11,0,-.01]),S,E,e]); d=[0,.11,.11+np.linalg.norm(E-S),.11+np.linalg.norm(E-S)+np.linalg.norm(e-E)]; tE=d[2]/d[3]; Lr=d[3]
    rr=curve([(0,.085),(d[1]/Lr,.083),(tE,.08),(1,.118)])
    def g(u,v):
        p=A(f(v)); T=unit(A(f(min(1,v+.01)))-A(f(max(0,v-.01)))); X=unit(np.cross(T,[0,0,1])); Y=np.cross(X,T); a=2*pi*u
        r=rr(v)*(1+.05*sin(46*v)*math.exp(-((v-tE)/.16)**2)+.02*sin(3*a+7*v))
        o=X*cos(a)*r+Y*sin(a)*r; o[2]-=.055*ss(tE,1,v)**1.4*max(0,-o[2]/r)**1.3; return tuple(p+o)
    if 'emb_sleeve' not in G.mats:
        cv=Canvas(1024,512,.68,.5,wrap=True); cv.hband(.86,.05,.055); cv.uvline([(u,.83) for u in (0,1)],.003); cv.scatter(26,7,.3,.8,0,1,200,.011); cv.constel(.25,.6,.09,4); cv.constel(.72,.5,.08,9); cv.moon(.5,.68,.022)
        emb('emb_sleeve','cloth',cv)
    sheet(g,28,26,'emb_sleeve',lambda u,v:mix(NAVY,mul(NAVY,.85),v),.01,True,col_in=LINING)
# ---------- head ----------
def build_head(c):
    W('head'); R=c.R; H=c.H; sk=SKIN
    Pt=lambda x,y,z:H+Vector((x*R,y*R,z*R))
    def fn(d):
        low=max(0,-d.z); k=1-.13*low**1.8; r=1.0
        if d.y<0:
            for s in (1,-1): r-=.085*math.exp(-(((d.x-s*.40)/.2)**2+((d.z-.1)/.14)**2))
        return Vector((d.x*k*.9*R*r,d.y*.96*R*r-(.05*R*low if d.y<0 else 0),d.z*1.05*R))
    o=[ell(H,1,'skin',sk,48,fn)]
    o+=[ell(Pt(0,-1.07,-.2),(.13*R,.125*R,.105*R),'skin',sk,14),tube([Pt(0,-.9,.17),Pt(0,-.97,-.02),Pt(0,-1.05,-.17)],lambda t:(.055+.045*t)*R,'skin',sk,8,8)]
    for s in (1,-1):
        o+=[ell(Pt(s*.12,-.97,-.24),(.075*R,.085*R,.065*R),'skin',sk,10),
            ell(Pt(s*.47,-.71,-.21),(.23*R,.17*R,.18*R),'skin',sk,14),
            tube([Pt(s*.1,-.9,.28),Pt(s*.38,-.85,.32),Pt(s*.68,-.6,.22)],lambda t:.078*R,'skin',sk,8,8),
            ell(Pt(s*.4,-.73,-.1),(.19*R,.09*R,.055*R),'skin',sk,10),
            ell(Pt(s*.92,.06,-.02),(.055*R,.13*R,.2*R),'skin',sk,14,rot=Matrix.Rotation(-s*.3,4,'Y')@Matrix.Rotation(s*.25,4,'Z'))]
    o+=[ell(Pt(0,-.87,-.5),(.15*R,.07*R,.045*R),'skin',sk,10),ell(Pt(0,-.78,-.72),(.3*R,.2*R,.22*R),'skin',sk,12),
        tube([(0,.02,c.J['neck']-.06),(0,.015,c.J['head']-.45*R)],lambda t:.4*R,'skin',sk,14,5)]
    def col(v):
        p=(v-H)/R; cc=lin(sk)
        if p.y<-.3:
            b=sum(math.exp(-(((p.x-s*.47)/.22)**2+((p.z+.2)/.15)**2)) for s in (1,-1))*.6+math.exp(-((p.x/.13)**2+((p.z+.2)/.11)**2))*.5
            cc=mix(cc,BLUSH,min(1,b))
            e=sum(math.exp(-(((p.x-s*.38)/.17)**2+((p.z-.09)/.1)**2)) for s in (1,-1)); cc=mix(cc,'#a8735c',e*.5)
            cc=mix(cc,'#b0584e',.8*math.exp(-((p.x/.15)**2+((p.z+.5)/.04)**2)) if p.y<-.7 else 0)
            if p.y<-.85: cc=mix(cc,'#4d2a22',min(1,sum(math.exp(-(((p.x-s*.075)/.035)**2+((p.z+.3)/.03)**2)) for s in (1,-1))))
        return cc
    h=fuse(o,.006,'skin',col,4,.28); c.bvh=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get())
    # eyes: ball in socket, iris, pupil, lids, lash line, highlight
    re=.165*R; rl=re*1.13
    for s in (1,-1):
        Ce=A(Pt(s*.385,-.69,.09)); X=zrot((0,-1,-.03))
        bs=[0,.1,.18,.21,.28,.36,.44,.5,.55,.7,1.0,1.4,1.9,2.5,pi]
        def eb(u,v):
            b=bs[int(round(v*(len(bs)-1)))]; a=2*pi*u; return tuple(Vector(Ce)+X@Vector((re*sin(b)*cos(a),re*sin(b)*sin(a),re*cos(b))))
        def ec(u,v):
            b=bs[int(round(v*(len(bs)-1)))]
            if b<.2: return '#0a0706'
            if b<.51: return mix(mix('#e8a93a','#9a5f1c',ss(.22,.5,b)),'#f6cf6a',.35*(.5+.5*sin(12*pi*u))*ss(.5,.3,b))
            if b<.56: return '#4a2c12'
            return mix('#f1ebe4','#d9b9ad',ss(.9,1.7,b))
        rings(eb,24,len(bs)-1,'gloss',ec,caps=(0,0))
        hl=Vector(Ce)+X@Vector((re*.38*-1 if s>0 else re*.38*-1,re*.0,0))
        hp=A(Ce)+unit(A([-.28,-1,.3]))*re*1.005; ell(tuple(hp),(re*.17,re*.05,re*.17),glow('#ffffff',1.0),'#ffffff',8)
        def lid(up):
            def f(u,v):
                lam=(u-.5)*2*1.45*s; q=cos((u-.5)*pi); em=(.53 if up else -.34)*q**.9+(-.06 if up else -.03)-.09*(u-.5)*2*(1 if up else .6)
                e=em+((1.45 if up else -1.45)-em)*v; rr=rl*(1+.03*(1-v))
                return tuple(Ce+rr*A([sin(lam)*cos(e),-cos(lam)*cos(e),sin(e)]))
            return f
        for up in (1,0):
            f=lid(up); sheet(f,16,5,'fein_skin',lambda u,v:mix(mix(SKIN,'#a8735c',.45),'#9a5f52',.5*ss(.3,0,v)),.0028,False,out=lambda p:p-Ce)
        f=lid(1); tube(lambda t:A(f(.04+.92*t,0))+unit(A(f(.04+.92*t,0))-Ce)*.0006,lambda t:.0024*(.5+.6*sin(pi*t)),'eye','#30221c',5,16)
    # bushy brows: short overlapping strands on the brow ridge, inner ends raised
    r=random.Random(4)
    for s in (1,-1):
        for i in range(18):
            q=(i//2)/8; x0=.09+.42*q+.02*(i%2); z0=.42-.11*q**1.1+.035*(i%2); l=.14+.04*r.random(); dz=.32-.6*q
            lock([on(c,s*x0,z0,.0),on(c,s*(x0+l*.5),z0+l*.5*dz+.012,.055+.02*(i%2)),on(c,s*(x0+l),z0+l*dz,.03)],(.05+.014*r.random())*R,'hair',mul(mix(BRD,BRD2,.35+.5*r.random()),.85+.2*r.random()),.7,n=6,m=6,base=.75,peak=.35)
    # crow's feet, forehead lines, lower lip
    wr=lambda P:tube(P,lambda t:.0005+.0017*sin(pi*t),'skin','#c08c70',5,8)
    for s in (1,-1):
        for dz in (.13,.02,-.09): wr([on(c,s*.6,.09+dz*.3,.003),on(c,s*.635,.09+dz*.6,.003),on(c,s*.67,.09+dz*.85,.003)])
        wr([on(c,s*.22,-.02,.004),on(c,s*.38,-.075,.004),on(c,s*.52,-.05,.004)])
    for z,w_ in ((.5,.36),(.585,.3)): wr([on(c,x*w_,z+.012*cos(x*3),.003) for x in (-1,-.5,0,.5,1)])
    ell(Pt(0,-.895,-.555),1,'fein_skin','#b2625a',12,lambda d:Vector((d.x*.16*R,d.y*.075*R,(d.z*.045+.11*d.x*d.x)*R)))
# ---------- hair, beard, braid ----------
def build_hair(c):
    W(w_hair(c)); R=c.R; H=A(c.H); r=random.Random(2)
    ell(c.H+Vector((0,.13*R,-.08*R)),(.94*R,.9*R,1.02*R),'hair',mul(HAIR,.55),20)
    for layer in range(3):
        N=(15,18,16)[layer]
        for i in range(N):
            a=pi+(-1+2*i/(N-1))*(2.0,2.12,2.05)[layer]+r.uniform(-.04,.04); sd=abs(sin(a)); u=(a/2/pi)%1
            wv=r.uniform(.07,.13)*(1 if i%2 else -1); p0=r.random()*6; pts=[]
            for z,ro in ((.3,.9),(.05,1.04+.035*layer),(-.35,1.1+.045*layer),(-.68,1.15+.055*layer)):
                aa=a+wv*sin(p0+4.5*z)*ss(.5,-.2,z); ro*=(1+.035*sin(p0*2+6*z))*(1+.07*sd); pts.append(tuple(H+R*A([.9*ro*sin(aa),-.93*ro*cos(aa)+.1,z])))
            v1=.27+.05*layer+.05*r.random(); ln=r.uniform(.1,.34); out=A([sin(a),-cos(a),0]); wa=wv*.6
            p1=A(c.man((u+wa*.1)%1,v1))+A([0,0,.042]); p2=A(c.man((u-wa*.12)%1,v1+ln*.6))+A([0,0,.036]); p3=p2+out*.024+A([0,0,.01])
            strand(pts+[tuple(p1),tuple(p2),tuple(p3)],(.19,.15,.115)[layer]*R,mul(mix(HAIR,HAIR2,.12+.33*layer+.3*r.random()),.88+.2*r.random()),.5,up=(sin(a),-cos(a),.01),n=(6,9,9)[layer],m=15,base=.7,peak=.3,tip=.1,ridge=.08)
def build_beard(c):
    R=c.R; H=A(c.H); r=random.Random(7); Pt=lambda p:tuple(H+R*A(p)); W(w_beard(c))
    cc=lambda lo=.2,hi=.8:mul(mix(BRD,BRD2,lo+(hi-lo)*r.random()),.88+.2*r.random())
    def core(u,v):
        a=2*pi*u; z=-.62-.78*v; k=(1-v)**.5; return Pt((.62*k*sin(a),-.62-.06*v-.3*k*cos(a)-.08*sin(pi*v),z))
    rings(core,20,10,'hair',mul(BRD,.42),caps=(1,1))
    zr=-1.4   # where the beard gathers into the braid
    for q in range(2):   # jaw rows from the sideburns round the chin
        N=13-2*q
        for i in range(N):
            a=(-1+2*i/(N-1))*(1-.08*q); b=a*1.32; ab=abs(a)
            x0=.82*sin(b); y0=-.8*cos(b)-.12+.07*q; z0=-.44+.5*ab**1.6-.14*q
            ze=zr+.34*ab**1.3+.08*r.random()-.06*q; xe=.15*a+.05*a*q; wv=r.uniform(.035,.07)*(1 if i%2 else -1); ph=r.random()*3
            pts=[(x0*.93,y0+.1,z0+.1)]
            for t in (.16,.36,.56,.76,.92,1):
                z=z0+(ze-z0)*t; x=x0+(xe-x0)*t**1.5+.13*a*sin(pi*t)+wv*sin(ph+8*t)*(1-.3*t)
                y=y0+(-1.0-y0)*t**.7*(1-.5*ab)-.14*sin(pi*t)*(1-.45*ab)+.05*q*sin(pi*t)+.02*sin(ph+8*t+1.5)
                pts.append((x,y,z))
            strand([Pt(p) for p in pts],(.15+.04*r.random())*R,cc(.15+.2*(1-q),.65+.25*(1-q)),.55,m=15,n=9 if q==0 else 6,base=.65,peak=.3,tip=.12)
    for s in (1,-1):   # cheek locks falling over the jaw row
        for i in range(5):
            x0=.26+.11*i; wv=.05*(1 if i%2 else -1)
            strand([Pt(p) for p in ((s*x0,-.97+.35*x0**2+.1,-.34+.03*i),(s*(x0+.1),-1.08+.42*x0**2,-.55),(s*(x0+.08+wv),-1.13+.4*x0**2,-.8),(s*(x0*.75-wv),-1.12+.25*x0**2,-1.05),(s*x0*.45,-1.06,-1.27),(s*x0*.25,-1.01,zr+.04))],(.13+.03*r.random())*R,cc(.3,.8),.55,m=15,base=.6,peak=.35,tip=.12)
    for i in range(9):   # chin locks from under the lip
        a=(i-4)/4; wv=.055*(1 if i%2 else -1)
        strand([Pt(p) for p in ((a*.3,-.88,-.6),(a*.34+wv,-1.07,-.76),(a*.27-wv,-1.14,-.95),(a*.17+wv*.6,-1.11,-1.15),(a*.09-wv*.3,-1.05,-1.32),(a*.04,-1.0,zr-.03))],(.13+.03*r.random())*R,cc(.3,.8),.55,m=15,base=.6,peak=.3,tip=.12)
    W('head')
    for s in (1,-1):   # moustache: overlapping strands, tips turned up in a smile
        for i in range(8):
            k=1-.075*i; j=i%4; g=i//4
            strand([Pt(p) for p in ((s*(.015+.03*g),-.99,-.325-.016*j),(s*(.2+.02*g),-1.1+.012*j,-.365-.028*j-.012*g),(s*.46*k,-1.04+.01*j,-.455-.034*j),(s*.7*k,-.9,-.455-.04*j+.02),(s*.83*k,-.8,-.385-.045*j+.03))],(.085-.004*i)*R,mul(BRD2,1.02+.1*r.random()),.66,m=14,base=.55,peak=.36,tip=.1,ridge=.22)
    # braid: overlapping plaits, gold ring, pearl, tuft
    W(w_beard(c)); cen=spline([(0,-.185,1.215),(-.012,-.228,1.15),(-.026,-.243,1.08),(-.03,-.232,1.012)])
    tube(cen,lambda t:.017*(1-.3*t),'hair',mul(BRD,.5),8,16)
    nb=11
    for k in range(nb):
        t=k/(nb-1); p=A(cen(.0+.93*t)); sg=1 if k%2 else -1; sc=1-.3*t
        strand([tuple(p+sc*A(q)) for q in ((sg*.036,.004,.03),(sg*.026,-.014,.012),(sg*.004,-.021,-.008),(-sg*.016,-.012,-.026),(-sg*.024,.002,-.038))],.021*sc,mul(mix(BRD,BRD2,.5+.4*((k*5)%3)/2),1),.8,up=(0,-1,0),n=9,m=10,base=.5,peak=.42,tip=.3,ridge=.2)
    e=A(cen(1)); W('beard2')
    torus(tuple(e+A([0,0,.002])),.02,.0085,'metal',BRASS,n=18,sx=1,sy=.9); ball(tuple(e+A([0,-.002,-.024])),.017,'crystal','#f3eee6',14)
    for i in range(6):
        a=i*pi/3; strand([tuple(e+A([0,0,-.032])),tuple(e+A([.012*cos(a),.012*sin(a),-.05])),tuple(e+A([.02*cos(a),.02*sin(a),c.bz-e[2]]))],.013,BRD2,.8,n=6,m=6,base=.6,tip=.1)
# ---------- hat ----------
def build_hat(c):
    R=c.R; H=A(c.H); M=np.array(Matrix.Rotation(-.28,3,'X')); O=H+A([0,.06*R,.6*R]); c.hM=Matrix.Rotation(-.28,4,'X')
    sp=spline([(0,0,0),(0,.06,.7),(.1,.1,1.3),(.5,.1,1.78),(1.12,.06,1.66),(1.52,.02,1.2)])
    P=lambda q:O+M@(A(q,float)*R)
    c.hs=[tuple(P(sp(t))) for t in (0,.45,.75,1)]
    S=[P(sp(t/24)) for t in range(25)]
    def wh(v):
        p=A(v); k=int(np.argmin([np.linalg.norm(p-q) for q in S]))/24; q=M.T@(p-O)
        if q[2]<.3*R and np.linalg.norm(q[:2])>.5*R and k<.3: return {'head':1}
        a=ss(.3,.55,k); b=ss(.62,.88,k); return {'head':1-a,'hat1':a*(1-b),'hat2':a*b}
    W('head'); rb=2.12; r0=.86
    def br(u,v):
        a=2*pi*u; k=r0*.88+(rb*(1+.05*sin(3*a+1)+.03*sin(5*a+2))-r0*.88)*v
        z=-(.16+.16*sin(a)**2)*v**1.6+.075*v*sin(4*a+.6)+.04*v*sin(7*a+1)
        return tuple(P((k*sin(a),-k*cos(a),z)))
    sheet(br,72,9,'cloth',lambda u,v:mix(NAVY,mul(NAVY,.85),v),.013,True,col_in=lambda u,v:mix('#222852','#2c3670',ss(.1,.8,v)),out=(0,0,1))
    tube(lambda t:A(br(t,1))-M@A([0,0,.0065]),.0075,'metal',BRASS,6,72,loop=True,up=(0,0,1))
    rr=curve([(0,r0),(.3,.8),(.5,.7),(.68,.5),(.85,.26),(1,.05)])
    def cone(u,v):
        a=2*pi*u; p=A(sp(v)); q=unit(A(sp(min(1,v+.01)))-A(sp(max(0,v-.01)))); X=unit(np.cross([0,1,0],q)); Y=np.cross(q,X)
        fo=sum(math.exp(-((v-(v0+.04*sin(a+ph)))/.026)**2) for v0,ph in ((.25,0),(.4,2.2),(.55,4.2),(.7,1.2)))
        k=rr(v)*(1.05-.17*fo+.025*sin(v*30+2.2*sin(a+1))*min(1,v*5)+.04*sin(3*a+9*v)*v)
        return tuple(P(p+X*k*sin(a)-Y*k*cos(a)))
    c.conep=cone
    cv=Canvas(1024,1024,.62,.5,wrap=True); cv.scatter(46,11,.16,.97,0,1,235,.02)
    for u,v in ((.08,.42),(.4,.3),(.7,.5),(.93,.68),(.55,.75),(.22,.62)): cv.moon(u,v,.03,235,u*9)
    cv.constel(.3,.46,.1,3,200); cv.constel(.82,.36,.1,8,200)
    W(wh); rings(cone,44,64,emb('emb_hat','cloth',cv),lambda u,v:mix(mul(NAVY,.8),NAVY,ss(0,.25,v)),caps=(1,1))
    # leather band with brass buckle
    def bn(u,v):
        w_=.035+.095*v; p=A(cone(u,w_)); o=P(sp(w_)); return tuple(o+(p-o)*1.045+unit(p-o)*.004)
    W('head'); sheet(bn,48,3,'leather',LEA,.008,True)
    for v in (0,1): tube(lambda t,v=v:A(bn(t,v)),.0045,'leather',LEA2,5,48,loop=True,up=(0,0,1))
    p=A(bn(0,.5)); n=unit(p-P(sp(.08))); X=yrot(n)
    rectframe(tuple(p+n*.008),.04,.031,.0075,'metal',BRASS,X); ell(tuple(p+n*.004),(.03,.006,.022),'metal',mul(BRASS,.7),10,rot=X)
    # charms on the brim
    for a in (1.15,-1.2,2.3,-2.25,pi+.2,.5,-.55):
        e=A(br(a/2/pi%1,1)); chain(e-A([0,0,.01]),e-A([0,0,.04]),.0035,'metal',BRASS); ball(tuple(e-A([0,0,.05])),.012,'metal',BRASS,10); ball(tuple(e-A([0,0,.063])),.005,'metal',mul(BRASS,.8),6)
    # tip: chain and star
    W('hat2'); e=A(c.hs[3]); ball(tuple(e),.014,'metal',BRASS,10); chain(e,e-A([0,0,.05]),.0035,'metal',BRASS)
    plate(tuple(e-A([0,0,.078])),star(5,.45),.03,.006,'metal',BRASS); ball(tuple(e-A([0,0,.05])),.006,'metal',BRASS,6)
# ---------- staff ----------
def facet_gem(c,r,h,n=6,top=.3):
    c=A(c); V=[A([0,0,-h])]+[A([r*sin(2*pi*i/n),-r*cos(2*pi*i/n),-h*.12]) for i in range(n)]+[A([r*.92*sin(2*pi*i/n),-r*.92*cos(2*pi*i/n),h*top]) for i in range(n)]+[A([0,0,h])]
    F=[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+i,1+(i+1)%n,1+n+(i+1)%n,1+n+i) for i in range(n)]+[(1+n+i,1+n+(i+1)%n,2*n+1) for i in range(n)]
    sh=['#2fa8e8','#5cc4f4','#93defc','#c8f4ff']; B={k:([],[]) for k in sh}; Ld=unit([-.5,-.6,.65])
    for q in F:
        nn=unit(np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]]))
        if nn@np.mean([V[i] for i in q],axis=0)<0: q=q[::-1]; nn=-nn
        k=sh[int(min(3,max(0,(nn@Ld*.5+.5)*4.2-.3)))]; VV,FF=B[k]
        FF.append(tuple(range(len(VV),len(VV)+len(q)))); VV+=[tuple(c+V[i]) for i in q]
    for k,(VV,FF) in B.items():
        if FF: mesh(VV,FF,k,glow(k,1.0),None,False)
def build_staff(c,g,gz,rs):
    W('hand.R'); gx,gy=g; zt=1.41; w1,w2='#553925','#2c1b11'
    for i in range(3):
        def f(t,i=i):
            z=.004+(zt-.004)*t; a=2*pi*i/3+30*t+.5*sin(9*t+i); grip=math.exp(-((z-gz)/.1)**2)
            k=(rs-.0155)*ss(0,.06,z)*(1+.3*sin(31*t+2*i)*(1-grip))+.014*ss(1.2,1.31,z)*ss(1.41,1.33,z)
            return A([gx+k*cos(a)+.006*sin(5.5*pi*t)*(1-grip)*ss(0,.2,z),gy+k*sin(a),z])
        tube(f,lambda t,i=i:.016*(1+.1*sin(40*t+3*i))*(.7+.3*ss(0,.04,t)),'wood',lambda t,i=i:mix(w1,w2,.5+.5*sin(23*t+i*2)),8,92,ridge=.07)
    ctr=A(c.top); rx,ry,rz=.12,.085,.195
    r=random.Random(3)
    for i,(am,tw,b1,th) in enumerate(((-.3,1.5,2.95,.027),(.2,-1.2,2.5,.022),(pi-.35,-1.6,3.0,.027),(pi+.25,1.3,2.6,.022),(.6,.9,1.75,.017),(pi+.6,-1.0,2.1,.017),(pi/2,2.4,2.75,.018),(-.05,-2.0,2.2,.02),(pi+.05,2.1,2.3,.02),(-pi/2+.9,-1.4,1.3,.014))):
        ph=r.random()*6
        def f(t,am=am,tw=tw,b1=b1,ph=ph):
            b=.1+(b1-.1)*t; a=am+tw*(t-.45); k=(1+.07*sin(9*t+ph))*(1-.5*ss(.72,1,t)**1.5)
            return ctr+A([rx*sin(b)*cos(a)*k,ry*sin(b)*sin(a)*k,-rz*cos(b)*(1-.12*ss(.8,1,t))])
        tube(f,lambda t,th=th,ph=ph:th*(1-.72*t)*(1+.12*sin(30*t+ph)),'wood',lambda t,ph=ph:mix(w1,w2,.5+.5*sin(19*t+ph)),8,44,ridge=.07)
    facet_gem(ctr,.052,.095)
    for i,(x,y,z) in enumerate(((.07,-.04,.09),(-.06,-.06,-.07),(.03,-.07,-.12),(-.075,-.03,.11),(.0,-.075,.15),(.085,-.02,-.03))): gem(ctr+A([x,y,z]),.006+.002*(i%2),.009+.003*(i%2),glow('#c8f4ff',1.0),'#c8f4ff',4)
    torus((gx,gy,1.385),rs+.004,.009,'metal',BRASS,n=20); torus((gx,gy,1.365),rs+.002,.005,'metal',mul(BRASS,.8),n=20,tw=6)
    e=A([gx+rs+.012,gy-.004,1.38]); torus(tuple(e-A([0,0,.012])),.009,.003,'metal',BRASS,'Y',n=12,tw=5); chain(e-A([0,0,.02]),e-A([0,0,.045]),.003,'metal',BRASS); plate(tuple(e-A([0,0,.062])),star(5,.45),.02,.005,'metal',BRASS)
# ---------- things on the belt ----------
def build_gear(c):
    W(w_body(c)); f=c.fc
    # satchel on the left hip
    th=.82; p=Vector(f(th,.815,.04)); X=Matrix.Rotation(th,4,'Z'); L=lambda x,y,z:p+X@Vector((x,y,z))
    box=lambda sx,sy,sz,lo=-.85:(lambda d:Vector((max(-.8,min(.8,d.x*1.25))*sx,max(-.8,min(.8,d.y*1.25))*sy,max(lo,min(.82,d.z*1.25))*sz)))
    ell(p,1,'leather','#6b4428',20,box(.085,.04,.095),X)
    ell(L(0,-.008,.035),1,'leather','#8a5e38',20,box(.092,.046,.062,-.75),X); tube([L(-.07,-.047,-.008),L(0,-.052,-.016),L(.07,-.047,-.008)],.004,'leather',LEA2,5,6)
    tube([L(0,-.043,.075),L(0,-.047,.02),L(0,-.045,-.05)],.011,'leather','#7d5733',8,6,.35,up=tuple(X@Vector((0,-1,.01))))
    rectframe(L(0,-.05,-.005),.016,.014,.0042,'metal',BRASS,X)
    for sx in (-.045,.045): tube([L(sx,-.012,.06),L(sx,-.008,.09),L(sx,.022,.108)],.011,'leather',LEA2,8,3,.4,up=tuple(X@Vector((0,-1,.01))))
    for sx in (-.062,.062): ball(L(sx,-.036,.055),.006,'metal',BRASS,8)
    # flask with glowing blue liquid
    th=.36; b=Vector(f(th,.93,.02)); p=Vector(f(th,.80,.0))+Vector((sin(th),-cos(th),0))*.042; r=.036
    ell(p,r*.975,'crystal','#bfd9ea',16); ell(p,1,glow('#2a8cff',.9),'#2a8cff',16,lambda d:Vector((d.x*r,d.y*r,min(.22,d.z)*r))); ell(p,1,glow('#1458c8',.7),'#1458c8',16,lambda d:Vector((d.x*r*1.012,d.y*r*1.012,min(-.42,d.z)*r*1.012)))
    ell(p+Vector((-.012,-.028,.016)),(.007,.004,.01),glow('#eaf6ff',1.0),'#eaf6ff',8)
    tube([p+Vector((0,0,r*.9)),p+Vector((0,0,r+.022))],.012,'crystal','#c9dde8',10,3); torus(p+Vector((0,0,r+.02)),.013,.004,'crystal','#c9dde8',n=12,tw=5)
    tube([p+Vector((0,0,r+.018)),p+Vector((0,0,r+.04))],.0115,'wood','#9a7248',8,2)
    torus(p+Vector((0,0,r+.008)),.014,.0035,'leather',LEA2,n=12,tw=5); chain(p+Vector((0,-.012,r+.008)),b+Vector((0,-.004,-.02)),.0035,'leather',LEA2)
    # star pendant on a chain
    th=-.8; b=A(f(th,.915,.022)); n=A([sin(th),-cos(th),0]); q=A(f(th,.80,.012))+n*.012; X=Matrix.Rotation(th,4,'Z')
    tube([b,(b+q)/2+n*.004,q],.0042,'leather',LEA2,6,8); torus(tuple(q-A([0,0,.004])),.008,.0035,'metal',BRASS,rot=X@Matrix.Rotation(pi/2,4,'X'),n=12,tw=5)
    plate(tuple(q-A([0,0,.03])),star(5,.45),.03,.006,'metal',BRASS,X); ball(tuple(q-A([0,0,.03])+n*.008),.007,glow('#9fe2ff',1.0),'#9fe2ff',8)
    chain(q-A([0,0,.05]),q-A([0,0,.085]),.003,'metal',BRASS); gem(q-A([0,0,.1]),.011,.016,'metal',BRASS,4,X)
def aldemar():
    mats()
    c=C(); c.name='Aldemar'; c.w=1; c.R=.178; c.fx=.155; c.J=dict(hip=.74,spine=.88,chest=1.06,neck=1.25,head=1.44,knee=.38)
    g=(-.50,-.20); gz=1.04; rs=.028; ps=math.radians(20); wr=(g[0]+.09*cos(ps),g[1]+.09*sin(ps),gz-.005)
    c.arm={'R':[(-.19,.0,1.13),(-.37,.025,.99),wr],'L':[(.19,.0,1.13),(.375,.035,.985),(.43,-.07,.815)]}
    c.H=Vector((0,0,c.J['head'])); c.bz=.945; c.hz=1.2; c.top=(g[0],g[1],1.585)
    c.hs=[tuple(A(c.H)+A([0,0,c.R*k])) for k in (.5,1.2,1.8,2.2)]
    if ON('body'): build_body(c)
    build_mantle(c)
    if ON('legs'):
        for s in (1,-1): build_leg(c,s)
    if ON('arms'):
        build_arm(c,'R',.6); build_arm(c,'L',.8); hand_R(c,g,gz,rs); hand_L(c)
    if ON('head'): build_head(c); build_hair(c); build_beard(c)
    if ON('hat'): build_hat(c)
    if ON('staff'): build_staff(c,g,gz,rs)
    if ON('gear'): build_gear(c)
    return c
