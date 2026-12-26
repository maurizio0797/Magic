"""Baukasten fuer die Bewohner: Rumpf, Beine, Arme, Haende, Kopf, Haare, Kleidung.
Einheit Meter, Blick nach -Y, Hoehe Z. Jede Figur stellt sich daraus eigene Masse zusammen (leute.py)."""
from netz import *
A=np.array
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def W(n): G.node=n
class C: pass
def V(*a): return np.array(a,float)
def U(v): v=np.array(v,float); return v/(np.linalg.norm(v)+1e-12)
def gs(x,s): return math.exp(-(x/s)**2)
def sp(x,e): return math.copysign(abs(x)**e,x)
def M3(x,y,z):
    m=Matrix.Identity(4)
    for i,v in enumerate((x,y,z)):
        for j in range(3): m[j][i]=float(v[j])
    return m
def zu(d,von=(0,0,1)): return Vector(von).rotation_difference(Vector(U(d))).to_matrix().to_4x4()
def nargs(fn): return fn.__code__.co_argcount-len(fn.__defaults__ or ())
def noise(x,y,z=0.): return .5+.25*(sin(x*1.7+2.1*sin(y*1.3+z))+sin(y*2.3+1.7*sin(x*.9+2*z)+1.3))
def ring(pts):
    pts=np.array(list(pts)+[pts[0]],float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    s=CubicSpline(d/d[-1],pts,bc_type='periodic'); return lambda t:s(t%1)
def sym(half): return ring(list(half)+[(-p[0],p[1],p[2]) for p in half[-2:0:-1]])
def rohr(f,r,mat,col,n=10,m=24,flat=1,up=(0,-1,.01),closed=False,ts=None,twist=0,ridge=0,lobes=3,caps=True):
    """Schlauch: r(t) oder r(t,a), col(t) oder col(t,a)"""
    if not callable(f): f=spline(f)
    ts=ts or [j/m for j in range(m+(0 if closed else 1))]; M=len(ts); P=[]; CC=[]
    r2=callable(r) and nargs(r)==2; c2=callable(col) and nargs(col)==2
    for t in ts:
        p=A(f(t)); e=1e-3
        T=(A(f((t+e)%1))-A(f((t-e)%1))) if closed else (A(f(min(1,t+e)))-A(f(max(0,t-e))))
        T=U(T); u=np.array(up(t) if callable(up) else up,float); S=U(np.cross(T,u)); N=np.cross(S,T)
        for i in range(n):
            a=2*pi*i/n; R=(r(t,a) if r2 else r(t)) if callable(r) else r; R=max(R,2e-4)*(1+ridge*cos(lobes*a+twist*t))
            P.append(tuple(p+S*cos(a)*R+N*sin(a)*R*flat)); CC.append(lin((col(t,a) if c2 else col(t)) if callable(col) else col))
    F=[(j*n+i,j*n+(i+1)%n,((j+1)%M)*n+(i+1)%n,((j+1)%M)*n+i) for j in range(M if closed else M-1) for i in range(n)]
    if not closed and caps: F+=[tuple(range(n))[::-1],tuple((M-1)*n+i for i in range(n))]
    return mesh(P,F,lambda i:CC[i],mat,None,True,0,True)
def richt(o,weg):
    me=o.data; me.update(); s=sum(p.normal.dot(p.center-Vector(weg))*p.area for p in me.polygons)
    if s<0: me.flip_normals()
    return o
def locke(pts,w,c0,c1=None,up=(0,-1,.01),th=.5,n=8,m=10,base=.6,peak=.3,mat='hair',ril=4):
    """gerillte, spitz zulaufende Haarstraehne"""
    f=spline(pts); pr=curve([(0,base),(peak,1),(.75,.62),(1,.04)]); a0,a1=lin(c0),lin(c1 or c0)
    return rohr(f,lambda t,a:w*pr(t)*(1+.15*cos(ril*a)),mat,lambda t,a:tuple((x*(1-t)+y*t)*(.66+.44*(.5+.5*cos(ril*a))) for x,y in zip(a0,a1)),n,m,th,up)
class Bt:
    """sammelt viele kleine Formen in einem Netz"""
    def __init__(s): s.V=[]; s.F=[]; s.C=[]
    def add(s,P,F,K): o=len(s.V); s.V+=[tuple(v) for v in P]; s.F+=[tuple(o+i for i in f) for f in F]; s.C+=[lin(q) for q in K]
    def ell(s,c,r,col,n=10,rot=None):
        c=np.array(c,float); r=np.array((r,r,r) if not hasattr(r,'__len__') else r,float); m=max(4,n//2); R=np.array(rot)[:3,:3] if rot is not None else np.eye(3); P=[]; K=[]
        for j in range(m+1):
            for i in range(n): a=2*pi*i/n; b=pi*j/m; d=A([sin(b)*sin(a),-sin(b)*cos(a),cos(b)]); P.append(c+R@(d*r)); K.append(col(d) if callable(col) else col)
        s.add(P,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(m) for i in range(n)],K)
    def blatt(s,p,n,d,sz,col,curl=.2,w=.4):
        p=np.array(p,float); n=U(n); d=np.array(d,float); d=U(d-n*(d@n)); x=np.cross(d,n)
        rim=[(0,0,0),(.6*w,.18,.03),(w,.45,.02),(.7*w,.75,-.4*curl),(0,1,-curl),(-.7*w,.75,-.4*curl),(-w,.45,.02),(-.6*w,.18,.03)]; P=lambda a,b,e:p+sz*(x*a+d*b+n*e); k=len(rim); cl=lin(col)
        s.add([P(*q) for q in rim]+[P(0,.5,.07-.15*curl),P(0,.5,-.02-.15*curl)],[(k,i,(i+1)%k) for i in range(k)]+[(k+1,(i+1)%k,i) for i in range(k)],[tuple(q*(.65 if i==0 else .9) for q in cl) for i in range(k)]+[tuple(min(1,q*1.2) for q in cl),tuple(q*.6 for q in cl)])
    def out(s,mat,smooth=True):
        o=None
        if s.V: K=s.C; o=mesh(s.V,s.F,lambda i:K[i],mat,None,smooth)
        s.__init__(); return o
def stoffe():
    def cp(src,name,bump=None,rough=None):
        m=G.mats[src].copy(); m.name=name; G.mats[name]=m
        for n in m.node_tree.nodes:
            if n.type=='BUMP' and bump is not None: n.inputs['Strength'].default_value=bump
    cp('skin','fein_lid',.05); cp('skin','fein_lippe',.05); cp('metal','messing',.05); cp('metal','eisen',.8); cp('moss','wolle',.7); cp('cloth','leinen',.3)
# =================== Masse ===================
def masse(c,h,R,hip,sh,**k):
    """h = Koerperhoehe ohne Hut"""
    c.h=h; c.R=R; c.sh=sh; c.w=k.get('dick',1.); c.vor=k.get('vor',0.); hz=h-R*1.02
    neck=k.get('neck',hz-R*1.12); sz=k.get('sz',neck-.035*h/1.7)
    c.J=dict(hip=hip,spine=hip+(sz-hip)*.28,chest=hip+(sz-hip)*.60,neck=neck,head=hz,knee=k.get('knie',hip*.53)); c.sz=sz
    c.H=Vector((0,-c.vor,hz)); c.fx=k.get('fx',.10*h/1.7); c.ua=k.get('ua',.166*h); c.fa=k.get('fa',.148*h); c.hk=k.get('hand',1.); c.skin='#e5ad88'; c.arm={}; c.hs=None; c.bz=hz-R*2; c.hz=hz-R*3; c.items={}; c.arbeit=None; c.vb={}; c.fluegel=None; c.ohr=None; c.lidw=52.
def form(c,brust,taille,huefte,hals=None,bauch=0,bb=.12,busen=0):
    """brust/taille/huefte: (halbe Breite, Tiefe vorn, Tiefe hinten) -> Oberflaeche F(theta,z,abstand)"""
    J=c.J; hz=J['hip']; tz=J['spine']+.25*(J['chest']-J['spine']); bz=J['chest']+.35*(c.sz-J['chest']); sz=c.sz; nr=hals or .46*c.R; c.nr=nr; nz=J['neck']
    f=lambda i:curve([(hz-.5,huefte[i]),(hz,huefte[i]),(tz,taille[i]),(bz,brust[i]),(sz-.02,(c.sh*.98 if i==0 else brust[i]*.80)),(sz+.45*(nz-sz)+.012,(c.sh*.66 if i==0 else brust[i]*.62)),(nz+.01,nr*1.12),(nz+.04,nr)])
    wx,df,db=f(0),f(1),f(2); zb=tz-.02; cy=curve([(0,0),(tz,0),(sz,.004-.15*c.vor),(nz,.012-.55*c.vor),(nz+.2,.012-.8*c.vor)]); c.wx=wx; c.tz=tz; c.cy=cy; c.bz_=bz
    def F(th,z,off=0,k=1):
        s,q=sin(th),cos(th); e=.86; x=(wx(z)*k+off)*sp(s,e); d=(df(z) if q>0 else db(z))*k+off; y=cy(z)-d*sp(q,e)
        if q>0: y-=bauch*gs(z-zb,bb)*q*gs(x,wx(z)*1.1)+busen*gs(z-bz-.0,.055)*sum(gs(x-m*brust[0]*.47,brust[0]*.40) for m in (1,-1))
        return (x,y,z)
    c.F=F; return F
# =================== Gewichte ===================
def w_rumpf(c,bein=.75):
    J=c.J
    def f(v):
        x,y,z=v[0],v[1],v[2]
        if z<J['hip']:
            a=ss(J['hip'],J['hip']-.30*J['hip'],z)*bein; b=.03+.07*ss(-.02,.12,y); L=ss(-b,b,x); return {'hips':1-a,'thigh.L':a*L,'thigh.R':a*(1-L)}
        a=ss(J['hip'],J['spine'],z); b=ss(J['spine'],J['chest'],z); n=ss(c.sz+.6*(J['neck']-c.sz),J['neck']+.03,z); k=.45*ss(c.sh*.8,c.sh*1.15,abs(x))*ss(c.sz-.16,c.sz-.04,z); d={'hips':1-a,'spine':a*(1-b),'chest':a*b*(1-n)*(1-k),'neck':a*b*n}
        d['upper_arm.'+('L' if x>0 else 'R')]=a*b*(1-n)*k; return d
    return f
def w_arm(c,s):
    S,E,Wr=[A(q) for q in c.arm[s]]
    def f(v):
        v=A((v[0],v[1],v[2])); u=U(E-S); f2=U(Wr-E); b=U(u+f2); k=ss(-.045,.045,float((v-E)@b)); ch=ss(.02,-.09,float((v-S)@u))*.6
        return {'forearm.'+s:k,'upper_arm.'+s:(1-k)*(1-ch),'chest':(1-k)*ch}
    return f
def w_bein(c):
    J=c.J
    def f(v):
        x,y,z=v[0],v[1],v[2]; L=ss(-.025,.025,x); a=ss(J['hip']+.03,J['hip']-.11,z); k=ss(J['knee']+.045,J['knee']-.045,z); t=ss(c.kn*1.5,c.kn*.7,z); d={'hips':1-a}
        for s,w in (('L',L),('R',1-L)): d['thigh.'+s]=a*(1-k)*w; d['shin.'+s]=a*k*(1-t)*w; d['foot.'+s]=a*k*t*w
        return d
    return f
def w_haar(c):
    def f(v): z0=c.J['head']-.25*c.R; k=ss(z0,c.hz,v[2]); b=ss(.4,1,k); return {'head':1-k,'hair1':k*(1-b),'hair2':k*b}
    return f
def w_bart(c):
    def f(v): z0=c.J['head']-.75*c.R; k=(z0-v[2])/(z0-c.bz+1e-6); a=ss(0,.35,k); b=ss(.4,.9,k); return {'head':1-a,'beard1':a*(1-b),'beard2':a*b}
    return f
# =================== Beine ===================
def hose(c,col,r=(.088,.062,.05),mat='cloth',bis=.12,flicken=None):
    J=c.J; W(w_bein(c)); x=c.fx; F=c.F; hz=J['hip']; q=c.w; o=[ell((0,c.cy(hz),hz+.0),(c.wx(hz)*.94,abs(F(0,hz)[1])*.9,.085*q),'cloth',col,20)]
    for s in (1,-1): o.append(tube([(s*x*.72,.004,hz+.01),(s*x*.92,-.004,(hz+J['knee'])/2),(s*x,-.012,J['knee']),*([(s*x,.006,J['knee']*.6)] if bis<J['knee']*.5 else []),(s*x,.012,bis)],lambda t:(r[0]+(r[1]-r[0])*min(1,t*2)+(r[2]-r[1])*max(0,t*2-1))*q*(1+.03*sin(30*t)),mat,col,14,24)); o.append(ell((s*x*.6,0,hz-.03),(.07*q,.075*q,.07*q),'cloth',col,12))
    fuse(o,.011,mat,lambda v:mul(col,.72+.36*ss(.08,hz,v.z)+.12*(noise(v.x*30,v.z*22,v.y*20)-.5)),6,.4)
def stiefel(c,s,col,top=.28,k=1.,sohle='#1d140e',stulpe=None,riemen=None,metall='#b98a3a',spitz=0.):
    """weicher Lederstiefel, leicht nach aussen gedreht"""
    L='L' if s>0 else 'R'; c.kn=.095*k; W(lambda v:(lambda a:{'shin.'+L:1-a,'foot.'+L:a})(ss(c.kn*1.6,c.kn*.8,v[2]))); M0=G.M.copy(); G.M=M0@Matrix.Translation((s*c.fx,.01,0))@Matrix.Rotation(s*.2,4,'Z')
    r=.05*k; o=[ell((0,-.092*k,.044*k),(.05*k,.078*k,.036*k),'leather',col,18),ell((0,-.02*k,.062*k),(.046*k,.085*k,.052*k),'leather',col,18),ell((0,.034*k,.06*k),(.043*k,.045*k,.055*k),'leather',col,16),
       tube([(0,.028*k,.06*k),(0,.018*k,.13*k),(0,.008,max(top*.6,.15*k)),(0,.002,max(top,.18*k))],lambda t:r*(1+.32*t**1.5+.035*sin(26*t)*(1-t)),'leather',col,16,16)]
    if spitz: o.append(tube([(0,-.13*k,.045*k),(0,-.20*k,.055*k),(0,-.235*k,.10*k),(0,-.215*k,.135*k)],lambda t:.036*k*(1-.78*t),'leather',col,10,10))
    fuse(o,.0085*max(k,.9),'leather',lambda v:mul(col,.55+.55*ss(.0,.2*k,v.z)+.25*(noise(v.x*60,v.y*60,v.z*50)-.5)),4,.45)
    pr=lambda a:(sin(a)*(.056 if cos(a)>0 else .048)*k,(-.05-.122*cos(a) if cos(a)>0 else -.05-.128*cos(a))*k)
    n=26; P=[(*pr(2*pi*i/n),z) for z in (0,.018*k) for i in range(n)]; mesh(P,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],sohle,'leather',None,False)
    if stulpe: grid(lambda u,v:(lambda q:(q*sin(2*pi*u),.004-q*cos(2*pi*u),top-.055*k+.065*k*v+.006*sin(6*pi*u)))(r*(1.42+.18*sin(pi*v)+.06*v)),22,4,'leather',lambda u,v:mul(stulpe,.8+.3*v),True,solid=.008,flip=True)
    for z in riemen or ():
        rr=r*(1.12+.3*(z/top)**1.5); torus((0,.012*k*(1-z/top)+.004,z),rr,.0085*k,'leather',mul(col,.55),n=20,tw=6); plate((0,-rr*1.02,z),[(-1,-1),(1,-1),(1,1),(-1,1)],.014*k,.004,'messing',metall)
    G.M=M0
