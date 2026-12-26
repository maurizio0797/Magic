from figur import *
import os
# =================== MOOSBART  (Waldgnom-Zauberer) ===================
def U(v):
    v=np.array(v,float); return v/(np.linalg.norm(v)+1e-12)
def gs(x,s): return math.exp(-(x/s)**2)
def nz(x,y,z=0.): return .5+.25*(sin(x*1.7+2.1*sin(y*1.3+z))+sin(y*2.3+1.7*sin(x*.9+2*z)+1.3))
def M3(x,y,z):
    m=Matrix.Identity(4)
    for i,v in enumerate((x,y,z)):
        for j in range(3): m[j][i]=float(v[j])
    return m
def nargs(fn): return fn.__code__.co_argcount-len(fn.__defaults__ or ())
# ---------- materials ----------
def mk(n,rough,var=.25,vs=9,bump=.3,bs=60,stretch=(1,1,1),edge=.5,rv=.15,emit=0,det=5,dist=.004):
    if n in G.mats: return n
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
    q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=bs; q.inputs['Detail'].default_value=det; L.new(mp.outputs[0],q.inputs['Vector']); fine=q.outputs[0]
    c=N.new('ShaderNodeVertexColor'); c.layer_name='Col'
    g=N.new('ShaderNodeNewGeometry'); pt=mth('MULTIPLY',mth('SUBTRACT',g.outputs['Pointiness'],.5),7*edge)
    k=mth('ADD',mth('ADD',1-var/2,mth('MULTIPLY',mth('SUBTRACT',n1.outputs[0],.5),var*2.4)),mth('ADD',pt,mth('MULTIPLY',mth('SUBTRACT',fine,.5),var*1.2)))
    k=mth('MAXIMUM',mth('MINIMUM',k,1.7),.3)
    vm=N.new('ShaderNodeVectorMath'); vm.operation='SCALE'; L.new(c.outputs[0],vm.inputs[0]); L.new(k,vm.inputs['Scale']); L.new(vm.outputs[0],b.inputs['Base Color'])
    L.new(mth('ADD',rough-rv/2,mth('MULTIPLY',n1.outputs[0],rv),True),b.inputs['Roughness'])
    if bump:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist
        L.new(mth('ADD',fine,mth('MULTIPLY',n1.outputs[0],.8)),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    if emit:
        L.new(c.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    G.mats[n]=mt; return n
def mats():
    mk('rinde',.9,.5,11,1.0,38,(3.2,3.2,.42),.8)          # bark-wool robe
    mk('wolle',.92,.3,10,.8,95,(2,2,.8),.6)
    mk('moos',.96,.55,26,1.0,85,(1,1,1),.7,dist=.006)   # beard / hair moss                 # shawl collar
    mk('filz',.9,.22,7,.5,130,(1,1,1),.5)                   # hat felt
    mk('seil',.85,.3,16,.7,120,(1,1,1),.9)                  # rope
    mk('blatt',.6,.25,14,.3,60,(1,1,1),.5)                  # leaves
    mk('pilz',.42,.12,12,.12,80,(1,1,1),.3)                 # toadstools, nails
    mk('glow_saft',.15,0,5,0,10,(1,1,1),0,0,emit=.8)       # vertex-coloured glow
    for n in ('fein_lid',):
        if n not in G.mats: m=G.mats['skin'].copy(); m.name=n; G.mats[n]=m
# ---------- primitives ----------
def richt(o,weg=None,ziel=None):
    me=o.data; me.update(); s=0
    for p in me.polygons:
        d=(Vector(ziel)-p.center) if ziel is not None else (p.center-Vector(weg)); s+=p.normal.dot(d)*p.area
    if s<0: me.flip_normals()
    return o
def ring(pts):
    pts=np.array(list(pts)+[pts[0]],float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    s=CubicSpline(d/d[-1],pts,bc_type='periodic'); return lambda t:s(t%1)
def sym(half):
    """half: back ... front (x>=0), first and last on x=0 -> closed symmetric loop"""
    return ring(list(half)+[(-p[0],p[1],p[2]) for p in half[-2:0:-1]])
def rohr(f,r,mat,col,n=10,m=24,flat=1,up=(0,-1,.01),closed=False,ts=None,twist=0,ridge=0,lobes=3,caps=True):
    """tube; r(t) or r(t,a); col(t) or col(t,a); up vector or up(t) (thin axis for flat<1)"""
    if not callable(f): f=spline(f)
    ts=ts or [j/m for j in range(m+(0 if closed else 1))]; M=len(ts); V=[]; CC=[]
    r2=callable(r) and nargs(r)==2; c2=callable(col) and nargs(col)==2
    for t in ts:
        p=A(f(t)); e=1e-3
        T=(A(f((t+e)%1))-A(f((t-e)%1))) if closed else (A(f(min(1,t+e)))-A(f(max(0,t-e))))
        T=U(T); u=np.array(up(t) if callable(up) else up,float); S=U(np.cross(T,u)); N=np.cross(S,T)
        for i in range(n):
            a=2*pi*i/n; R=(r(t,a) if r2 else r(t)) if callable(r) else r; R=max(R,2e-4)*(1+ridge*cos(lobes*a+twist*t))
            V.append(tuple(p+S*cos(a)*R+N*sin(a)*R*flat)); CC.append(lin((col(t,a) if c2 else col(t)) if callable(col) else col))
    F=[(j*n+i,j*n+(i+1)%n,((j+1)%M)*n+(i+1)%n,((j+1)%M)*n+i) for j in range(M if closed else M-1) for i in range(n)]
    if not closed and caps: F+=[tuple(range(n))[::-1],tuple((M-1)*n+i for i in range(n))]
    return mesh(V,F,lambda i:CC[i],mat,None,True,0,True)
class Bt:
    """collects many small shapes into one mesh"""
    def __init__(s): s.V=[]; s.F=[]; s.C=[]
    def add(s,V,F,C):
        o=len(s.V); s.V+=[tuple(v) for v in V]; s.F+=[tuple(o+i for i in f) for f in F]; s.C+=[lin(q) for q in C]
    def ell(s,c,r,col,n=10,rot=None,fn=None):
        c=A(c,float) if False else np.array(c,float); r=np.array((r,r,r) if not hasattr(r,'__len__') else r,float); m=max(4,n//2)
        R=np.array(rot)[:3,:3] if rot is not None else np.eye(3); V=[]; C=[]
        for j in range(m+1):
            for i in range(n):
                a=2*pi*i/n; b=pi*j/m; d=np.array([sin(b)*sin(a),-sin(b)*cos(a),cos(b)])
                k=fn(d) if fn else 1.0
                V.append(c+R@(d*k*r)); C.append(col(d,k) if callable(col) else col)
        F=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(m) for i in range(n)]
        s.add(V,F,C)
    def tuft(s,p,r,c0,c1,n=9,rot=None,seed=0.):
        a,b,e=seed*7.1,seed*3.7,seed*5.3
        fn=lambda d:1+.17*sin(3.3*d[0]+a)*sin(2.9*d[2]+b)+.10*sin(5.3*d[1]+e)*sin(4.6*d[0]+b)
        s.ell(p,r,lambda d,k:mix(c0,c1,(k-.86)/.3+.25*d[2]),n,rot,fn)
    def leaf(s,p,n,d,sz,col,curl=.2,w=.4,dark=.65):
        p=np.array(p,float); n=U(n); d=np.array(d,float); d=U(d-n*(d@n)); x=np.cross(d,n)
        rim=[(0,0,0),(.6*w,.18,.03),(w,.45,.02),(.7*w,.75,-.4*curl),(0,1,-curl),(-.7*w,.75,-.4*curl),(-w,.45,.02),(-.6*w,.18,.03)]
        P=lambda a,b,e:p+sz*(x*a+d*b+n*e); k=len(rim)
        V=[P(*q) for q in rim]+[P(0,.5,.07-.15*curl),P(0,.5,-.02-.15*curl)]
        cl=lin(col); C=[tuple(q*(dark if i==0 else .9) for q in cl) for i in range(k)]+[tuple(min(1,q*1.2) for q in cl),tuple(q*.6 for q in cl)]
        s.add(V,[(k,i,(i+1)%k) for i in range(k)]+[(k+1,(i+1)%k,i) for i in range(k)],C)
    def sprig(s,p,d,L,r,c0,c1,bend=None):
        p=np.array(p,float); d=U(d); x=U(np.cross(d,[.31,.52,.8])); y=np.cross(d,x); b=np.array(bend,float) if bend is not None else np.zeros(3)
        m=p+d*L*.5+b*L*.12; t=p+d*L+b*L*.45; cs=[(cos(a),sin(a)) for a in (0,2.094,4.189)]
        V=[p+(x*ca+y*sa)*r for ca,sa in cs]+[m+(x*ca+y*sa)*r*.62 for ca,sa in cs]+[t]
        s.add(V,[(i,(i+1)%3,3+(i+1)%3,3+i) for i in range(3)]+[(3+i,3+(i+1)%3,6) for i in range(3)],[c0]*3+[mix(c0,c1,.5)]*3+[c1])
    def out(s,mat,smooth=True):
        o=None
        if s.V: C=s.C; o=mesh(s.V,s.F,lambda i:C[i],mat,None,smooth)
        s.__init__(); return o
MG=('#353f17','#414c1a','#4f5b1f','#5e6a25'); MT='#858e39'
def locke(pts,w,c0,c1,up,th=.45,n=8,m=10,B=None,ns=0,r=None,base=.6,peak=.3,sl=.022,mat='moos'):
    """grooved tapered lock; optional fine moss sprigs along it"""
    f=spline(pts); pr=curve([(0,base),(peak,1),(.75,.62),(1,.03)]); a0,a1=lin(c0),lin(c1)
    rohr(f,lambda t,a:w*pr(t)*(1+.17*cos(4*a)),mat,lambda t,a:tuple((x*(1-t)+y*t)*(.66+.44*(.5+.5*cos(4*a))) for x,y in zip(a0,a1)),n,m,th,up)
    if B is not None and ns:
        u=U(up)
        for i in range(ns):
            t=.06+.86*r.random(); p=A(f(t)); T=U(A(f(min(1,t+.02)))-A(f(max(0,t-.02)))); S=U(np.cross(T,u)); N=np.cross(S,T); e=r.random()*2-1; k=w*pr(t)
            q=p+S*e*k*.85+N*k*th*math.sqrt(max(.1,1-e*e*.7))*.7
            B.sprig(q,N*.75+T*(.5+.7*r.random())+S*e*.7,sl*(.7+.8*r.random()),.0045+.002*r.random(),mix(c0,c1,t*.6),MT,bend=T-N*.6)
def moosfleck(B,p,n,sz,r,sprigs=16,c0=MG[0],c1=MG[3],thin=.3):
    """flat irregular patch grown onto a surface (half sunk) with small tufts"""
    p=A(p); n=U(n); x=U(np.cross(n,[.2,.3,.93])); y=np.cross(n,x); ph=[r.random()*6 for _ in range(3)]
    lob=lambda a:1+.2*sin(2*a+ph[0])+.12*sin(3*a+ph[1])
    B.ell(p,(sz,sz*thin,sz),lambda d,k:mix(c0,c1,.5+.5*sin(7*d[0]+ph[2])*sin(6*d[2]+ph[0])),12,M3(x,n,np.cross(x,n)),lambda d:lob(math.atan2(d[2],d[0])))
    for i in range(sprigs):
        a=r.random()*6.283; k=r.random()**.6; rad=x*cos(a)-y*sin(a); q=p+rad*sz*k*lob(a)*.85+n*sz*thin*.6*(1-k*k*.7)
        B.sprig(q,n+rad*.5*k+A([0,0,-.15]),.007+.006*r.random(),.0062+.003*r.random(),mix(c0,c1,r.random()),mix(c1,MT,.6))
def cast(bvh,src,dst,off=0.):
    src=Vector(src); d=(Vector(dst)-src).normalized(); h=bvh.ray_cast(src,d)
    if h[0] is None: return None,None
    return np.array(h[0]-d*off),np.array(h[1])
# ---------- boots & legs ----------
def stiefel(c,s):
    L='L' if s>0 else 'R'; x0=c.fx*s; K=c.J['knee']
    W(lambda v:(lambda a:{'thigh.'+L:1-a,'shin.'+L:a})(ss(K+.05,K-.05,v[2])))
    tube([(x0*.75,0,c.J['hip']+.03),(x0*.95,.02,K),(x0,.045,.16)],lambda t:.095-.022*t,'cloth',lambda t:mix('#4b4630','#3a3424',t),12,10)
    W(lambda v:(lambda a:{'shin.'+L:1-a,'foot.'+L:a})(ss(.16,.08,v[2])))
    M0=G.M.copy(); G.M=Matrix.Translation((x0,.02,0))@Matrix.Rotation(s*.27,4,'Z'); Mi=G.M.inverted()
    c0='#a2733f'
    o=[ell((0,-.105,.068),(.09,.098,.062),'leather',c0,20),ell((0,-.02,.076),(.08,.11,.071),'leather',c0,20),ell((0,.062,.07),(.072,.068,.066),'leather',c0,18),
       tube([(0,.04,.07),(0,.036,.15),(0,.032,.2)],lambda t:.071+.004*t,'leather',c0,16,8),
       ell((0,-.15,.075),(.06,.05,.045),'leather',c0,14),
       tube([(-.076,.0,.105),(-.052,-.052,.133),(0,-.078,.146),(.052,-.052,.133),(.076,0,.105)],.0115,'leather',c0,8,10),
       tube([(-.084,-.07,.075),(-.06,-.085,.118),(0,-.092,.132),(.06,-.085,.118),(.084,-.07,.075)],.008,'leather',c0,8,10)]
    def col(v):
        l=Mi@v; k=ss(.02,.11,l.z); q=mix('#6a4526',c0,k); q=mix(q,'#bf9658',.55*gs(l.y+.13,.07)*ss(.05,.12,l.z)); return mix(q,'#7d5a30',.35*nz(l.x*40,l.y*40,l.z*30))
    b=fuse(o,.008,'leather',col,4,.3); bv=BVHTree.FromObject(b,bpy.context.evaluated_depsgraph_get()); Wd=lambda p:tuple(G.M@Vector(p))
    # sole with heel
    def sole(d):
        z=max(-1,min(1,d.z*3.5))*.017
        if z<0 and -.15<d.y<.5: z+=.011*sin(pi*(d.y+.15)/.65)**2
        return Vector((d.x*.099*(1-.10*d.y),d.y*.168,z))
    ell((0,-.04,.017),1,'leather',lambda u,v:mix('#3b2817','#22160c',ss(.35,.6,v)),30,sole)
    rohr(lambda t:A([.094*sin(2*pi*t)*(1+.10*cos(2*pi*t)),-.04-.161*cos(2*pi*t),.036]),.0055,'leather',lambda t:'#d9c08c' if sin(2*pi*t*46)>0 else '#5a3c20',5,92,closed=True,up=(0,0,1))
    # toe-cap seam + stitches + leaf ornament
    B=Bt(); P=[]
    for i in range(15):
        a=-1.4+2.8*i/14; p,n=cast(bv,Wd((sin(a)*.3,-.112,.05+cos(a)*.3)),Wd((0,-.105,.05)),.003)
        if p is not None: P.append(p)
        q,n=cast(bv,Wd((sin(a)*.3,-.094,.05+cos(a)*.3)),Wd((0,-.09,.05)),.0008)
        if q is not None:
            n=U(n); tg=U(np.cross(n,np.array(G.M.to_3x3()@Vector((0,1,0))))); B.ell(q,(.0068,.0027,.0019),'#dcc48e',5,M3(tg,np.cross(n,tg),n))
    G.M=Matrix()
    if len(P)>3: tube(P,.0052,'leather','#5c3d21',6,28)
    B.out('leather')
    def lf(u,v):
        x=(2*u-1)*.034*sin(pi*v)**.8*(1-.35*v); y=-.118-.075*v; k=1-(2*u-1)**2
        p,n=cast(bv,Mi.inverted()@Vector((x,y,.4)),Mi.inverted()@Vector((x,y,-.1)),(.0055*k**.5-.0015)*(sin(pi*v)**.5)-.001)
        return tuple(p) if p is not None else tuple(Mi.inverted()@Vector((x,y,.1)))
    richt(grid(lf,8,10,'leather',lambda u,v:mix('#d3b266','#8d6a32',ss(.25,.0,abs(2*u-1))*.8+.5*ss(.6,1,abs(2*u-1))+.3*(sin(v*26)>.6)),flip=True),weg=Mi.inverted()@Vector((0,-.1,.05)))
    # ankle wraps
    G.M=Mi.inverted()
    for i,(z,ph,cl) in enumerate(((.158,.5,'#8d8566'),(.181,2.6,'#7c7a5a'),(.204,4.4,'#959070'))):
        rohr(lambda t,z=z,ph=ph:A([.086*cos(2*pi*t),.036+.084*sin(2*pi*t),z+.006*sin(2*pi*t+ph)]),lambda t,a:.0175*(1+.06*sin(2*pi*t*5+a)),'cloth',lambda t,a,cl=cl:mix(cl,'#5f5c42',.5+.5*cos(a*2+1)),8,28,.55,up=lambda t:(cos(2*pi*t),sin(2*pi*t),0),closed=True)
    torus((0,.036,.224),.079,.0115,'cloth','#6f6a4c',n=24,tw=6)
    G.M=M0
# ---------- robe ----------
def kutte(c):
    J=c.J; rr=curve([(.20,.365),(.3,.36),(.45,.34),(.6,.287),(.68,.305),(.8,.325),(.9,.29),(.97,.2),(1.04,.1)])
    def f(th,z,off=0):
        k=rr(z); q=max(0,(.57-z)/.36)**1.2
        k*=1+.034*q*(sin(7*th+.4)+.45*sin(11*th+2*z)+.3*sin(5*th+9*z))
        k+=off; return (k*sin(th),-k*(.84+.05*q)*cos(th)-.018*gs(z-.72,.16),z)
    c.f=f
    gr=lambda th,z:(lambda s_:s_*abs(s_)**.4)(sin(26*th+1.7*sin(3*th+z*6)+.8*sin(z*17)))
    hem=lambda th:.014+.012*sin(5*th+1)+.010*sin(9*th)+.014*abs(sin(6.5*th-.4))**3
    z0=.246; zt=1.04
    def zf(th,v): return z0+(zt-z0)*v+hem(th)*(1-v)**3
    def S(u,v): th=2*pi*u; z=zf(th,v); return f(th,z,.0055*gr(th,z)+.004*sin(11*th+2.5*z)*ss(.9,.6,z))
    def col(u,v):
        th=2*pi*u; z=zf(th,v); g=gr(th,z); x,y=3*cos(th),3*sin(th)
        q=mix('#2b1e14','#6a4d33',.5+.5*g); q=mix(q,'#80603f',.5*ss(.4,1,g)*nz(x*5,z*9,y))
        mo=ss(.72,.78,nz(x*2.3,z*11+2,y*2.6))*ss(.46,.3,z)+ss(.30,.255,z)*.6*ss(.4,.5,nz(x*4,y*4)); q=mix(q,'#414c1a',min(1,mo)*.75)
        sh=ss(.88,.99,z)*ss(.68,.76,nz(x*2,y*2,z*8)); q=mix(q,'#4b5a1f',.6*sh)
        return q
    W(w_body(c)); grid(S,102,34,'rinde',col,True,flip=True)
    # hem lining + ceiling
    grid(lambda u,v:f(2*pi*u,zf(2*pi*u,0)+.07*v,.0055*gr(2*pi*u,zf(2*pi*u,0))*(1-v)-.02*v),102,2,'rinde',lambda u,v:mix('#2b1e14','#140d08',v),True,flip=False)
    richt(grid(lambda u,v:(lambda p:(p[0]*v,p[1]*v,p[2]))(f(2*pi*u,z0+.075,-.02)),40,2,'cloth','#120c08',True),ziel=(0,0,0))
    # moss patches grown onto the cloth + crisp lichen flakes
    B=Bt(); Bl=Bt(); r=random.Random(5); nrm=lambda th,z:U(A(f(th,z,.01))-A(f(th,z,0)))
    for i in range(14):
        th=2*pi*(i+.7*r.random())/14; z=zf(th,0)+.02+.07*r.random()**2; sz=.026+.02*r.random()
        if i%5==4: z=.38+.14*r.random(); th=(-1)**i*(1.0+1.6*r.random()); sz*=.8
        moosfleck(B,f(th,z,.0),nrm(th,z),sz,r)
    for i in range(9):
        th=2*pi*r.random(); z=.3+.26*r.random(); sz=.012+.011*r.random()
        if abs(th-pi)>2.6 and z>.42: th=pi+r.random()-.5
        moosfleck(Bl,f(th,z,.001),nrm(th,z),sz,r,0,'#66735a','#8b987a',.16)
    B.out('moos'); Bl.out('stone')
    return f
# ---------- belt ----------
def seil(f,r,col,m,tw,n=12,closed=False,ts=None,ridge=.24):
    cl=lin(col); return rohr(f,r,'seil',lambda t,a:tuple(q*(.55+.62*(.5+.5*cos(3*a+tw*t))**.7) for q in cl),n,m,closed=closed,twist=tw,ridge=ridge,up=(0,0,1),ts=ts)
def quaste(p,L,col,r=.02,rnd=None):
    p=A(p); rnd=rnd or random.Random(1)
    ell(tuple(p),(r*.75,r*.75,r*.8),'seil',col,10); torus(tuple(p-A([0,0,r*.6])),r*.7,r*.2,'seil',mul(col,.65),n=12,tw=5)
    for i in range(11):                      # frayed strands
        a=2*pi*i/11+rnd.random()*.4; k=.55+.5*rnd.random() if i<8 else .25; l=L*(.8+.35*rnd.random())
        e=p+A([cos(a)*r*1.25*k,-abs(sin(a))*r*.8*k-.003,-l]); m_=p+A([cos(a)*r*.75*k,-abs(sin(a))*r*.5*k-.002,-l*.45])
        rohr([tuple(p-A([0,0,r*.4])),tuple(m_),tuple(e)],lambda t:.0046*(1-.3*t),'seil',mul(col,.8+.35*rnd.random()),4,3,up=(0,-1,0))
def guertel(c):
    f=c.f; zb=.60; rope='#b59a66'; rnd=random.Random(2)
    W(w_body(c))
    seil(lambda t:A(f(2*pi*t,zb+.004*sin(4*pi*t),.021)),.0175,rope,160,2*pi/3*42,10,closed=True)
    p0=A(f(0,zb,.05))
    def kn(t): q=2*pi*t; return p0+A([.0165*(sin(q)+2*sin(2*q)),.014*sin(3*q)-.004,.0165*(cos(q)-2*cos(2*q))])
    seil(kn,.0135,rope,96,2*pi/3*24,9,closed=True)
    W({'hips':.6,'spine':.4})
    for s_,zl,dx in ((-1,.35,.27),(1,.28,.2)):          # both ends leave the knot itself and rest on the cloth
        def hf(t,s_=s_,zl=zl,dx=dx):
            z=p0[2]-.012+(zl-p0[2]+.012)*t; th=s_*(.012+dx*t**.85); return A(f(th,z,.0165+.03*(1-ss(0,.22,t))+.004*sin(pi*t)))
        seil(hf,.0125,rope,46,2*pi/3*18,9); quaste(hf(1)+A([0,-.004,-.012]),.06,'#bfa46e',.019,rnd)
def beutel(c,th,z,s,col='#73492a',seed=0):
    f=c.f; X=Matrix.Rotation(th,4,'Z'); p=Vector(f(th,z,.036*s)); se=lambda x,e:math.copysign(abs(x)**e,x)
    def body(d): return Vector((se(d.x,.55)*.062*s*(1-.12*d.z),se(d.y,.6)*.034*s*(1-.2*d.z),se(d.z,.6)*.058*s))
    ell(p,1,'leather',lambda u,v:mix(mul(col,1.15),mul(col,.6),ss(.3,1,v)),18,body,X)
    def flap(d):
        zmin=-.05-.42*(1-min(1,abs(se(d.x,.55)))**2.2) if d.y<.3 else .2
        return Vector((se(d.x,.55)*.066*s,se(d.y,.6)*.039*s-.002,max(zmin,se(d.z,.6))*.061*s+.002))
    ell(p,1,'leather',lambda u,v:mix(mul(col,.95),mul(col,.55),ss(.25,.75,v)),18,flap,X)
    # strap + buckle
    q=p+X@Vector((0,-.041*s,-.012*s))
    tube([tuple(p+X@Vector((0,-.035*s,.045*s))),tuple(p+X@Vector((0,-.043*s,.01*s))),tuple(p+X@Vector((0,-.04*s,-.04*s)))],.011*s,'leather',mul(col,.5),8,8,.35,up=tuple(X@Vector((0,-1,0))))
    torus(q,.014*s,.0042*s,'metal','#b08a45',rot=X@Matrix.Rotation(pi/2,4,'X'),n=14,tw=6,sx=1.15)
    tube([tuple(q+X@Vector((-.014*s,-.003*s,0))),tuple(q+X@Vector((.014*s,-.003*s,0)))],.0032*s,'metal','#c9a458',6,2)
    # belt loops
    for dx in (-.03,.03):
        rohr([tuple(p+X@Vector((dx*s,.01*s,.035*s))),tuple(Vector(f(th+dx*s/.3,.6-.03,.03))),tuple(Vector(f(th+dx*s/.3,.6,.045))),tuple(Vector(f(th+dx*s/.3,.6+.03,.022))),tuple(Vector(f(th+dx*s/.3,.6+.02,-.005)))],.011*s,'leather',mul(col,.7),8,12,.35,up=tuple(X@Vector((0,-1,0))))
def flasche(c,th,z,s,col,col2):
    f=c.f; p=A(f(th,z,.045*s)); r=.043*s; X=Matrix.Rotation(th,4,'Z'); a,b=lin(col),lin(col2)
    def cl(u,v):
        zz=cos(pi*v); k=ss(.40,.32,zz); hi=.5+.5*cos(2*pi*u-.9)
        q=mix(mul(col,.6),col,.3+.7*hi*ss(-1.2,.3,zz)); return mix(mul(col,.3),q,k)
    ell(tuple(p),r,'glow_saft',cl,20)
    B=Bt(); B.ell(p+np.array(X@Vector((-.5*r,-.62*r,.45*r))),(r*.2,r*.08,r*.3),'#ffffff',8,X@Matrix.Rotation(.5,4,'Y')); B.ell(p+np.array(X@Vector((.42*r,-.75*r,-.38*r))),(r*.1,r*.05,r*.1),'#ffffff',6,X); B.out(glow('#ffffff',1.0))
    tube([tuple(p+A([0,0,r*.85])),tuple(p+A([0,0,r*1.45]))],lambda t:r*(.36-.04*t),'gloss','#b9d6cf',10,3)
    torus(tuple(p+A([0,0,r*1.45])),r*.36,r*.1,'gloss','#cfe6df',n=12,tw=6)
    tube([tuple(p+A([0,0,r*1.4])),tuple(p+A([0,0,r*1.82]))],lambda t:r*(.3+.05*t),'wood','#b08a58',9,3)
    seil(lambda t:p+A([r*.42*cos(2*pi*t),r*.42*sin(2*pi*t),r*1.12]),r*.11,'#b59a66',24,2*pi/3*9,6,closed=True)
    top=A(f(th,.6,.03))
    seil([tuple(p+A([0,0,r*1.15])+np.array(X@Vector((0,.3*r,0)))),tuple((p+top)/2+np.array(X@Vector((0,.012,0)))),tuple(top+A([0,0,.01]))],r*.1,'#b59a66',12,2*pi/3*6,6)
# ---------- arms ----------
def aermel(c,s):
    sg=1 if s=='L' else -1; S,E,w=[A(q) for q in c.arm[s]]; end=E+(w-E)*(.86 if s=='L' else .78)
    S0=S+A([-sg*.09,0,.0]); f=spline([tuple(S0),tuple(S),tuple(E),tuple(end)])
    rr=curve([(0,.105),(.3,.112),(.6,.098),(.82,.102),(1,.118)])
    def rad(t,a):
        k=rr(t)*(1+.032*sin(9*a+2*sin(7*t))*ss(1.0,.85,t)+.045*sin(34*t)*gs(t-.62,.16)+.025*sin(19*t+a)*ss(1.0,.85,t))
        return k*(1+.30*t*t*(.5-.5*sin(a))**2)
    def col(t,a):
        g=sin(9*a+2*sin(7*t)); q=mix('#2e2016','#6a4d33',.5+.5*g)
        mo=ss(.72,.78,nz(a*2.2,t*9+sg,3*sin(a)))*(.4+.6*ss(0,1,sin(a)))*ss(.15,.4,t); return mix(q,'#4b5a1f',.7*mo)
    W(w_arm(c,s)); rohr(f,rad,'rinde',col,32,30,up=(0,0,1),caps=False)
    # folded cuff: thick band, rounded lip, dark inside
    th=.017; bc=lambda t,a:mix('#3a291b','#7a5a3c',.5+.5*sin(9*a))
    rohr(lambda t:f(.8+.2*t),lambda t,a:rad(.8+.2*t,a)+th*ss(0,.16,t)-.003,'rinde',bc,32,6,up=(0,0,1),caps=False)
    T=U(A(f(1))-A(f(.99))); up=A([0,0,1.]); Sx=U(np.cross(T,up)); N=np.cross(Sx,T); e1=A(f(1.0))
    def mouth(u,v):
        a=2*pi*u; R0=rad(1,a)-.003
        if v<.4: ph=pi*v/.4; R=R0+th*(.5+.5*cos(ph)); x=th*.62*sin(ph)
        else: q=(v-.4)/.6; R=R0*(1-.7*q); x=-.09*q**1.3
        return tuple(e1+Sx*cos(a)*R+N*sin(a)*R+T*x)
    richt(grid(mouth,32,10,'rinde',lambda u,v:mix(bc(0,2*pi*u),'#0f0a07',ss(.36,.6,v)),True),ziel=e1+T*.5)
    B=Bt(); r=random.Random(3+sg)
    for i in range(3):
        t=.3+.45*r.random(); a=pi/2+(-1+2*r.random())*.8; p=A(f(t)); T2=U(A(f(t+.01))-A(f(t-.01))); S2=U(np.cross(T2,up)); N2=np.cross(S2,T2); n_=S2*cos(a)+N2*sin(a)
        moosfleck(B,p+n_*rad(t,a),n_,.022+.014*r.random(),r,11)
    B.out('moos')
# ---------- hands ----------
def fingerform(lens,r,joints=None):
    cum=np.r_[0,np.cumsum(lens)]/sum(lens)
    def rad(t):
        k=(1-.17*t)*(1+.11*sum(gs(t-q,.075) for q in cum[1:-1])+.05*gs(t,.1))
        if t>.88: k*=math.sqrt(max(.03,1-((t-.88)/.12)**2))
        return r*k
    col=lambda t,a=0:0
    return cum,rad
FTS=[i/13*.86 for i in range(13)]+[.89,.92,.95,.975,.992,1]
def nagel(tip,v,dors,r,L):
    v=U(v); dors=U(dors-v*(dors@v)); sd=np.cross(v,dors)
    ell(tuple(tip-v*L*.46+dors*r*.62),(r*.62,L*.36,r*.26),'pilz','#f2d2c2',10,rot=M3(sd,v,dors))
def finger(base,d,pn,lens,curls,r,skin,n=10):
    base=np.array(base,float); d=U(d); pn=U(pn-d*(pn@d)); pts=[base]; ang=0
    for L,cu in zip(lens,curls):
        ang+=cu; v=d*cos(ang)+pn*sin(ang); pts.append(pts[-1]+v*L)
    cum,rad=fingerform(lens,r); f=spline([tuple(p) for p in pts])
    cl=lambda t:mix(skin,'#e0806a',.22*sum(gs(t-q,.06) for q in cum[1:-1])+.3*ss(.8,1,t))
    rohr(f,rad,'skin',cl,n,ts=FTS,up=tuple(pn),flat=.93)
    nagel(pts[-1],v,-(pn*cos(ang)-d*sin(ang)),r*.84,lens[-1])
def hand_offen(c,s,k=1.):
    sg=1 if s=='L' else -1; E,w=A(c.arm[s][1]),A(c.arm[s][2]); skin=c.skin; dw=U(w-E)
    W(lambda v:(lambda q:{'hand.'+s:q,'forearm.'+s:1-q})(ss(-.035,.015,float((A(v)-w)@dw))))
    d=U(dw*.5+A([0,-.12,-1.])*.5); sd=A([-sg*.15,-1,0.]); sd=U(sd-d*(sd@d)); pn=A([-sg,0,0.]); pn=U(pn-d*(pn@d)-sd*(pn@sd))
    P=lambda a,b,e:w+k*(d*a+sd*b+pn*e); X=M3(sd,d,pn)
    o=[ell(tuple(P(.052,0,0)),(.043*k,.052*k,.021*k),'skin',skin,18,rot=X),ell(tuple(P(.035,.028,.012)),(.024*k,.034*k,.02*k),'skin',skin,14,rot=X),
       ell(tuple(P(.092,-.002,-.002)),(.044*k,.017*k,.018*k),'skin',skin,14,rot=X),tube([tuple(w-dw*.03),tuple(P(.0,0,0)),tuple(P(.04,0,0))],lambda t:(.040-.004*t)*k,'skin',skin,12,6,.78,up=tuple(pn)),
       tube([tuple(E+(w-E)*.3),tuple(E+(w-E)*.7),tuple(w)],lambda t:.047-.007*t,'skin',skin,12,6)]
    for i,b in enumerate((.034,.0115,-.0115,-.033)): o.append(ell(tuple(P(.098-.004*abs(i-1.2),b,-.006)),(.0135*k,.014*k,.012*k),'skin',skin,10,rot=X))
    fuse(o,.0052*k,'skin',lambda v:mix(skin,'#de8a70',.25*nz(v.x*90,v.y*90,v.z*60)),3,.4)
    LN=((.034,.022,.019),(.038,.025,.020),(.035,.023,.019),(.028,.018,.016)); CU=((.3,.46,.3),(.36,.52,.33),(.42,.56,.36),(.5,.62,.38)); SP=(.05,.012,-.02,-.06)
    for i,b in enumerate((.034,.0115,-.0115,-.033)):
        dd=U(d+sd*SP[i]); finger(P(.094-.004*abs(i-1.2),b,-.003),dd,pn,[q*k for q in LN[i]],CU[i],(.0118 if i<3 else .0105)*k,skin)
    td=U(d*.82+sd*.5+pn*.22); finger(P(.03,.036,.012),td,U(pn-sd*.35+d*.2),[.03*k,.026*k],(.1,.32),.0142*k,skin)
def hand_griff(c,g,gz,k=1.):
    """right fist round the vertical staff at g; index on top"""
    skin=c.skin; gx,gy=g; w=A(c.arm['R'][2]); E=A(c.arm['R'][1]); dw=U(w-E); rs=.0355; rf=.0136*k; rho=rs+rf+.001
    W(lambda v:(lambda q:{'hand.R':q,'forearm.R':1-q})(ss(-.035,.015,float((A(v)-w)@dw))))
    D=lambda ph:A([cos(ph),sin(ph),0.]); Q=lambda ph,r_,z:A([gx,gy,z])+D(ph)*r_
    pc=math.radians(152); o=[ell(tuple(Q(pc,.058*k,gz)),(.047*k,.025*k,.063*k),'skin',skin,18,rot=Matrix.Rotation(pc-pi/2,4,'Z')),
       ell(tuple(Q(math.radians(104),.06*k,gz+.022*k)),(.03*k,.03*k,.036*k),'skin',skin,14),ell(tuple(Q(math.radians(118),.062*k,gz-.03*k)),(.028*k,.026*k,.03*k),'skin',skin,14),
       tube([tuple(w-dw*.05),tuple(w),tuple(Q(math.radians(128),.062*k,gz))],lambda t:(.041-.003*t)*k,'skin',skin,12,6,.9,up=(0,0,1)),
       tube([tuple(E+(w-E)*.3),tuple(E+(w-E)*.7),tuple(w)],lambda t:.047-.006*t,'skin',skin,12,6)]
    ZI=[gz+(1.5-i)*.0295*k for i in range(4)]; p0=math.radians(196)
    for z in ZI: o.append(ell(tuple(Q(p0,rho+.004,z)),(.0165*k,.0165*k,.0145*k),'skin',skin,10))
    fuse(o,.0052*k,'skin',lambda v:mix(skin,'#de8a70',.25*nz(v.x*90,v.y*90,v.z*60)),3,.4)
    for i,z in enumerate(ZI):
        Ln=(.9,1.0,.94,.78)[i]*.088*k; lens=[Ln*.42,Ln*.31,Ln*.27]; cum,rad=fingerform(lens,rf*(1 if i<3 else .9)); dph=Ln/rho
        def f(t,z=z,dph=dph,cum=cum): return Q(p0+dph*t,rho+.0035*sum(gs(t-q,.09) for q in cum[1:-1])-.002*t,z-.004*k*t*(i-1.5)*.3)
        rohr(f,rad,'skin',lambda t,cum=cum:mix(skin,'#e0806a',.25*sum(gs(t-q,.06) for q in cum[1:-1])+.3*ss(.8,1,t)),10,ts=FTS,up=(0,0,1))
        pe=p0+dph; nagel(f(1),A([-sin(pe),cos(pe),0]),D(pe),rf*.84,lens[-1])
    # thumb: wraps the other way, lies over the index finger
    t0=math.radians(100); lens=[.034*k,.028*k]; cum,rad=fingerform(lens,.0148*k); dph=-sum(lens)/(rho+.004)
    def ft(t): return Q(t0+dph*t,rho+.006-.004*t,gz+(.052+.024*t)*k)
    rohr(ft,rad,'skin',lambda t:mix(skin,'#e0806a',.25*gs(t-cum[1],.06)+.3*ss(.8,1,t)),10,ts=FTS,up=(0,0,1))
    pe=t0+dph; nagel(ft(1),A([sin(pe),-cos(pe),.25]),D(pe),.0125*k,lens[-1])
# ---------- shawl collar ----------
def kragen(c):
    W(w_cape(c))
    L=[([(0,.245,.905),(.2,.215,.94),(.335,.03,.957),(.275,-.165,.875),(.14,-.27,.77),(0,-.315,.69)],.047,'#5d442e'),
       ([(0,.205,.96),(.17,.18,.985),(.272,.03,.99),(.222,-.14,.915),(.11,-.235,.82),(0,-.285,.75)],.043,'#69503a'),
       ([(0,.165,1.005),(.14,.14,1.02),(.208,.03,1.022),(.17,-.115,.96),(.09,-.2,.875),(0,-.24,.81)],.038,'#5d442e')]
    for i,(h,r,cl) in enumerate(L):
        f=sym(h); a=lin(cl)
        rohr(f,lambda t,a_:r*(1+.07*sin(2*pi*t*9+i)+.05*sin(2*pi*t*23)),'wolle',lambda t,a_:tuple(q*(.62+.5*(.5+.5*sin(a_-.4)))*(1+.18*sin(2*pi*t*31+3*a_)) for q in a),10,66,.62,up=lambda t:U(A(f(t))-A([0,0,f(t)[2]-.3])),closed=True)
    # hood bundle at the back
    fo=lambda d:cos(d.x*10+2*sin(d.z*2))*(.25+.75*max(0,-d.z))
    def hood(d):
        lo=max(0,-d.z); return Vector((d.x*.185*(1-.45*lo**1.6),d.y*.078*(1+.22*fo(d))*(1-.3*lo**2)+.02*lo,d.z*.12*(1+.75*lo)))
    richt(grid(lambda u,v:tuple(Vector((0,.262,.875))+hood(Vector((sin(pi*v)*sin(2*pi*u),-sin(pi*v)*cos(2*pi*u),cos(pi*v))))),32,14,'wolle',lambda u,v:mix('#3a2a1c','#6d533b',.5+.5*fo(Vector((sin(pi*v)*sin(2*pi*u),0,cos(pi*v))))),True),weg=(0,.262,.85))
    rohr(sym([(0,.33,.975),(.13,.3,.97),(.185,.25,.94),(.14,.2,.93),(0,.19,.935)]),.02,'wolle','#69503a',8,40,closed=True,up=(0,0,1))
# ---------- head & face ----------
def kopf(c):
    W('head'); R=c.R; H=c.H; skin=c.skin; EX,EZ=.355,.06
    def fn(d):
        low=max(0,-d.z); k=1-.07*low**1.7; y=d.y*(1-.1*low**2)
        if d.y<0: y-=.04*low*max(0,1-abs(d.x)*1.8)
        return Vector((d.x*k*.88*R,y*.93*R,d.z*1.0*R))
    hv=lambda x,y,z:H+Vector((x*R,y*R,z*R))
    o=[ell(H,1,'skin',skin,48,fn),
       ell(hv(0,-1.07,-.12),(.2*R,.19*R,.17*R),'skin',skin,16),tube([hv(0,-.88,.14),hv(0,-.97,.0),hv(0,-1.02,-.1)],lambda t:(.062+.05*t)*R,'skin',skin,8,8),
       ell(hv(0,-.88,-.38),(.27*R,.14*R,.13*R),'skin',skin,14),ell(hv(0,-.8,-.62),(.32*R,.2*R,.2*R),'skin',skin,14),
       tube([(0,.02,c.J['neck']-.08),(0,.015,c.J['head']-.45*R)],lambda t:.42*R,'skin',skin,14,5)]
    for s in (1,-1):
        o+=[ell(hv(s*.16,-.99,-.2),(.1*R,.095*R,.08*R),'skin',skin,10),ell(hv(s*.43,-.66,-.2),(.27*R,.22*R,.21*R),'skin',skin,16),
            tube([hv(s*.1,-.9,.26),hv(s*.36,-.86,.31),hv(s*.63,-.66,.22)],lambda t:.075*R,'skin',skin,8,8)]
    def col(v):
        p=(v-H)/R; b=0
        if p.y<-.3:
            b=sum(gs(math.hypot((p.x-s*.47)/.2,(p.z+.2)/.15),1) for s in (1,-1))*.8+gs(math.hypot(p.x/.17,(p.z+.13)/.14),1)*(.8 if p.y<-.95 else .3)
            b-=.5*sum(gs(math.hypot((p.x-s*EX)/.2,(p.z-EZ)/.17),1) for s in (1,-1))
        q=mix(skin,'#de6a55',max(0,min(1,b))); return mix(q,'#b97a5c',max(0,-b)*.8) if b<0 else q
    h=fuse(o,.0085,'skin',col,4,.27)
    for v in h.data.vertices:          # eye sockets, nostrils
        p=(v.co-H)/R
        if p.y<-.3:
            for s in (1,-1):
                v.co.y+=.075*R*gs(math.hypot((p.x-s*EX)/.24,(p.z-EZ)/.2),1)
                q=gs(math.hypot((p.x-s*.1)/.05,(p.z+.29)/.03),1); v.co.y+=.03*R*q; v.co.z+=.012*R*q
    h.data.update(); c.bvh=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get())
    # eyes: ball in socket, iris/pupil painted on the ball, two lids, lash line, catchlights
    r=.049; A_=math.radians(64)
    for s in (1,-1):
        ps=on(c,s*EX,EZ); ce=Vector((ps[0],ps[1]+r*.42,ps[2])); gx=-s*.045
        Xe=Matrix.Rotation(gx,4,'Z')@Matrix.Rotation(pi/2,4,'X')
        def ec(u,v):
            a=v*180
            if a<13: return '#07050a'
            if a<31: k=(a-13)/18; q=mix('#a86a2a','#4e2a12',k**1.2); return mix(q,'#c58a3c',.5*gs(k-.3,.25)*(.5+.5*cos(2*pi*u*9)))
            if a<34: return '#24120a'
            return mix('#f6f1ea','#c9b9b0',ss(40,85,a))
        ell(ce,r,'gloss',ec,30,rot=Xe)
        B=Bt(); dd=lambda az,el,k=1.:np.array(ce)+r*k*np.array([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
        B.ell(dd(-.30+gx,.33,1.0),(r*.16,r*.05,r*.19),'#ffffff',8,Matrix.Rotation(-.3,4,'Z')); B.ell(dd(.26+gx,-.24,1.0),(r*.07,r*.03,r*.07),'#ffffff',6); B.out(glow('#ffffff',1.0))
        eu=lambda az:math.radians(35)*max(0,cos(pi/2*az/A_))**.75-math.radians(3)*s*az/A_-.02
        el_=lambda az:-math.radians(33)*max(0,cos(pi/2*az/A_))**.8-math.radians(3)*s*az/A_-.02
        Am=math.radians(84); k=1.075
        up=grid(lambda u,v:tuple(dd(-Am+2*Am*u,eu(-Am+2*Am*u)+(math.radians(86)-eu(-Am+2*Am*u))*v,k)),20,5,'fein_lid',lambda u,v:mix('#c98a70',skin,ss(0,.5,v)),flip=True); richt(up,weg=ce)
        lo=grid(lambda u,v:tuple(dd(-Am+2*Am*u,el_(-Am+2*Am*u)+(-math.radians(86)-el_(-Am+2*Am*u))*v,k)),20,5,'fein_lid',lambda u,v:mix('#d99a82',skin,ss(0,.5,v)),flip=True); richt(lo,weg=ce)
        tube([tuple(dd(-A_*1.12+2.24*A_*i/16,eu(-A_*1.12+2.24*A_*i/16),k*.995)) for i in range(17)],lambda t:.0042*(.45+.8*sin(pi*t)),'fein_lid','#3a2114',6,16)
        tube([tuple(dd(-A_*1.1+2.2*A_*i/16,el_(-A_*1.1+2.2*A_*i/16),k*.99)) for i in range(17)],lambda t:.003*(.4+.7*sin(pi*t)),'fein_lid','#c07f68',5,14)
    # mouth: gentle smile + lower lip
    tube([on(c,x,-.49+.05*(abs(x)/.16)**1.6,.012) for x in (-.16,-.08,0,.08,.16)],lambda t:.0045*(.4+.8*sin(pi*t)),'fein_lid','#7a3328',6,12)
    p=on(c,0,-.535,.0); ell(p,(.105*R,.05*R,.04*R),'fein_lid',lambda u,v:mix('#d2776a','#b9584e',v),14)
    # ears: rim, bowl, lobe
    for s in (1,-1):
        X=Matrix.Rotation(-s*.8,4,'Z')@Matrix.Rotation(s*.16,4,'Y')
        def ear(d):
            r2=min(1,d.y*d.y+d.z*d.z); th=.3
            x=th*math.sqrt(max(0,1-r2**3))*(1-1.75*(1-r2)**1.4) if d.x*s>0 else -th*1.3*math.sqrt(max(0,1-r2))
            zz=d.z*(1.0+.16*max(0,d.z)); yy=d.y*(1-.25*max(0,-d.z))
            return Vector((s*x*.26*R,yy*.25*R,zz*.38*R))
        ell(hv(s*.96,-.04,.08),1,'skin',lambda u,v,s=s:mix(skin,'#cf6d58',.55*ss(.85,.2,abs(cos(pi*v)))*(1 if (sin(2*pi*u)*s>0) else .3)+.3*ss(.5,.0,v)),26,ear,X)
def brauen(c):
    W('head'); r=random.Random(4); R=c.R; B=Bt()
    for s in (1,-1):
        for i in range(8):
            t=i/7; x=.11+.52*t; z=.37+.08*sin(pi*t**.8)-.06*t; d=U((s*(.45+.75*t),-.3,.6-.85*t))
            p1=A(on(c,s*x,z,.04)); locke([tuple(p1-d*R*.07+A([0,.008,0])),tuple(p1+d*R*.05+A([0,-.01,0])),tuple(p1+d*R*(.2+.06*r.random()))],(.05+.014*r.random())*R,MG[r.randrange(3)],MG[3],(0,-1,.25),.7,6,6,B,3,r,.8,.4,.016)
    B.out('moos')
def schnurrbart(c):
    W('head'); R=c.R; H=A(c.H); r=random.Random(9); B=Bt()
    for s in (1,-1):
        for i in range(7):
            k=i/6; z0=-.335-.035*k; w=(.115-.03*k+.02*r.random())*R
            pts=[(s*.01,-.98,z0+.02),(s*(.16+.03*k),-1.07-.03*(1-k),z0-.035-.03*k),(s*(.36+.05*k),-1.02,z0-.11-.07*k),(s*(.52+.1*k),-.9,z0-.13-.12*k+.02),(s*(.6+.14*k),-.8,z0-.09-.15*k+.05*(1-k))]
            locke([tuple(H+R*A(p)) for p in pts],w,MG[1+r.randrange(3)],mix(MG[3],MT,.6),(0,-1,.3),.62,8,10,B,4,r,.55,.35,.016)
    B.out('moos')
# ---------- beard ----------
def pilz(B,Bs,p,n,s,cap='#c53a2a'):
    p=np.array(p,float); n=U(n); X=Vector((0,0,1)).rotation_difference(Vector(n)).to_matrix().to_4x4()
    tube([tuple(p-n*.4*s),tuple(p+n*.35*s),tuple(p+n*.9*s)],lambda t:s*(.26-.07*t),'pilz','#efe4cc',7,3)
    q=p+n*.85*s; B.ell(q,(s*.8,s*.8,s*.62),lambda d,k:mix(mul(cap,.75),cap,ss(0,.6,d[2])),12,X,lambda d:1 if d[2]>-.05 else .55)
    for i in range(6):
        a=i*2.4+s*90; e=.35+.5*((i*7)%5)/5; d=np.array(X@Vector((sin(a)*sin(e),-cos(a)*sin(e),cos(e)))); Bs.ell(q+d*s*.74,(s*.13,s*.13,s*.07),'#fff4e2',5,Vector((0,0,1)).rotation_difference(Vector(d)).to_matrix().to_4x4())
def blume(B,p,n,s,col,mid='#e39a1e',k=5):
    p=np.array(p,float); n=U(n); X=Vector((0,-1,0)).rotation_difference(Vector(n)).to_matrix().to_4x4()
    for i in range(k):
        a=2*pi*i/k; B.ell(p+np.array(X@Vector((sin(a)*s*.58,-.03*s,cos(a)*s*.58))),(s*.34,s*.11,s*.46),col,6,X@Matrix.Rotation(-a,4,'Y'))
    B.ell(p+n*s*.14,s*.27,mid,6)
def farn(B,p,d,n,L,col,k=10,droop=.35):
    p=np.array(p,float); d=U(d); n=U(n); sd=U(np.cross(d,n)); pts=[]
    for i in range(k+1):
        t=i/k; pts.append(p+L*(d*t+A([0,0,-droop*t*t*.5])+n*.12*sin(pi*t)))
    tube([tuple(q) for q in pts],lambda t:.0045*(1-.6*t),'blatt',mul(col,.7),5,k)
    for i in range(1,k+1):
        t=i/k; T=U(pts[i]-pts[i-1]); sz=L*.42*(1-t)**.8*(1 if i>1 else .75)+.012
        for s in (1,-1): B.leaf(pts[i]-T*L*.05,n+T*.2,sd*s+T*.55,sz,mix(col,'#7fa53c',.4*t),.25,.3)
    B.leaf(pts[-1],n,T,L*.16+.01,mix(col,'#7fa53c',.4),.2,.4)
def bart(c):
    R=c.R; H=A(c.H); r=random.Random(21); zt,zb=1.05,.685; c.bz=zb
    yc=curve([(0,-.14),(.22,-.225),(.5,-.272),(.78,-.30),(1,-.318)]); wx=curve([(0,.15),(.2,.232),(.42,.245),(.7,.165),(.9,.07),(1,.018)]); wy=curve([(0,.075),(.25,.098),(.5,.09),(.8,.06),(1,.018)])
    def Bp(u,v,off=0.):
        vv=min(1,max(0,v)); a=u*1.72; p=A([wx(vv)*sin(a),yc(vv)-wy(vv)*cos(a),zt-(zt-zb)*v]); n=U(A([sin(a)/max(wx(vv),.03),-cos(a)/max(wy(vv),.03),-.25*vv/.1])); return p+n*off,n
    W(w_beard(c)); c.Bp=Bp; B=Bt()
    richt(grid(lambda u,v:tuple(Bp((2*u-1)*1.83,.01+.985*v**1.0)[0]),30,14,'moos',lambda u,v:mix('#232d12','#2f3a16',nz(u*30,v*22)),True),weg=(0,-.25,.9))
    # long grooved locks from cheeks and lip, swirling in and converging to the point; upper rows lie over lower ones
    for v0,N,um,ly in ((.74,5,.5,0),(.56,9,.78,1),(.38,12,.92,2),(.2,14,1.0,3),(.03,15,1.0,4)):
        for i in range(N):
            u0=((-1+2*(i+.5)/N)+.05*(r.random()-.5))*um; au=abs(u0); sg=math.copysign(1,u0)
            v1=max(v0+.22,min(1.1,1.07-.4*au**1.4+.06*r.random())); u1=u0*(.16+.12*r.random()); sw=-sg*(.16+.12*r.random())*(.25+au) if r.random()<.75 else sg*.08
            pts=[]
            for q in (0,.2,.4,.6,.8,1):
                u=u0+(u1-u0)*q**1.25+sw*sin(pi*q**.8); v=v0+(v1-v0)*q; off=.004+(.012+.007*ly)*sin(pi*min(1,q*1.25))**.6+.006*q
                p,n=Bp(u,min(v,1),off)
                if v>1: p=p+A([0,-.01*(v-1)/.1,-(v-1)*(zt-zb)*.6])
                pts.append(tuple(p))
            cb=mul(MG[r.randrange(4)],.82+.34*r.random())
            locke(pts,(.025+.010*r.random())*(1-.2*au),cb,mix(MG[3],MT,.3+.5*r.random()),tuple(Bp(u0,min(1,(v0+v1)/2))[1]),.56,8,10,B,6,r)
    for s in (1,-1):                                  # loose side wisps for a shaggy outline
        for i in range(7):
            v0=.1+.1*i+.04*r.random(); pts=[]
            for q in (0,.35,.7,1):
                p,n=Bp(s*(1.0+.06*q),v0+.2*q,.004+.03*q**1.3); pts.append(tuple(p+A([s*.025*q*q,0,-.02*q*q])))
            locke(pts,.02+.008*r.random(),MG[r.randrange(4)],MT,tuple(Bp(s*1.0,v0)[1]),.5,6,6,B,4,r)
    B.out('moos')
    # cheek line and sideburns: short locks growing out of the face into the beard
    W('head'); B=Bt()
    for s in (1,-1):
        for i in range(15):
            t=i/14; x,z=[curve([(0,a),(.3,b),(.5,c_),(.7,d_),(.85,e_),(1,f_)])(t) for a,b,c_,d_,e_,f_ in ((.8,.8,.79,.7,.5,.24),(.4,.1,-.18,-.4,-.55,-.62))]
            p0=A(on(c,s*x,z,-.004)); o_=A([s*(.5+.5*(1-t)),-.75,0]); L=.075+.03*r.random()
            pts=[tuple(p0),tuple(p0+o_*.022+A([0,0,-L*.4])),tuple(p0+o_*.03+A([s*.006,0,-L*.8])),tuple(p0+o_*.024+A([s*.012*(r.random()-.3),0,-L*1.15]))]
            locke(pts,.021+.008*r.random(),MG[r.randrange(4)],mix(MG[3],MT,.5),tuple(o_),.55,6,7,B,4,r,.8,.35,.018)
    B.out('moos')
    # ferns, toadstools, flowers
    W(w_beard(c)); B=Bt(); Bs=Bt(); Bf=Bt()
    for u,v,dx,L in ((-1.0,.42,-1.2,.15),(-.96,.6,-.9,.16),(-.75,.78,-.6,.13),(1.0,.44,1.2,.15),(.95,.62,.9,.16),(.78,.78,.6,.13),(-.72,.25,-1.4,.11),(.75,.27,1.4,.11)):
        p,n=Bp(u,v,.02); farn(B,p,(dx,-.3,-1+.3*abs(dx)),n+A([0,-.3,.2]),L,'#3f5f24' if r.random()<.6 else '#4f7028')
    B.out('blatt')
    for u,v,s_ in ((-.62,.20,.03),(.66,.26,.032),(-.42,.46,.03),(.36,.63,.029),(.12,.33,.022),(-.86,.5,.024)):
        p,n=Bp(u,v,.036); pilz(B,Bs,p,n+A([0,0,.9]),s_)
    B.out('pilz'); Bs.out('pilz')
    for u,v,s_,cl in ((-.36,.23,.021,'#f0c020'),(.42,.44,.021,'#f0c020'),(-.62,.60,.019,'#f0c020'),(-.16,.80,.02,'#f0c020'),(.72,.5,.014,'#f4ecd6'),(-.15,.52,.013,'#f4ecd6'),(.22,.12,.013,'#f4ecd6'),(.55,.82,.013,'#f4ecd6'),(-.8,.33,.013,'#f4ecd6')):
        p,n=Bp(u,v,.055); blume(Bf,p,n+A([0,0,.2]),s_,cl,'#e39a1e' if cl=='#f0c020' else '#e8c84a')
    Bf.out('pilz')
# ---------- hair (back and sides) ----------
def haar(c):
    W('head'); R=c.R; H=A(c.H); r=random.Random(31); B=Bt()
    ell(tuple(H+A([0,.13*R,-.06*R])),(.9*R,.9*R,.98*R),'moos','#28321a',20)
    for ly in (0,1):                    # two layers of locks hanging from under the brim to the collar, ears stay free
        N=15 if ly==0 else 16
        for i in range(N):
            a=pi+(-1+2*(i+.5*ly+.3*r.random())/N)*1.33; o_=A([sin(a),-cos(a),0]); z0=(.34 if ly else .1)-.12*r.random(); L=(.62+.3*r.random())*(1-.2*abs(a-pi)/1.33)*(.75 if ly else 1)
            k=1.0+.05*ly; sw=.12*(r.random()-.5)
            pts=[H+R*(o_*.86+A([0,.12,z0])),H+R*(o_*(k+.02)+A([sw*.4,.12,z0-L*.35])),H+R*(o_*(k+.03+.05*r.random())+A([sw,.14,z0-L*.7])),H+R*(o_*(k-.04+.1*r.random())+A([sw*1.3,.15,z0-L]))]
            locke([tuple(p) for p in pts],.03+.012*r.random(),mul(MG[r.randrange(4)],.85+.3*r.random()),mix(MG[3],MT,.4),tuple(o_),.5,8,8,B,5,r)
    B.out('moos')
# ---------- hat ----------
def hut(c):
    R=c.R; dz=.022; O=A([.012,.015,1.287+dz]); Mh=np.array(Matrix.Rotation(.17,3,'Y')@Matrix.Rotation(-.25,3,'X'))
    SP=[(.012,.015,1.287),(.04,.02,1.40),(.10,.025,1.50),(.20,.03,1.567),(.31,.025,1.557),(.392,.01,1.47),(.418,-.005,1.36),(.388,-.02,1.268),(.333,-.03,1.238),(.296,-.035,1.272),(.316,-.04,1.31),(.345,-.04,1.296)]
    SP=[(x,y,z+dz) for x,y,z in SP]; sp=spline(SP); rad=curve([(0,.188),(.08,.172),(.2,.148),(.36,.118),(.5,.094),(.64,.07),(.78,.046),(.9,.028),(1,.007)])
    c.hs=[tuple(float(q) for q in sp(t)) for t in (0,.45,.75,1)]
    K=[A(sp(i/40)) for i in range(41)]
    def wh(v):
        p=A(v); k=int(np.argmin([np.linalg.norm(p-q) for q in K]))/40
        if k<.2: return {'head':1}
        a=ss(.25,.5,k); b=ss(.62,.88,k); return {'head':1-a,'hat1':a*(1-b),'hat2':a*b}
    # leaf-shaped holes: (angle, position along the cone, half width, half length)
    HO=[(-.55,.15,.17,.05),(.38,.215,.16,.052),(-.22,.315,.19,.045),(.72,.37,.22,.04),(.12,.44,.24,.036),(-1.0,.25,.16,.048),(1.35,.19,.15,.048),(2.6,.2,.16,.05),(-2.3,.31,.18,.045),(3.5,.4,.22,.04),(-1.5,.42,.22,.036)]
    def dent(a,v):
        m=0
        for a0,v0,la,lv in HO:
            q=(v-v0)/lv
            if abs(q)<1:
                w=la*(1-q*q)**.8*(1+.3*q); da=abs((a-a0+pi)%(2*pi)-pi); m=max(m,ss(1.0,.55,da/max(w,1e-4)))
        return m
    rib=lambda a,v:cos(9*a+2.5*v+.6*sin(3*a))
    def cone(a,v,off=0.,dn=True):
        p=A(sp(v)); q=U(A(sp(min(1,v+.004)))-A(sp(max(0,v-.004)))); X=U(np.cross([0,1,0],q)); Y=np.cross(q,X)
        k=rad(v)*(1+.035*rib(a,v)*min(1,v*8)+.03*sin(v*46+2*sin(a))*ss(.2,.4,v)*(1-v))+off
        if dn: k-=.013*dent(a,v)
        return p+X*k*sin(a)-Y*k*cos(a)
    def ccol(u,v):
        a=2*pi*u; s_=rib(a,v); q=mix('#38441c','#66722a',.5+.5*s_); q=mix(q,'#a0a048',.8*ss(.86,1,s_)*min(1,v*10))
        q=mix(q,'#2c3618',.5*ss(.25,.0,v)); q=mix(q,'#788236',.35*ss(.55,1,v)); return mix(q,'#0d1208',dent(a,v))
    W(wh); grid(lambda u,v:tuple(cone(2*pi*u,v)),68,70,'filz',ccol,True,flip=False)
    for a0,v0,la,lv in HO:        # raised rims of the leaf holes
        def rim(t,a0=a0,v0=v0,la=la,lv=lv):
            q=.97*cos(2*pi*t); w=la*(1-q*q)**.8*(1+.3*q); return cone(a0+w*(1 if sin(2*pi*t)>=0 else -1),v0+q*lv,.0015,False)
        rohr(rim,.0055,'filz','#7d8a40',5,22,closed=True,up=lambda t,a0=a0,v0=v0:U(cone(a0,v0,.1,False)-cone(a0,v0,0,False)))
    # brim: floppy, veined, nibbled edge
    W('head'); e=lambda a:.05*sin(3*a+1)+.03*sin(7*a)-.055*max(0,sin(4.5*a+2))**10-.04*max(0,sin(6.5*a+.3))**14
    def br(u,v):
        a=2*pi*u; k=.16+(.375*(1+e(a))-.16)*v; zz=-.045*v-.075*v*v*(.35+.65*sin(a)**2)+.028*v*sin(3*a+.5)+.014*v*v*sin(5*a+2)
        return tuple(O+Mh@A([k*sin(a),-k*cos(a),zz]))
    vein=lambda a:max(0,cos(8*a))**24
    grid(br,80,8,'filz',lambda u,v:mix(mix('#3c481e','#64702a',.3+.5*v+.2*sin(20*pi*u+7*v)),'#9a9e4a',.75*vein(pi*u*2)*ss(.05,.25,v)),True,solid=.014)
    for i in range(16):
        a=2*pi*i/16; rohr(lambda t,a=a:A(br(a/2/pi,.12+.86*t))+Mh@A([0,0,.002]),lambda t:.0062*(1-.6*t),'filz','#a3a650',5,8,up=(0,0,1))
        for s_ in (1,-1): rohr(lambda t,a=a,s_=s_:A(br((a+s_*.16*t)/2/pi,.5+.42*t))+Mh@A([0,0,.001]),lambda t:.004*(1-.5*t),'filz','#939a48',4,3,up=(0,0,1))
    rohr(lambda t:A(br(t,1.0))-Mh@A([0,0,.007]),.0085,'filz','#4e5f28',6,88,closed=True,up=(0,0,1))
    # braided rope band
    W('head'); vb=.058
    for i in range(3):
        def bf(t,i=i): ph=2*pi*15*t+2*pi*i/3; return cone(2*pi*t,vb+.021*sin(ph),.011+.009*sin(2*ph+pi/2),False)
        rohr(bf,.0165,'seil',lambda t,a,i=i:mix('#7d6240','#a5895c',.5+.5*cos(3*a+60*t)),7,96,closed=True,up=(0,0,1),ridge=.1,twist=2*pi/3*80)
    c.conep=cone; c.brimp=br
# ---------- staff ----------
def stab(c,g,gz):
    W('hand.R'); gx,gy=g; zt=1.225; r=random.Random(17); hm=lambda z:1-gs(z-gz,.11)
    C1=('#a88f66','#917652','#b39a70')
    def strand(i):
        def f(t):
            z=.03+(zt-.03)*t; a=2*pi*i/3+2*pi*4.3*t+.5*sin(5*t+i); k=.0178+.009*sin(z*8+i*2.1)**2*hm(z)*ss(.05,.2,z)
            return A([gx+k*cos(a)+.006*sin(z*6)*hm(z)*ss(0,.3,z),gy+k*sin(a),z])
        return f
    for i in range(3):
        rohr(strand(i),lambda t,a,i=i:.0165*(1+.10*sin(21*t+2*i)*hm(.03+1.195*t))*(1+.05*cos(4*a)),'wood',lambda t,a,i=i:mix(mix(C1[i],'#6f573a',.5+.5*sin(31*t+i)),'#5c4630',.5+.5*cos(4*a)),7,94,up=(1,0,0))
    # root knob at the bottom
    fuse([ell((gx,gy,.045),(.036,.036,.04),'wood',C1[0],14),ell((gx+.03,gy-.01,.03),(.03,.026,.025),'wood',C1[0],12),ell((gx-.028,gy+.012,.028),(.026,.028,.023),'wood',C1[0],12),ell((gx-.005,gy-.03,.026),(.024,.026,.021),'wood',C1[0],12)],.007,'wood',lambda v:mix('#6f573a',C1[0],ss(.0,.06,v.z)),3,.6)
    def curl(t): a=-2.2-5.6*t; k=.040*(1-.68*t); return A([gx+.062+k*cos(a),gy-.012-.01*t,.058+k*sin(a)])
    rohr(curl,lambda t:.0135*(1-.6*t),'wood',lambda t:mix(C1[1],C1[2],t),8,30,up=(0,1,0))
    tube([(gx+.01,gy-.005,.1),(gx+.03,gy-.01,.075),tuple(curl(0))],.0135,'wood',C1[1],8,6)
    # head: tendrils opening into a heart-shaped loop round the crystal
    e=[strand(i)(1) for i in range(3)]; P=lambda x,z,y=0.:(gx+x,gy+y,z)
    TA=[tuple(e[0]),P(.03,1.27,-.005),P(.082,1.33,-.012),P(.112,1.41,-.016),(P(.098,1.49,-.012)),P(.045,1.553,-.004),P(-.04,1.578,.006),P(-.108,1.552,.012),P(-.13,1.492,.012),P(-.105,1.445,.008),P(-.066,1.452,.004),P(-.058,1.49,.0),P(-.082,1.503,-.004)]
    TB=[tuple(e[1]),P(-.03,1.262,.01),P(-.086,1.30,.016),P(-.14,1.36,.016),P(-.157,1.42,.01),P(-.128,1.458,.0),P(-.096,1.433,-.006),P(-.11,1.403,-.008),P(-.132,1.412,-.008)]
    TC=[tuple(e[2]),P(.02,1.262,-.012),P(.012,1.31,-.02),P(-.02,1.337,-.024),P(-.046,1.32,-.022),P(-.04,1.295,-.018),P(-.022,1.298,-.016)]
    TD=[P(.07,1.315,-.01),P(.105,1.345,-.03),P(.135,1.39,-.035),P(.132,1.43,-.028),P(.112,1.44,-.02)]
    ell((gx,gy,zt+.005),(.04,.04,.036),'wood',C1[1],12)
    for pts,r0,r1,m in ((TA,.028,.0035,60),(TB,.026,.0035,40),(TC,.021,.003,28),(TD,.015,.003,16)):
        rohr(pts,lambda t,a,r0=r0,r1=r1:(r1+(r0-r1)*(1-t)**.7)*(1+.06*sin(40*t)*(1-t))*(1+.05*cos(4*a+30*t)),'wood',lambda t,a:mix(mix(C1[0],C1[1],.5+.5*sin(26*t)),'#5c4630',.5+.5*cos(4*a+30*t)),8,m,up=(0,1,0))
    top=P(-.012,1.425); c.top=top
    B=Bt(); B.ell(top,(.034,.031,.05),lambda d,k:mul('#4df088',.5+.75*(.5+.5*sin(d[0]*9+d[2]*7))*(.6+.4*(d[2]>0))+.3*max(0,-d[1])),8,None,lambda d:1+.12*d[2]*(1 if d[2]<0 else -.6)); B.out('glow_saft',False)
    B=Bt(); B.ell(A(top)+A([-.012,-.027,.018]),(.006,.004,.012),'#ffffff',6); B.out(glow('#ffffff',1.0))
    B=Bt()
    for x,z,y,s_ in ((-.07,1.50,-.03,.007),(.06,1.47,-.04,.006),(-.11,1.37,-.02,.0055),(.03,1.36,-.04,.006),(.09,1.56,-.01,.005),(-.16,1.47,.0,.005),(-.05,1.30,-.03,.005),(.05,1.2,-.03,.0045),(-.06,1.12,-.02,.0045)): B.ell(P(x,z,y),s_,'#b8ff9a',6)
    B.out(glow('#b8ff9a',1.0))
    # fresh leaves, shoots, thin vine
    B=Bt()
    def spross(p,d,L,sz):
        p=A(p); d=U(d); q=p+d*L+A([0,0,L*.3]); tube([tuple(p),tuple(p+d*L*.6+A([0,0,L*.08])),tuple(q)],lambda t:.0045*(1-.4*t),'blatt','#6f9434',5,4)
        for s_ in (1,-1): B.leaf(q,(0,-1,.3),d*.4+A([s_*.8*abs(d[2])+s_*.4,0,.8-.2*s_]),sz*1.45,'#739f36' if s_>0 else '#56892c',.3,.3)
    fa,fb=spline(TA),spline(TB)
    for t,d in ((.22,(1,-.3,.2)),(.38,(1,-.2,.5)),(.5,(.3,-.4,1)),(.66,(-.6,-.3,.8)),(1,(-.5,-.5,.6))): spross(fa(t),d,.028,.036)
    for t,d in ((.3,(-1,-.3,.1)),(.55,(-1,-.2,.5)),(1,(-.4,-.6,.7))): spross(fb(t),d,.026,.034)
    spross(TD[-1],(-.3,-.3,1),.02,.034)
    for z,a in ((.26,2.6),(.42,-.5),(.57,3.4),(.93,-2.7),(1.04,-.3),(1.15,2.9),(.14,-1.6)):
        spross((gx+.026*cos(a),gy+.026*sin(a),z),(cos(a),sin(a)*.5-.35,.5),.032,.038)
    B.out('blatt')
    for z0,z1 in ((.09,.63),(.87,1.24)):
        rohr(lambda t,z0=z0,z1=z1:(lambda z:A([gx+.037*cos(-17*z+1),gy+.037*sin(-17*z+1),z]))(z0+(z1-z0)*t),lambda t:.0048*(.5+.5*sin(pi*t)**.3),'blatt',lambda t:mix('#4f7a2a','#7a9a36',.5+.5*sin(30*t)),5,56,up=(1,0,0))
# =================== figure ===================
def moosbart():
    c=C(); c.name='Moosbart'; c.w=1.5; c.R=.235; c.fx=.185; c.skin='#e9ae8a'
    c.J=dict(hip=.46,spine=.62,chest=.78,neck=.95,head=1.16,knee=.26)
    g=(-.50,-.215); gz=.752
    c.arm={'R':[(-.265,.0,.89),(-.435,.03,.77),(-.512,-.112,gz)],'L':[(.265,.0,.89),(.428,.01,.745),(.472,-.07,.61)]}
    c.H=Vector((0,0,c.J['head'])); c.hz=c.J['neck']; c.bz=.685; c.top=(g[0]-.012,g[1],1.425); c.hs=[(0,0,1.29)]*4
    mats(); T=os.environ.get('MB'); T=set(T.split(',')) if T else None; on_=lambda n:T is None or n in T
    if on_('beine'):
        for s in (1,-1): stiefel(c,s)
    kutte(c)
    if on_('guertel'):
        guertel(c); W({'hips':.6,'spine':.4})
        beutel(c,.98,.515,1.0); beutel(c,-1.22,.52,.92,'#6a4226'); flasche(c,.45,.455,1.0,'#ff8a10','#ff8a10'); flasche(c,-.66,.455,.95,'#10b8a8','#10b8a8')
    if on_('arme'):
        for s in 'RL': aermel(c,s)
        hand_griff(c,g,gz,1.0); hand_offen(c,'L',1.0)
    if on_('kragen'): kragen(c)
    if on_('kopf'): kopf(c); brauen(c); schnurrbart(c); bart(c); haar(c)
    if on_('hut'): hut(c)
    if on_('stab'): stab(c,g,gz)
    return c