def fuss(c,s,skin,k=1.,nagel='#cbb99a'):
    """nackter Fuss mit Zehen (Kobold, Troll, Fee)"""
    L='L' if s>0 else 'R'; c.kn=.08*k; W(lambda v:(lambda a:{'shin.'+L:1-a,'foot.'+L:a})(ss(c.kn*1.6,c.kn*.8,v[2]))); M0=G.M.copy(); G.M=M0@Matrix.Translation((s*c.fx,.01,0))@Matrix.Rotation(s*.2,4,'Z'); J=c.J
    o=[ell((0,-.05*k,.038*k),(.05*k,.09*k,.036*k),'skin',skin,16),ell((0,.03*k,.04*k),(.038*k,.042*k,.04*k),'skin',skin,14),tube([(0,.02*k,.05*k),(0,.012*k,.12*k),(0,-.005,J['knee']*.72)],lambda t:(.036+.012*t)*k,'skin',skin,12,8)]; Z=[(-s*.034,-.135,.022),(-s*.006,-.147,.017),(s*.019,-.137,.015),(s*.041,-.115,.0135)]
    for x,y,r in Z: o.append(tube([(x*.8*k,-.09*k,.03*k),(x*k,y*k,r*1.05*k)],lambda t:r*k*(1.05-.1*t),'skin',skin,10,4)); o.append(ell((x*k,y*k,r*k),(r*k,r*1.15*k,r*k),'skin',skin,10))
    fuse(o,.0062*k,'skin',lambda v:mix(mul(skin,.62),skin,ss(0,.08*k,v.z)),3,.4)
    for x,y,r in Z: ell((x*k,(y-r*.72)*k,r*1.45*k),(r*.6*k,r*.55*k,r*.3*k),'nail',nagel,8)
    G.M=M0
# =================== Arme und Haende ===================
def ik(S,Wr,a,b,pol):
    S,Wr=np.array(S,float),np.array(Wr,float); d=Wr-S; L=np.linalg.norm(d)
    if L>(a+b)*.995: k=L/((a+b)*.995); a*=k; b*=k
    d=d/L; x=(a*a-b*b+L*L)/(2*L); q=np.array(pol,float); q=U(q-d*(q@d)); return S+d*x+q*math.sqrt(max(0,a*a-x*x))
def arm_haengt(c,s,aus=.10,vor=.10,beug=.16):
    q=1 if s=='L' else -1; S=V(q*c.sh,.0-.1*c.vor,c.sz-.012); E=S+U((q*(aus+.06),.10,-1))*c.ua; w=E+U((q*aus*.5,-beug-vor,-.9))*c.fa; c.arm[s]=[tuple(map(float,p)) for p in (S,E,w)]
GRIFF=2.234   # Handgelenk liegt im Griffsystem in dieser Richtung
def arm_griff(c,s,p,achse=(0,0,1),von=None,rs=.017,pol=None):
    """Hand umfasst einen Stiel am Punkt p; achse zeigt zur Daumenseite"""
    q=1 if s=='L' else -1; k=c.hk; z=U(achse); von=np.array(von if von is not None else (q*.35,1,.0),float); von=U(von-z*(von@z)); y=np.cross(z,von); X=von*cos(-GRIFF)+y*sin(-GRIFF)
    if s=='R': M=M3(X,np.cross(z,X),z)
    else: X=von*cos(-GRIFF)-y*sin(-GRIFF); M=M3(X,-np.cross(z,X),z)
    M=Matrix.Translation(Vector(p))@M; w=M@Vector((cos(GRIFF)*(rs+.082*k),sin(GRIFF)*(rs+.082*k),0)); S=V(q*c.sh,-.1*c.vor,c.sz-.012); E=ik(S,w,c.ua,c.fa,pol if pol is not None else (q*.8,.55,-.45)); c.arm[s]=[tuple(map(float,x)) for x in (S,E,w)]; c.vb[s]=(M,rs)
FTS=[i/13*.86 for i in range(13)]+[.89,.92,.95,.975,.992,1]
def fingerform(lens,r):
    cum=np.r_[0,np.cumsum(lens)]/sum(lens)
    def rad(t):
        k=(1-.17*t)*(1+.11*sum(gs(t-q,.075) for q in cum[1:-1])+.05*gs(t,.1))
        if t>.88: k*=math.sqrt(max(.03,1-((t-.88)/.12)**2))
        return r*k
    return cum,rad
def nagel(c,tip,v,dors,r,L):
    v=U(v); dors=U(dors-v*(dors@v)); sd=np.cross(v,dors); kr=getattr(c,'krallen',0); ell(tuple(tip-v*L*(.46-.35*kr)+dors*r*.62),(r*.62,L*(.36+.3*kr),r*.26),'nail',c.nagel,8,rot=M3(sd,v,dors))
def hautton(c): return lambda t,cum:mix(c.skin,c.rot,.22*sum(gs(t-q,.06) for q in cum[1:-1])+.3*ss(.8,1,t))
def hand_offen(c,s):
    k=c.hk; sg=1 if s=='L' else -1; E,w=A(c.arm[s][1]),A(c.arm[s][2]); skin=c.skin; dw=U(w-E); ht=hautton(c); W(lambda v:(lambda q:{'hand.'+s:q,'forearm.'+s:1-q})(ss(-.035,.015,float((A((v[0],v[1],v[2]))-w)@dw))))
    d=U(dw*.62+V(0,-.10,-1.)*.42); sd=V(-sg*.35,-1,0.); sd=U(sd-d*(sd@d)); pn=V(-sg,0,0.); pn=U(pn-d*(pn@d)-sd*(pn@sd)); P=lambda a,b,e:w+k*(d*a+sd*b+pn*e); X=M3(sd,d,pn)
    o=[ell(tuple(P(.046,0,0)),(.037*k,.048*k,.0165*k),'skin',skin,16,rot=X),ell(tuple(P(.03,.024,.009)),(.02*k,.03*k,.0165*k),'skin',skin,12,rot=X),ell(tuple(P(.083,-.002,-.002)),(.038*k,.014*k,.014*k),'skin',skin,12,rot=X),tube([tuple(w-dw*.05),tuple(P(.0,0,0)),tuple(P(.036,0,0))],lambda t:(.029+.004*t)*k,'skin',skin,12,6,.74,up=tuple(pn))]
    bs=(.029,.0098,-.0098,-.028)
    for i,b in enumerate(bs): o.append(ell(tuple(P(.088-.004*abs(i-1.2),b,-.004)),(.0112*k,.012*k,.0102*k),'skin',skin,8,rot=X))
    fuse(o,.0048*k,'skin',lambda v:mix(skin,c.rot,.18*noise(v.x*90,v.y*90,v.z*60)),3,.4); LN=((.036,.023,.019),(.040,.026,.020),(.037,.024,.019),(.029,.019,.016)); CU=((.2,.32,.2),(.24,.38,.24),(.30,.42,.27),(.38,.48,.3)); SP=(.06,.012,-.025,-.08)
    def finger(base,dd,pn_,lens,cur,r):
        pts=[np.array(base,float)]; ang=0; dd=U(dd); pn_=U(pn_-dd*(pn_@dd))
        for L_,cu in zip(lens,cur): ang+=cu; v=dd*cos(ang)+pn_*sin(ang); pts.append(pts[-1]+v*L_)
        cum,rad=fingerform(lens,r); rohr([tuple(p) for p in pts],rad,'skin',lambda t:ht(t,cum),8,ts=FTS,up=tuple(pn_),flat=.93); nagel(c,pts[-1],v,-(pn_*cos(ang)-dd*sin(ang)),r*.84,lens[-1])
    for i,b in enumerate(bs): finger(P(.084-.004*abs(i-1.2),b,-.002),U(d+sd*SP[i]),pn,[q*k for q in LN[i]],CU[i],(.0098 if i<3 else .0087)*k)
    finger(P(.026,.031,.009),U(d*.82+sd*.5+pn*.22),U(pn-sd*.35+d*.2),[.031*k,.027*k],(.1,.32),.0118*k)
def hand_griff(c,s):
    k=c.hk; M,rs=c.vb[s]; skin=c.skin; ht=hautton(c); E,w=A(c.arm[s][1]),A(c.arm[s][2]); dw=U(w-E); W(lambda v:(lambda q:{'hand.'+s:q,'forearm.'+s:1-q})(ss(-.035,.015,float((A((v[0],v[1],v[2]))-w)@dw)))); M0=G.M.copy(); G.M=M0@M; n0=len(G.parts)
    rf=.0108*k; rho=rs+rf+.0008; D=lambda ph:V(cos(ph),sin(ph),0.); Q=lambda ph,r_,z:D(ph)*r_+V(0,0,z); pc=math.radians(152); a=rs+.018*k
    o=[ell(tuple(Q(pc,a,0)),(.038*k,.018*k,.047*k),'skin',skin,16,rot=Matrix.Rotation(pc-pi/2,4,'Z')),ell(tuple(Q(math.radians(110),a+.004*k,.018*k)),(.024*k,.022*k,.028*k),'skin',skin,12),ell(tuple(Q(math.radians(120),a+.006*k,-.02*k)),(.022*k,.02*k,.024*k),'skin',skin,12),tube([tuple(Q(GRIFF,rs+.10*k,0)),tuple(Q(GRIFF,rs+.07*k,0)),tuple(Q(GRIFF,a,0))],lambda t:(.029+.002*t)*k,'skin',skin,12,6,.85,up=(0,0,1))]
    ZI=[(1.5-i)*.0232*k for i in range(4)]; p0=math.radians(192)
    for z in ZI: o.append(ell(tuple(Q(p0,rho+.003,z)),(.013*k,.013*k,.0118*k),'skin',skin,8))
    ganz=fuse(o,.0048*k,'skin',lambda v:mix(skin,c.rot,.18*noise(v.x*90,v.y*90,v.z*60)),3,.4)
    for i,z in enumerate(ZI):
        Ln=(.9,1.0,.94,.78)[i]*.084*k; Ln=min(Ln,rho*4.0); lens=[Ln*.42,Ln*.31,Ln*.27]; cum,rad=fingerform(lens,rf*(1 if i<3 else .9)); dph=Ln/rho; f=lambda t,z=z,dph=dph,cum=cum:Q(p0+dph*t,rho+.0025*sum(gs(t-q,.09) for q in cum[1:-1])-.0015*t,z); rohr(f,rad,'skin',lambda t,cum=cum:ht(t,cum),8,ts=FTS,up=(0,0,1)); pe=p0+dph; nagel(c,f(1),V(-sin(pe),cos(pe),0),D(pe),rf*.84,lens[-1])
    t0=math.radians(100); lens=[.034*k,.028*k]; cum,rad=fingerform(lens,.0122*k); dph=-min(sum(lens)/(rho+.004),2.2); f=lambda t:Q(t0+dph*t,rho+.005-.003*t,(.040+.012*t)*k); rohr(f,rad,'skin',lambda t:ht(t,cum),8,ts=FTS,up=(0,0,1)); pe=t0+dph; nagel(c,f(1),V(sin(pe),-cos(pe),.25),D(pe),.0105*k,lens[-1])
    if M.determinant()<0:
        for _,q in G.parts[n0:]:
            if q is not ganz: q.data.flip_normals()
    G.M=M0
def aermel(c,s,mat,col,r=(.066,.056,.05),bis=.92,saum=None,innen=None,falten=1.,sm='cloth',w_ende=None):
    """Aermel mit Falten am Ellbogen; bis = Anteil des Unterarms"""
    W(w_arm(c,s)); q=1 if s=='L' else -1; S,E,w=[A(p) for p in c.arm[s]]; e=E*(1-bis)+w*bis; k=c.w; st=S+V(-q*.055*c.sh/.2,0,.004); vf=getattr(c,'rohr_',{}).get(s); f=spline([st,S+(E-S)*.12,S+(E-S)*.55,E,E*(1-bis*.55)+w*bis*.55,e]) if vf is None else spline([vf(.72),vf(.86),vf(1.),vf(1.)*.5+e*.5,e]); re=w_ende or r[2]; c.rohr_={**getattr(c,'rohr_',{}),s:f}
    rr=curve([(0,r[0]*.30),(.05,r[0]*.80),(.13,r[0]*1.03),(.3,r[0]),(.58,r[1]),(1,re)] if vf is None else [(0,r[1]*.7),(.4,r[1]),(1,re)]); ph=q*1.3
    def rad(t,a): return k*rr(t)*(1+falten*(.055*sin(a*2+ph+t*9)*sin(46*t)*gs(t-.60,.20)+.03*sin(38*t+a)+.03*sin(3*a+ph+5*t)))
    base=lin(col); rohr(f,rad,mat,lambda t,a:tuple(x*(.78+.28*(.5+.5*sin(46*t+2*a)*gs(t-.6,.25)))*(1-.18*ss(.75,1,t)) for x in base),16,30,1,caps=False)
    T=U(A(f(1))-A(f(.97))); X=zu(T); ell(tuple(e-T*.012),(re*k*.93,re*k*.93,.006),'cloth',innen or mul(col,.42),14,rot=X)
    torus(tuple(e),re*k*1.0,.007*k,sm if saum else mat,saum or mul(col,.75),rot=X,n=22,tw=6); c.ende=getattr(c,'ende',{}); c.ende[s]=(e,T,re*k)
def unterarm(c,s,r=(.044,.031),mat='skin',col=None):
    W(w_arm(c,s)); S,E,w=[A(p) for p in c.arm[s]]; q=c.w; vf=getattr(c,'rohr_',{}).get(s); p=[tuple(vf(.74)),tuple(vf(.87)),tuple(vf(1.)),tuple(w)] if vf else [tuple(S+(E-S)*.35),tuple(E),tuple(E+(w-E)*.4),tuple(w)]
    rohr(p,lambda t:(r[0]*(.72+.28*ss(0,.4,t))+.004*sin(pi*min(1,t*1.2))-(r[0]-r[1])*ss(.45,1,t))*q,mat,col or (lambda t:mix(c.skin,c.rot,.14*gs(t-.4,.12))),12,16)
# =================== Kopf ===================
def on(c,x,z,off=0):
    r=c.bvh.ray_cast(Vector((x*c.R,c.H.y-2,c.H.z+z*c.R)),Vector((0,1,0))); y=r[0].y if r[0] else c.H.y-.6*c.R; return (x*c.R,y-off*c.R,c.H.z+z*c.R)
def kopf(c,**f):
    """ein Gesicht nach Mass. Alles in Kopf-Einheiten R."""
    g=dict(breit=.86,kiefer=.12,kinn=(.24,.17,.18),kinnv=0.,wange=1.,braue=1.,nase=(.10,.10,.085),nz=-.16,nv=0.,haken=0.,ex=.345,ez=.05,er=.172,auf=(29,27),kipp=2.,weit=60,iris=('#6b4a2a','#2f1c10'),weiss='#f4eee6',mund=.17,mz=-.47,lachen=.05,lippe=('#b8604f','#c9776a'),lippe_d=1.,blush='#d9705a',bl=.7,falten=0.,sprossen=0,asym=.012,seed=1,lidfarbe=None,hals=.42,bart=None,iw=32); g.update(f)
    W('head'); R=c.R; H=c.H; skin=c.skin; rr=random.Random(g['seed']); EX,EZ=g['ex'],g['ez']; hv=lambda x,y,z:H+Vector((x*R,y*R,z*R)); nw,nl,nh=g['nase']; nz=g['nz']; nv=g['nv']
    def fn(d):
        low=max(0,-d.z); k=1-g['kiefer']*low**1.7; y=d.y*(1-.1*low**2)
        if d.y<0: y-=.04*low*max(0,1-abs(d.x)*1.8)
        return Vector((d.x*k*g['breit']*R,y*.93*R,d.z*1.02*R))
    kx,ky,kz=g['kinn']; tip=(0,-.93-nl*.75-nv,nz-.10*g['haken'])
    o=[ell(H,1,'skin',skin,44,fn),ell(hv(*tip),(nw*R,nl*.85*R,nh*R),'skin',skin,14),tube([hv(0,-.84,.17),hv(0,-.90-.3*nv,.04),hv(0,(-.92+tip[1])/2+.02,(nz+.04)/2+.02+.10*g['haken']),hv(*tip)],lambda t:(.052+(nw*.80-.052)*t**1.3)*R,'skin',skin,8,10),
       ell(hv(0,-.85,g['mz']+.09),(.24*R,.13*R,.13*R),'skin',skin,14),ell(hv(0,-.655-g['kinnv'],-.70),(kx*1.1*R,ky*1.05*R,kz*1.1*R),'skin',skin,14),
       tube([(0,c.cy(c.J['neck'])+.012,c.J['neck']-.55*R),(0,c.H.y*.8+.012,H.z-.45*R)],lambda t:g['hals']*R*(.74+.26*min(1,t*2)),'skin',skin,14,6)]
    for s in (1,-1):
        o+=[ell(hv(s*nw*.85,-.90-nl*.30-nv*.55,nz-.05),(nw*.55*R,nl*.62*R,nh*.62*R),'skin',skin,10),ell(hv(s*.42,-.62,-.17),(.23*g['wange']*R,.18*g['wange']*R,.17*g['wange']*R),'skin',skin,14)]
        if g['braue']: o.append(tube([hv(s*.1,-.86,.25),hv(s*.34,-.83,.30),hv(s*.60,-.64,.22)],lambda t:.066*g['braue']*R,'skin',skin,8,8))
    fl=[(rr.gauss(0,.33),-.14+rr.gauss(0,.10),rr.uniform(.011,.019)) for _ in range(g['sprossen'])]
    def col(v):
        p=(v-H)/R; q=lin(skin)
        if p.y<-.25:
            b=sum(gs(math.hypot((p.x-s*.46)/.20,(p.z+.20)/.14),1) for s in (1,-1))*.75*g['bl']+gs(math.hypot(p.x/(nw*1.9),(p.z-nz)/(nh*1.7)),1)*(.7*g['bl'] if p.y<-.93 else .1); q=mix(q,g['blush'],min(.8,b))
            q=mix(q,mix(skin,'#6d3a34',.55),.55*sum(gs(math.hypot((p.x-s*EX)/.21,(p.z-EZ)/.16),1) for s in (1,-1)))
            q=mix(q,mix(skin,'#4a221c',.7),.75*sum(gs(math.hypot((p.x-s*nw*.75)/(nw*.42),(p.z-nz+nh*.85)/(nh*.4)),1) for s in (1,-1))*(p.y<-.85))
            if g['bart']: q=mix(q,g['bart'],.5*ss(-.18,-.42,p.z+.25*max(0,abs(p.x)-.45))*(.75+.5*noise(p.x*30,p.z*30)))
        return q
    h=fuse(o,R*.034,'skin',col,8,None)
    for v in h.data.vertices:
        p=(v.co-H)/R
        if p.y<-.25:
            for s in (1,-1):
                v.co.y+=.085*R*gs(math.hypot((p.x-s*EX)/.24,(p.z-EZ)/.19),1); q=gs(math.hypot((p.x-s*nw*.8)/(nw*.40),(p.z-nz+nh*.95)/(nh*.36)),1); v.co.y+=nl*.25*R*q; v.co.z+=.012*R*q
                if g['falten']: v.co.y+=.022*g['falten']*R*gs((p.x*s-(.17+.55*max(0,-.12-p.z)))/.028,1)*ss(-.10,-.2,p.z)*ss(-.58,-.42,p.z)      # Lachfalte
            if g['falten'] and p.z>.34: v.co.y+=.010*g['falten']*R*max(0,sin(p.z*62+1.2*sin(p.x*5)))*gs(p.x,.5)
            v.co.y+=.02*R*gs((p.z-g['mz'])/.035,1)*gs(p.x/(g['mund']*1.5),1)
    h.data.update(); c.kopfnetz=h; c.bvh=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get()); c.g=g
    # Augen: Kugel in der Hoehle, Iris aufgemalt, zwei Lider. Das Oberlid haengt am Knochen "lid" und kann blinzeln.
    r=g['er']*R; A_=math.radians(g['weit']); up_,lo_=[math.radians(q) for q in g['auf']]; kp=math.radians(g['kipp']); c.auge=None; c.lidw=(g['auf'][0]+g['auf'][1])*.93; lc=g['lidfarbe'] or mix(skin,'#8a4a40',.30); iw=g['iw']; i0,i1=g['iris']
    for s in (1,-1):
        W('head'); ps=on(c,s*EX,EZ+(g['asym']*s*.5)); ce=Vector((ps[0],ps[1]+r*.40,ps[2])); c.auge=(0,ce.y,ce.z) if c.auge is None else c.auge; gx=-s*.05; Xe=Matrix.Rotation(gx,4,'Z')@Matrix.Rotation(pi/2,4,'X')
        def ec(u,v):
            a=v*180
            if a<iw*.40: return '#07050a'
            if a<iw: k=(a-iw*.40)/(iw*.60); q=mix(i0,i1,k**1.3); return mix(q,mul(i0,1.7),.45*gs(k-.3,.25)*(.5+.5*cos(2*pi*u*9)))
            if a<iw+3.5: return mul(i1,.45)
            return mix(g['weiss'],mix(g['weiss'],'#a87a70',.5),ss(38,85,a))
        ell(ce,r,'gloss',ec,28,rot=Xe); B=Bt(); dd=lambda az,el,k=1.:np.array(ce)+r*k*np.array([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
        B.ell(dd(-.26+gx,.28),(r*.13,r*.05,r*.15),'#ffffff',8,Matrix.Rotation(-.3,4,'Z')); B.ell(dd(.25+gx,-.24),(r*.06,r*.03,r*.06),'#ffffff',6); B.out(glow('#ffffff',.9))
        eu=lambda az:up_*max(0,cos(pi/2*az/A_))**.72+kp*s*az/A_-.02; el_=lambda az:-lo_*max(0,cos(pi/2*az/A_))**.8+kp*s*az/A_-.02; Am=math.radians(84); k=1.075
        W('lid'); richt(grid(lambda u,v:tuple(dd(-Am+2*Am*u,eu(-Am+2*Am*u)+(math.radians(150)-eu(-Am+2*Am*u))*v,k)),18,9,'fein_lid',lambda u,v:mix(lc,skin,ss(0,.35,v)),flip=True),ce)
        lash=g.get('wimper','#2a1712'); rohr([tuple(dd(-A_*1.1+2.2*A_*i/16,eu(-A_*1.1+2.2*A_*i/16),k*1.0)) for i in range(17)],lambda t:r*.075*g.get('wd',1.)*(.4+.8*sin(pi*t)),'fein_lid',lash,6,16)
        if g.get('wd',1.)>1.3:
            for j in range(3): a=s*A_*(.78+.13*j); locke([tuple(dd(a,eu(a),k)),tuple(dd(a+s*.12,eu(a)+.14,k*1.12)),tuple(dd(a+s*.2,eu(a)+.32,k*1.22))],r*.06,lash,mat='fein_lid',n=5,m=4)
        W('head'); richt(grid(lambda u,v:tuple(dd(-Am+2*Am*u,el_(-Am+2*Am*u)+(-math.radians(86)-el_(-Am+2*Am*u))*v,k)),18,5,'fein_lid',lambda u,v:mix(mix(skin,'#c07060',.25),skin,ss(0,.5,v)),flip=True),ce)
        rohr([tuple(dd(-A_*1.08+2.16*A_*i/16,el_(-A_*1.08+2.16*A_*i/16),k*.99)) for i in range(17)],lambda t:r*.05*(.4+.7*sin(pi*t)),'fein_lid',mix(skin,'#7a3a30',.5),5,12)
        if g['falten']:
            for q in (-.05,.05,.13): locke([on(c,s*(EX+.27),EZ+q*.4,.002),on(c,s*(EX+.35),EZ+q,.002),on(c,s*(EX+.42),EZ+q*1.7,.002)],.010*R*g['falten'],mix(skin,'#7a3a30',.45),mat='fein_lid',n=5,m=5)
    B=Bt(); W('head'); [B.ell(on(c,a,b_,-.004),(r_*R*.9,r_*R*.35,r_*R*.8),mix(skin,'#8a4a2c',.42),6) for a,b_,r_ in fl]
    if fl: B.out('fein_lid')
    # Mund, leicht schief wie bei echten Menschen
    m,mz,la=g['mund'],g['mz'],g['lachen']; zm=lambda x:mz+la*(abs(x)/m)**1.7+.010*x/m
    for sg,(q0,q1),t_ in ((1,(.55,.0),.030),(-1,(.0,-.55),.042)):
        def lp(u,v,sg=sg,t_=t_): x=(2*u-1)*m; tp=max(0,1-(x/m)**2)**.65; z=zm(x)+sg*v*t_*g['lippe_d']*tp*(1-(.22*gs(x,.03) if sg>0 else 0)); return on(c,x,z,.004+.022*sin(pi*v)**.7*tp*g['lippe_d'])
        richt(grid(lp,20,4,'fein_lippe',lambda u,v,sg=sg:mix(g['lippe'][0],g['lippe'][1],sin(pi*v) if sg<0 else .3*v)),(0,c.H.y,c.H.z+mz*R))
    rohr([on(c,x,zm(x),.012) for x in np.linspace(-m*1.04,m*1.04,13)],lambda t:.011*R*(.35+.8*sin(pi*t)),'fein_lid',mix(skin,'#3a1210',.82),6,16)
    if g['falten']: locke([on(c,x,mz-.13,.002) for x in (-.09,0,.09)],.012*R,mix(skin,'#7a3a30',.4),mat='fein_lid',n=5,m=6)
    return h
def ohr_rund(c,k=1.):
    W('head'); R=c.R; skin=c.skin
    for s in (1,-1):
        X=Matrix.Rotation(-s*.7,4,'Z')@Matrix.Rotation(s*.14,4,'Y')
        def e_(d):
            r2=min(1,d.y*d.y+d.z*d.z); x=.3*math.sqrt(max(0,1-r2**3))*(1-1.75*(1-r2)**1.4) if d.x*s>0 else -.39*math.sqrt(max(0,1-r2)); zz=d.z*(1.0+.16*max(0,d.z)); yy=d.y*(1-.25*max(0,-d.z)); return Vector((s*x*.24*R*k,yy*.20*R*k,zz*.29*R*k))
        ell(c.H+Vector((s*(c.g['breit']+.055)*R,.02*R,-.02*R)),1,'skin',lambda u,v,s=s:mix(skin,c.rot,.55*ss(.85,.2,abs(cos(pi*v)))*(1 if (sin(2*pi*u)*s>0) else .3)+.3*ss(.5,.0,v)),20,e_,X)
def ohr_spitz(c,L=.95,B=.20,auf=.75,rueck=.55,haeng=0.,kerbe=False,z=.0,ringe=None):
    """spitzes Ohr: Loeffel mit Rand, haengt am Knochen ohr.L / ohr.R"""
    R=c.R; skin=c.skin; c.ohr={}
    for s in (1,-1):
        b=V(s*(c.g['breit']-.06),.03,z)*R+A(c.H); d=U((s*1.0,rueck,auf)); c.ohr['L' if s>0 else 'R']=(tuple(b),tuple(b+d*L*R)); W('ohr.'+('L' if s>0 else 'R')); mid=b+d*L*.55*R+V(0,.02,.07-haeng*.10)*R; tip=b+d*L*R+V(0,.05,-.02-haeng*.42)*R; f=spline([b-d*.10*R,b+d*.12*R,mid,tip]); w_=curve([(0,.42),(.12,.72),(.36,1),(.65,.62),(.88,.22),(1,.03)])
        nn=U(V(s*.25,-1,.12)-d*(V(s*.25,-1,.12)@d)); n=18; m=20; P=[];K=[]
        for j in range(m+1):
            t=j/m; p=A(f(t)); T=U(A(f(min(1,t+.01)))-A(f(max(0,t-.01)))); N=U(nn-T*(nn@T)); X=np.cross(T,N); w=B*R*w_(t)*(1-(.28*gs(t-.62,.035) if kerbe and s>0 else 0)); th=.030*R*(1-.6*t)
            for i in range(n):
                a=2*pi*i/n; ca,sa=cos(a),sin(a); cup=.55*w*ss(0,.12,t)*(1-.6*t); e=th*sa*(1.25 if abs(ca)>.8 else 1)-cup*(sa*sa); P.append(tuple(p+X*ca*w+N*e)); K.append(mix(skin,c.rot,(.55*(1-ca*ca) if sa>0 else .1)+.35*ss(.7,1,t)))
        o=mesh(P,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)]+[tuple(range(n))[::-1],tuple(m*n+i for i in range(n))],lambda i:K[i],'skin'); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
        for q in (ringe or {}).get(s,()): p=A(f(q)); T=U(A(f(q+.02))-p); N=U(nn-T*(nn@T)); torus(tuple(p-np.cross(T,N)*B*R*w_(q)*(1 if np.cross(T,N)[2]>0 else -1)),.07*R,.017*R,'messing','#d9a441',rot=zu(T),n=14,tw=6)
def brauen(c,col,w=.05,z=.26,ang=0,l=.46,x0=.12,busch=0,seed=3):
    """Brauen aus einzelnen Haarstraehnen"""
    W('head'); r=random.Random(seed); R=c.R; N=9 if not busch else 8
    for s in (1,-1):
        for i in range(N):
            t=i/(N-1); x=x0+l*t; zz=z+.055*sin(pi*t**.8)-.05*t+ang*(t-.4)*.25+(.012 if s>0 else 0); d=U((s*(.55+.6*t),-.12,.55-.95*t)); p=A(on(c,s*x,zz,.012+.03*busch)); L=R*(.13+.05*busch+.04*r.random()); locke([tuple(p-d*L*.4+V(0,.004,0)),tuple(p+d*L*.3),tuple(p+d*L+V(0,.006*(1-busch),0))],w*R*(.62+.2*r.random())*(1-.35*t)*(1+.7*busch),mul(col,.8+.35*r.random()),up=(0,-1,.2),th=.55,n=6,m=6)
# =================== Haare ===================
def haarkappe(c,col,vorn=-.40,unten=-.55,k=1.04):
    W('head'); b=c.g['breit']; R=c.R; ell(c.H+Vector((0,.02*R,.02*R)),1,'hair',mul(col,.72),26,lambda d:Vector((d.x*(b+.05)*k*R,(lambda vo:d.y if d.y>vo else vo-.12*(vo-d.y))(vorn-1.1*ss(.60,.80,d.z))*.98*k*R,(d.z if d.z>unten else unten)*1.05*k*R)))
def auf(c,p,k=1.07):
    p=A(p,float); q=A((c.g['breit']+.03,.95,1.04)); return tuple(p/np.linalg.norm(p/q)*k)
def haar_kurz(c,col,hell,laenge=.55,seed=1,stirn=.62,wild=.1,rand=-.35,n=(15,14,11,7)):
    """kurze Straehnen in Ringen um den Wirbel"""
    haarkappe(c,col,-.30,rand); r=random.Random(seed); R=c.R; H=A(c.H); b=c.g['breit']; W('head')
    for q,N in enumerate(n):
        el=(.05,.42,.80,1.15)[q]
        for i in range(N):
            a=2*pi*(i+.5*(q%2)+.3*r.random())/N; fr=cos(a)      # a=0 vorne
            if (q==0 and fr>.45) or (fr>.5 and el<=stirn+.05): continue
            D=lambda a_,e_,k:V(sin(a_)*cos(e_)*(b+.07)*k,-cos(a_)*cos(e_)*1.0*k,sin(e_)*1.07*k); l=laenge*(.8+.5*r.random()); da=max(-.38,min(.38,wild*(r.random()-.5)*4+.12)); e1=el-l*.55; e2=el-l; st=stirn if max(fr,cos(a+da*1.7),cos(a+da))>.42 else -9
            if st>0: e2=max(e2,.62 if fr>.8 else .45); e1=max(e1,(el+e2)/2)
            pts=[H+R*D(a,el+.16,1.03),H+R*D(a+da*.5,(el+e1)/2,1.10),H+R*D(a+da,e1,1.11),H+R*D(a+da*1.7,e2,1.06+wild*r.random())]; locke([tuple(p) for p in pts],.155*R*(.8+.5*r.random()),mix(col,hell,r.random()*.8),mix(col,hell,.3+.7*r.random()),up=(sin(a),-cos(a),.35),th=.42,n=7,m=8)
def haar_lang(c,col,hell,L=2.6,seed=2,scheitel=0.,vor=2,wave=.05,hinter_ohr=True,fuelle=1.):
    """langes Haar: Ruecken in Lagen, Scheitel, Straehnen vor den Schultern"""
    haarkappe(c,col,-.34,-.5); r=random.Random(seed); R=c.R; H=A(c.H); b=c.g['breit']; c.hz=H[2]-L*R; W(w_haar(c))
    def st(pts,w,sh=1.,th=.42): ph=r.random()*6; locke([tuple(H+R*(A(p)+V(wave*sin(ph+4*i),0,0)*min(1,i/3))) for i,p in enumerate(pts)],w*R,mul(mix(col,hell,.35*r.random()),sh),mul(mix(col,hell,.4+.6*r.random()),sh),up=(pts[2][0],pts[2][1],.02),th=th,m=16,base=.7)
    for q in range(3):
        N=10-q
        for i in range(N):
            a=(-1+2*i/(N-1))*(1.42-.13*q); x,y=sin(a),cos(a); l=L*(.86+.2*r.random())-.18*q; st([(x*.5*b,y*.55,.92),(x*(b+.10),y*.98,.35),(x*(b+.14),y*1.05+.05,-.35),(x*(b+.16)*fuelle,.42+y*.70+.04*q,-1.1),(x*(b+.12)*fuelle,.62+y*.45+.05*q,-l*.75),(x*(b-.05)*fuelle,.68+y*.36+.05*q,-l)],.20+.05*r.random(),.82+.25*r.random())
    for s in (1,-1):
        for j in range(vor): st([(s*(.05+scheitel*s),-.55,.93),(s*(b*.80),-.74,.50),(s*(b+.10),-.42,.02),(s*(b+.14+.05*j),-.30,-.55),(s*(b+.10+.08*j),-.50,-1.15),(s*(b-.02+.1*j),-.62,-L*(.62+.08*j))],.13+.03*r.random(),.95+.2*r.random())
    W('head')
    for s in (1,-1):
        for x1,z1,w in ((.42,.40,.17),(.66,.20,.17),(.85,.02,.15),(.30,.52,.11)): x0=scheitel+s*.02; pts=[(x0,-.62,.94),(x0+(s*x1-x0)*.35,-.90,.72),(x0+(s*x1-x0)*.75,-.90+.22*x1,(z1+.72)/2+.03),(s*(x1+.03),-.80+.36*x1**2,z1)]; locke([tuple(H+R*A(auf(c,p))) for p in pts],w*R,mix(col,hell,.2+.4*r.random()),mix(col,hell,.4+.5*r.random()),up=(s*.3*x1,-1,.4),th=.36,m=10,base=.6)
def zopf(pts,w,col,hell,band='#d9a441',mat='hair',n=11,quaste=1.):
    """geflochtener Zopf"""
    f=spline(pts); r=random.Random(5)
    for i in range(n*2):
        t=(i+.5)/(n*2); s=1 if i%2 else -1; p=A(f(t)); T=U(A(f(min(1,t+.02)))-A(f(max(0,t-.02)))); S=U(np.cross(T,(0,-1,.05))); k=w*(1-.35*t); d=U(T-S*s*.75); N=np.cross(S,T); ell(tuple(p+S*s*k*.40),1,mat,lambda u,v,q=r.random():mul(mix(col,hell,q),.7+.45*abs(cos(2*pi*u*2))),12,lambda e:Vector((e.x*k*.52,e.y*k*.50,e.z*k*.98)),zu(d))
    e=A(f(1)); T=U(e-A(f(.95))); torus(tuple(e),w*.42,w*.17,'messing' if band.startswith('#d') else 'leather',band,rot=zu(T),n=16,tw=6)
    for i in range(5): a=i*1.257; q=V(cos(a),sin(a),0)*w*.30; locke([tuple(e),tuple(e+T*w*.9*quaste+q),tuple(e+T*w*2.1*quaste+q*.5)],w*.34,col,hell,mat=mat,n=6,m=6,base=.8)
def bart(c,col,hell,L=1.6,n=9,breit=1.,reihen=3,seed=1,spitz=.72):
    """voller Bart aus gerillten Straehnen, von den Wangen zur Spitze"""
    W(w_bart(c)); R=c.R; H=A(c.H); r=random.Random(seed); c.bz=H[2]-(L+.05)*R; b=c.g['breit']
    core=lambda u,v:(lambda a,k:tuple(H+R*V(.66*breit*b/.86*k*sin(a),-.46-.10*v-.36*k*cos(a),-.30-(L-.32)*v)))(2*pi*u,(1-v)**.6); grid(core,22,12,'hair',lambda u,v:mul(mix(col,hell,v),.55),True,flip=True)
    for q in range(reihen):
        N=n-q
        for i in range(N):
            a=(-1+2*i/(N-1))*(1-.10*q); an=a*1.42; sx=(b-.02)*sin(an); sy=-.70*cos(an)-.16-.05*q; sz=-.60+.52*abs(a)**2.0-.05*q; l=(L+sz)*(1-.38*abs(a)**1.5)*(1-.17*q*0)*(1-.16*(reihen-1-q)*(.5+abs(a)*.5)); ph=r.random()*6
            pts=[(sx,sy+.10,sz+.10)]+[(sx*(1-spitz*t**1.25)*breit+.05*sin(ph+5*t),sy-.10*sin(pi*t)*(1+.35*q)-.05*t,sz-l*t) for t in (.22,.5,.75,1)]; locke([tuple(H+R*A(p)) for p in pts],(.165+.04*r.random())*R*breit**.5,mix(col,hell,.5*r.random()),mix(col,hell,.4+.6*r.random()),th=.55,m=13)
def schnurrbart(c,col,hell,l=.62,w=.12,dreh=.10,droop=.20,n=4):
    W('head'); R=c.R; H=A(c.H); mz=c.g['mz']+.085; r=random.Random(9)
    for s in (1,-1):
        for i in range(n):
            k=i/max(1,n-1); y0=(c.H.y-on(c,0,mz)[1])/R; pts=[(s*.012,-y0-.02,mz+.01),(s*(.18+.02*k),-y0-.05+.02*k,mz-.02-.03*k),(s*(.40+.02*k),-y0+.12,mz-droop*.6-.05*k),(s*l*(1-.10*k),-y0+.30,mz-droop+dreh*(1-k)-.06*k)]; locke([tuple(H+R*A(p)) for p in pts],w*R*(1-.25*k),mix(col,hell,.6*r.random()),mix(col,hell,.4+.6*r.random()),up=(0,-1,.3),th=.6,m=10,base=.5,peak=.38)
# =================== Kleidung ===================
def kleid(c,z0,z1,mat,col,off=.012,weit=.35,falten=.06,nf=9,op=None,saum=None,dick=.009,nu=80,nv=30,ph=0.,bein=.75,wickel=.0,schmutz=.35,zack=None):
    """Kittel, Rock, Weste oder Mantel. Unter dem Guertel weit und faltig. Gibt die Flaeche zurueck."""
    F=c.F; hz=c.tz; saum=saum or (lambda th:0)
    def f(th,z,o=0):
        q=max(0,(hz-z)/(hz-min(z0,hz-.05))); g_=gs(z-hz,.05); k=1+weit*q**1.15; r_=falten*(q**1.1)*(sin(nf*th+ph)+.45*sin((2*nf-3)*th+1.7*ph+2.5*z)+.3*sin(5*th+9*z))+.012*g_*sin(17*th+ph)+.012*sin(7*z*6+3*th)*ss(hz,c.sz,z); return F(th,z,off+o,k*(1+r_))
    W(w_rumpf(c,bein)); op=op or (lambda z:0.); base=lin(col) if not callable(col) else None
    def g(u,v): z=z0+(z1-z0)*v; a=op(z); th=a+(2*pi-2*a)*u; return f(th,z+saum(th)*(1-v)**3)
    def cl(u,v): z=z0+(z1-z0)*v; th=2*pi*u; b=base or lin(col(u,v)); k=.80+.24*ss(0,.6,v)+.10*sin(nf*th+ph+pi/2)*max(0,1-v*2)+.10*(noise(th*5,z*14)-.5); d=schmutz*ss(.16,0,v)*(.4+.9*noise(th*7,z*30)); return mix(tuple(x*k for x in b),'#4a3a2a',d)
    geschlossen=op(z0)==0 and op(z1)==0; grid(g,nu,nv,mat,cl,geschlossen,solid=dick,flip=True); f.op=op; f.z=(z0,z1); f.saum=saum; f.off=off; return f
def borte(c,f,b=.02,mat='cloth',col='#c9a25a',o=.009,unten=True,seiten=False,muster=None,bein=.75):
    W(w_rumpf(c,bein)); z0,z1=f.z; op=f.op
    if unten:
        th=lambda u:op(z0)+(2*pi-2*op(z0))*u; grid(lambda u,v:f(th(u),z0+.004+f.saum(th(u))+b*v,o),80,2,mat,col,op(z0)==0,solid=.003,flip=True)
        if muster:
            N=int(2*pi*c.wx(c.J['hip'])*1.4/(b*1.5))
            for i in range(N): t=th((i+.5)/N); p=A(f(t,z0+.004+f.saum(t)+b*.5,o+.004)); plate(tuple(p),[(0,1),(.6,0),(0,-1),(-.6,0)],b*.33,.0012,mat,muster,Matrix.Rotation(t,4,'Z'))
    if seiten:
        for s in (1,-1): grid(lambda u,v:f(s*(op(z0+(z1-z0)*u)+(v*b/.2)),z0+(z1-z0)*u+f.saum(s*op(z0))*(1-u)**3,o),30,2,mat,col,solid=.003)
def guertel(c,f,z,h,col,schnalle='#c99a45',o=.012,mat='leather',form_='eckig'):
    W(w_rumpf(c)); grid(lambda u,v:f(2*pi*u,z+h*(v-.5)+.004*sin(2*pi*u*2),o+.005*sin(pi*v)),52,3,mat,lambda u,v:mul(col,.8+.35*sin(pi*v)),True,solid=.007,flip=True)
    if schnalle:
        p=A(f(0,z,o+.014)); s=h*.70
        if form_=='rund': torus(tuple(p),s,.006,'messing',schnalle,'Y',n=22,tw=8); ell(tuple(p),(s*.55,.006,s*.55),'messing',mul(schnalle,.9),14)
        else:
            for a,b in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): tube([p+V(a[0]*s,0,a[1]*s),p+V(b[0]*s,0,b[1]*s)],.0055,'messing',schnalle,8,2)
            tube([p+V(-s,-.003,0),p+V(s*.9,-.005,0)],.0038,'messing',schnalle,6,2)
def tasche(c,f,th,z,s,col,o=.03,metall='#c99a45'):
    W(w_rumpf(c)); p=Vector(f(th,z,o+.022*s)); X=Matrix.Rotation(th,4,'Z'); q=lambda a,k=1.25,m=.82:max(-m,min(m,a*k))
    ell(p,1,'leather',lambda u,v:mul(col,.75+.3*(1-v)),18,lambda d:Vector((q(d.x)*.050*s,q(d.y)*.030*s,q(d.z)*.056*s)),X); ell(p+X@Vector((0,-.004*s,.021*s)),1,'leather',mul(col,.72),18,lambda d:Vector((q(d.x)*.054*s,q(d.y)*.033*s,max(-.62,min(.82,d.z*1.2))*.034*s)),X); ell(p+X@Vector((0,-.031*s,.002*s)),.0075*s,'messing',metall,10)
def flicken(c,f,th,z,s,col,o=.006,naht='#d8c8a0',rot=.1):
    W(w_rumpf(c)); r=math.hypot(*f(th,z,0)[:2]); q=[(-.9,-.8),(0,-.88),(.9,-.78),(.95,.1),(.85,.9),(-.1,.84),(-.92,.88),(-.86,0)]; R_=lambda x,y:(x*cos(rot)-y*sin(rot),x*sin(rot)+y*cos(rot))
    P=[f(th,z,o+.003)]+[f(th+R_(x,y)[0]*s/r,z+R_(x,y)[1]*s,o) for x,y in q]; mesh(P,[(0,1+i,1+(i+1)%8) for i in range(8)],col,'cloth',None,False,flip=True)
    for i in range(8):
        a,b=q[i],q[(i+1)%8]
        for t in (.25,.75): x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t; tube([f(th+R_(x*k,y*k)[0]*s/r,z+R_(x*k,y*k)[1]*s,o+.003) for k in (.84,1.14)],.0016,'cloth',naht,4,2)
def kragen(c,z,r,h,mat,col,schal=False,o=.0):
    """gerollter Kragen oder Schal um den Hals"""
    W({'chest':.6,'neck':.4}); y=c.cy(z); n=c.nr; f=sym([(0,y+n*1.25+o,z+h),(n*1.05+o,y+n*.6,z+h*.8),(n*1.25+o,y-n*.35,z+h*.25),(n*.62+o*.5,y-n*1.25-o,z-h*.35),(0,y-n*1.45-o,z-h*.5)]); a=lin(col)
    rohr(f,lambda t,a_:r*(1+(.10 if schal else .05)*sin(2*pi*t*7+a_*2)+.05*sin(2*pi*t*17)),mat,lambda t,a_:tuple(q*(.70+.42*(.5+.5*sin(a_-.4)))*(1+.12*sin(2*pi*t*9+3*a_)) for q in a),10,54,.75 if schal else .85,up=(0,0,1),closed=True); return f
