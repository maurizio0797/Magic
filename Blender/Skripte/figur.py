from lib import *
A=np.array
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def W(n): G.node=n
class C: pass
# ---------- weights ----------
def w_body(c):
    def f(v):
        x,y,z=v; J=c.J
        if z<J['hip']:
            d=ss(J['hip'],J['knee'],z)*.8 if z>J['knee'] else .8; s=ss(-.12*c.w,.12*c.w,x)
            return {'hips':1-d,'thigh.L':d*s,'thigh.R':d*(1-s)}
        a=ss(J['hip'],J['spine'],z); b=ss(J['spine'],J['chest'],z)
        return {'hips':1-a,'spine':a*(1-b),'chest':a*b}
    return f
def w_arm(c,s):
    S,E,Wr=[A(q) for q in c.arm[s]]
    def f(v):
        v=A(v); u=(E-S)/np.linalg.norm(E-S); f2=(Wr-E)/np.linalg.norm(Wr-E); b=(u+f2)/np.linalg.norm(u+f2)
        k=ss(-.05,.05,float((v-E)@b)); ch=ss(.02,-.09,float((v-S)@u))*.7
        return {'forearm.'+s:k,'upper_arm.'+s:(1-k)*(1-ch),'chest':(1-k)*ch}
    return f
def w_cape(c):
    b=w_body(c)
    def f(v):
        k=.55*ss(.5,1.1,abs(v[0])/c.arm['L'][0][0]/1.25); s='L' if v[0]>0 else 'R'; d=b(v); d={q:x*(1-k) for q,x in d.items()}; d['upper_arm.'+s]=k; return d
    return f
def w_beard(c):
    def f(v):
        z0=c.J['head']-.75*c.R; z1=c.bz; k=(z0-v[2])/(z0-z1+1e-6); a=ss(0,.35,k); b=ss(.4,.9,k); return {'head':1-a,'beard1':a*(1-b),'beard2':a*b}
    return f
def w_hair(c):
    def f(v):
        z0=c.J['head']-.2*c.R; k=ss(z0,c.hz,v[2]); b=ss(.4,1,k); return {'head':1-k,'hair1':k*(1-b),'hair2':k*b}
    return f
# ---------- body ----------
def surf(c,prof,sq=.8,fold=0,nf=9,ph=0,zf=None):
    """prof [(z,rx)] -> f(theta,z,off)"""
    r=curve([(z,x) for z,x in prof]); zf=zf or c.J['hip']+.05; zmin=prof[0][0]
    def f(th,z,off=0):
        k=r(z); q=max(0,(zf-z)/(zf-zmin))**1.2
        k*=1+fold*q*(sin(nf*th+ph)+.45*sin((nf*2-3)*th+1.7*ph+2*z)+.3*sin(5*th+9*z))
        k+=off; return (k*sin(th),-k*(sq+.08*q)*cos(th),z)
    return f
def coat(c,f,z0,z1,op,mat,col,hem=None,nu=72,nv=26,solid=.014):
    hem=hem or (lambda th:0)
    def g(u,v):
        z=z0+(z1-z0)*v; a=op(z); th=a+(2*pi-2*a)*u; z=z+hem(th)*(1-v)**3; return f(th,z,0)
    return grid(g,nu,nv,mat,col,solid=solid,flip=True)
def edge(c,f,z0,z1,op,r,mat,col,hem=None,off=.0,ins=0,n=5,sides=True,ring=True):
    hem=hem or (lambda th:0)
    if sides:
        for s in (1,-1):
            tube(lambda t:A(f(s*(op(z0+(z1-z0)*t)+ins),z0+(z1-z0)*t+hem(s*op(z0))*(1-t)**3,off)),r,mat,col,n,22,.7)
    if ring: tube(lambda t:A(f(op(z0)+(2*pi-2*op(z0))*t,z0+hem(op(z0)+(2*pi-2*op(z0))*t),off)),r,mat,col,n,72,1,up=(0,0,1))
def band(f,z0,z1,op,mat,col,off,nu=72,nv=2):
    return grid(lambda u,v:f(op(z0)+(2*pi-2*op(z0))*u,z0+(z1-z0)*v,off),nu,nv,mat,col,flip=True)
def decal(f,th,z,pts,s,mat,col,off=.006,rot=0):
    V=[f(th,z,off+.004)]
    for x,y in pts:
        X=x*cos(rot)-y*sin(rot);Y=x*sin(rot)+y*cos(rot); r=math.hypot(*f(th,z,0)[:2]); V.append(f(th+X*s/r,z+Y*s,off))
    n=len(pts); mesh(V,[(0,1+i,1+(i+1)%n) for i in range(n)],col,mat,None,False,flip=True)
def leg(c,s,boot,boot2,pant,top=None,cuff=True,fs=1,metal='#b98a3a'):
    x=c.fx*s; J=c.J; k=J['knee']; top=top or k-.03; L='L' if s>0 else 'R'; q=c.w
    W(lambda v:(lambda a:{'thigh.'+L:1-a,'shin.'+L:a})(ss(k+.05,k-.05,v[2])))
    tube([(x*.8,0,J['hip']+.02),(x,-.01,k),(x,-.005,max(.12,min(k-.06,top-.07)))],lambda t:(.105-(.022 if top>.45 else .036)*t)*q,'cloth',pant,12,14)
    W(lambda v:(lambda a:{'shin.'+L:1-a,'foot.'+L:a})(ss(.15,.08,v[2])*(1 if v[1]<.06 else .8)))
    r=.066*q*fs
    o=[ell((x*1.03,-.075*fs,.055*fs),(.068*fs,.115*fs,.058*fs),'leather',boot,20),ell((x,.015,.07*fs),(.062*fs,.075*fs,.075*fs),'leather',boot,20),tube([(x,.015,.06),(x,.012,top*.6),(x,.0,top)],lambda t:r*.98+(max(r,.094*q if top>.45 else r*1.2)-r*.98)*t**1.5,'leather',boot,16,10)]
    fuse(o,.011,'leather',lambda v:mix(boot2,boot,ss(.02,.25,v.z)),5,.5)
    ell((x*1.03,-.045*fs,.014),(.078*fs,.155*fs,.02),'leather','#1c130d',20)
    if cuff: grid(lambda u,v:(x+max(r*1.0,(.080*q if top>.45 else 0))*(1.32+.3*v+.1*sin(6*pi*u))*sin(2*pi*u),-max(r*1.0,(.080*q if top>.45 else 0))*(1.32+.3*v)*cos(2*pi*u),top-.05+.07*v),20,3,'leather',boot2,True,solid=.012,flip=True)
    for z in ((.16,.27) if top>.3 else (.14,)):
        torus((x,.013,z),r*1.13,.012,'leather',boot2,n=20,tw=6); plate((x,-r*1.16,z),[(-1,-1),(1,-1),(1,1),(-1,1)],.02,.005,'metal',metal)
def hand_grip(c,s,g,skin,mat,k=1):
    """fist round a vertical staff at g"""
    W('hand.'+s); g=A(g); w=A(c.arm[s][2]); d=w-g; ph=math.atan2(d[1],d[0]); o=[]
    u=A([cos(ph),sin(ph),0]); sg=1 if s=='R' else -1
    o.append(ell(g+u*.047*k,(.03*k,.05*k,.055*k),mat,skin,20,rot=Matrix.Rotation(ph,4,'Z'))); o.append(tube([w,g+u*.05*k],lambda t:.034*k,mat,skin,10,5))
    for i in range(4):
        z=g[2]+(.042-.028*i)*k
        o.append(tube(lambda t,z=z:A([g[0]+.04*k*cos(ph+sg*(1.2+3.6*t)),g[1]+.04*k*sin(ph+sg*(1.2+3.6*t)),z]),lambda t:.0165*k*(1-.2*t),mat,skin,8,12))
    o.append(tube(lambda t:A([g[0]+.043*k*cos(ph-sg*(.8+1.9*t)),g[1]+.043*k*sin(ph-sg*(.8+1.9*t)),g[2]+(.03+.03*t)*k]),lambda t:.018*k*(1-.15*t),mat,skin,8,10))
    fuse(o,.0065*k,mat,skin,3,.45)
def hand_open(c,s,skin,mat,k=1):
    W('hand.'+s); E,w=A(c.arm[s][1]),A(c.arm[s][2]); d=(w-E)/np.linalg.norm(w-E); sg=1 if s=='L' else -1
    front=A([0,-1,0.]); front-=d*(front@d); front/=np.linalg.norm(front); side=np.cross(d,front) # palm normal ~ side
    P=lambda a,b,e:w+d*a*k+front*b*k+side*e*k
    pn=-1 if (side[0]*sg)>0 else 1
    o=[tube([w-d*.01,P(.05,0,0),P(.085,0,0)],lambda t:(.034+.012*sin(pi*t))*k,mat,skin,10,6,.62,up=side)]
    for i in range(4):
        b=(.036-.024*i); l=(.075,.085,.08,.062)[i]; o.append(tube([P(.075,b*.9,0),P(.075+l*.5,b*1.15,.008*pn),P(.075+l*.95,b*1.2,.03*pn)],lambda t:.0145*k*(1-.25*t),mat,skin,8,8))
    o.append(tube([P(.02,.03,.005*pn),P(.05,.062,.018*pn),P(.085,.066,.03*pn)],lambda t:.0165*k*(1-.2*t),mat,skin,8,8))
    fuse(o,.0065*k,mat,skin,3,.45)
def sleeve(c,s,mat,col,trim,r0=.085,r1=.075,r2=.12,end=.93,inner='#141018',tmat='metal',tr=.009):
    W(w_arm(c,s)); S,E,w=c.arm[s]; e=tuple(A(E)*(1-end)+A(w)*end); pts=[tuple(A(S)*1.0+A([-.03 if s=='L' else .03,0,.02])),S,E,e]; f=spline([S,E,e])
    rr=curve([(0,r0),(.45,r1),(.6,r1*1.02),(1,r2)]); up=(0,-1,.01)
    def rad(t): return rr(t)*(1+.05*sin(38*t)*(1-abs(2*t-1))+.035*sin(21*t))
    o=tube(f,rad,mat,col,18,26,1,loop=True); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012; m.offset=1; bake(o)
    ell(S,(r0*1.12,r0*1.1,r0*1.05),mat,col(0) if callable(col) else col,18)
    ell(tuple(A(e)-(A(e)-A(E))*.12),r2*.72,'cloth',inner,14)
    T=A(f(1))-A(f(.99)); T/=np.linalg.norm(T); X=Vector((0,0,1)).rotation_difference(Vector(T)).to_matrix().to_4x4()
    if trim:
        torus(f(.985),rad(1)*1.03,tr,tmat,trim,rot=X,n=28); torus(f(.9),rad(.9)*1.05,tr*.55,tmat,trim,rot=X,n=28,tw=6)
    # forearm under sleeve
    return X
def forearm(c,s,mat,col,r=.04): W(w_arm(c,s)); S,E,w=c.arm[s]; tube([E,tuple(A(E)*.5+A(w)*.5),w],lambda t:r*(1.15-.3*t),mat,col,12,8)
# ---------- head ----------
def head(c,skin,blush,female=False,nose=1,ears=1):
    W('head'); R=c.R; H=Vector((0,0,c.J['head'])); c.H=H
    def fn(d):
        z=d.z; low=max(0,-z); k=1-(.36 if female else .24)*low**1.7; x=d.x*k; y=d.y*(1-.12*low**2)
        if d.y<0: y-=.05*low*max(0,1-abs(d.x)*1.8)      # chin forward
        return Vector((x*.86*R,y*.94*R,z*1.1*R))
    o=[ell(H,1,'skin',skin,48,fn)]
    n=nose; o+=[ell(H+Vector((0,-.95*R,-.2*R)),(.075*R*n,.12*R*n,.07*R*n),'skin',skin,14),tube([H+Vector((0,-.88*R,.08*R)),H+Vector((0,-.93*R,-.08*R)),H+Vector((0,-1.0*R,-.2*R))],lambda t:(.045+.03*t)*R*n,'skin',skin,8,8)]
    if not female:
        for s in (1,-1): o+=[ell(H+Vector((s*.075*R*n,-.92*R,-.22*R)),(.05*R*n,.07*R,.045*R*n),'skin',skin,10),ell(H+Vector((s*.4*R,-.68*R,-.2*R)),(.2*R,.16*R,.14*R),'skin',skin,14),tube([H+Vector((s*.12*R,-.86*R,.19*R)),H+Vector((s*.36*R,-.8*R,.24*R)),H+Vector((s*.6*R,-.6*R,.17*R))],lambda t:.065*R,'skin',skin,8,8)]
    for s in (1,-1): o+=[ell(H+Vector((s*.86*R,.02*R,-.06*R)),(.07*R*ears,.15*R*ears,.23*R*ears),'skin',skin,16,rot=Matrix.Rotation(-s*.35,4,'Y'))]
    o.append(tube([(0,.02,c.J['neck']-.05),(0,.015,c.J['head']-.45*R)],lambda t:.36*R,'skin',skin,14,5))
    def col(v):
        p=(v-H)/R; b=sum(math.exp(-(((p.x-s*.44)/.2)**2+((p.z+.24)/.14)**2)) for s in (1,-1)) if p.y<-.3 else 0
        b+=math.exp(-((p.x/.1)**2+((p.z+.22)/.1)**2))*(.8 if p.y<-.9 else 0); return mix(skin,blush,min(1,b*.75))
    h=fuse(o,.0095,'skin',col,4,.5); d=bpy.context.evaluated_depsgraph_get(); c.bvh=BVHTree.FromObject(h,d)
def on(c,x,z,off=0):
    r=c.bvh.ray_cast(Vector((x*c.R,-2,c.H.z+z*c.R)),Vector((0,1,0))); y=r[0].y if r[0] else -.7*c.R; return (x*c.R,y-off*c.R,c.H.z+z*c.R)
def patch(c,cx,cz,rx,rz,off,bulge,mat,col,sh=None,n=24,m=5):
    def g(u,v):
        a=2*pi*u; k=v; x=rx*k*sin(a); z=rz*k*cos(a)
        if sh: x,z=sh(x,z)
        p=on(c,cx+x,cz+z,off+bulge*(1-k*k)); return p
    return grid(g,n,m,mat,col,True)
def eyes(c,iris,iris2,lash,rx=.19,rz=.16,ex=.35,ez=0,lid=.25,skin='#e8b48e',fem=False,smile=.0):
    W('head')
    for s in (1,-1):
        cx=s*ex
        def sh(x,z,s=s):
            z=min(z,rz*(1-lid)*(1-.25*(x/rx)**2)+ (0.05*x/rx*s if fem else -.03*x/rx*s)); return x,max(z,-rz*(.92-smile))
        patch(c,cx,ez,rx*1.1,rz*1.1,.006,.006,'eye',lash,lambda x,z:tuple(q*1.0 for q in sh(x,z)),26,4)
        patch(c,cx,ez,rx,rz,.014,.018,'eye',lambda u,v:mix('#ffffff','#b9c4d6',ss(.55,1,v)*.7+(.35 if cos(2*pi*u)>.5 else 0)),sh,26,5)
        ix=cx-s*.03*(rx/.19); r=min(rx,rz)*.86
        def shi(x,z,s=s,ix=ix,cx=cx): X,Z=sh(x+ix-cx,z); return X-(ix-cx),Z
        patch(c,ix,ez-.005,r*.88,r,.03,.012,'gloss',lambda u,v:mix(mix(iris2,iris,.5-.5*cos(2*pi*u)),'#0c0a12',ss(.8,1,v)*.85),shi,24,7)
        patch(c,ix,ez-.005,r*.42,r*.5,.043,.004,'gloss','#08060c',shi,16,2)
        patch(c,ix-.35*r,ez+.3*r,r*.24,r*.26,.052,.003,glow('#ffffff',1.2),'#ffffff',shi,12,2); patch(c,ix+.32*r,ez-.38*r,r*.13,r*.13,.05,.002,glow('#ffffff',1.2),'#ffffff',shi,8,1)
        # upper lash line
        L=[]
        for i in range(9):
            t=-1+i/4; x,z=sh(t*rx*1.06,rz*1.2*math.sqrt(max(0,1-(t*.98)**2))); L.append(on(c,cx+x,ez+z,.03))
        if fem:
            q=on(c,cx+s*rx*1.38,ez+rz*.75,.02); L=(L+[q]) if s>0 else ([q]+L)
        tube(L,lambda t:(.03 if fem else .022)*c.R*(.35+.9*math.sin(pi*max(.05,min(.95,t)))),'eye',lash,6,18,.7)
def lock(pts,w,mat,col,th=.45,up=(0,-1,.01),n=8,m=12,base=.55,peak=.35):
    pr=curve([(0,base),(peak,1),(.75,.62),(1,.02)]); a=lin(col)
    return tube(pts,lambda t:w*pr(t),mat,lambda t:tuple(x*(.72+.5*t) for x in a),n,m,th,up,ridge=.1)
def beard(c,base,tip,L,n=9,width=1,rows=3,wave=.05,mat='hair',seed=1):
    W(w_beard(c)); R=c.R; H=A(c.H); r=random.Random(seed); c.bz=H[2]-L
    # core volume
    def core(u,v):
        a=2*pi*u; z=-.3-(L/R-.3)*v; k=(1-v)**.65; x=.62*width*k*sin(a)*(1 if v>.02 else .9); y=-.52-.12*v-.32*k*cos(a); return tuple(H+R*A([x,y,z]))
    grid(core,24,14,mat,lambda u,v:mul(mix(base,tip,v),.62),True,flip=True)
    for q in range(rows):
        N=n-q
        for i in range(N):
            a=(-1+2*(i+.5*(0 if q%2 else 1)*0+.0)/(N-1))*(1-.12*q); b=a*pi/2*.95
            sx=.74*sin(b)*(1-.1*q); sz=-.62+.5*abs(a)**2.2-.03*q; sy=-.80*cos(b)-.10-.05*q
            l=(L/R+sz)*(1-.42*abs(a)**1.6)*(1-.13*(rows-1-q)*0)*(.62+.38*(1 if q==0 else 1-.22*q)); ph=r.random()*6; wv=wave*(1+r.random())
            pts=[(sx*.95,sy+.1,sz+.08)]+[(sx*(1-.75*t**1.3)*(width if t>.1 else 1)+wv*sin(ph+5*t),sy-.10*sin(pi*t)*(1+.3*q)+ -.06*t,sz-l*t) for t in (.2,.45,.7,1)]
            lock([tuple(H+R*A(p)) for p in pts],(.17+.03*r.random())*R*width**.5,mat,mul(mix(base,tip,.2+.5*r.random()),.85+.3*r.random()),.5,m=14)
def mustache(c,col,l=.7,w=.13,mat='hair',droop=.35,n=3):
    W('head'); R=c.R; H=A(c.H)
    for s in (1,-1):
        for i in range(n):
            k=1-.22*i; lock([tuple(H+R*A(p)) for p in ((s*.0,-.97,-.33-.03*i),(s*.2,-1.02,-.36-.05*i),(s*.45*k,-.93,-.5-droop*.3-.06*i),(s*l*k,-.80,-.5-droop-.1*i))],w*R*k,mat,mul(col,1.0-.1*i),.6,m=10,base=.5,peak=.4)
def brows(c,col,w=.075,z=.27,ang=0,mat='hair',l=.5,x0=.13):
    W('head')
    for s in (1,-1): lock([on(c,s*x0,z-.03-ang*.12,.03),on(c,s*(x0+l*.45),z+.04+ang*.02,.06),on(c,s*(x0+l),z-.05+ang*.12,.03)],w*c.R,mat,col,.55,n=8,m=10,base=.4,peak=.42)
def hat(c,brim,bw,h,spine,mat,col,under,tilt=-.16,z=.42,wr=.05,curl=.12,trim=None,tmat='metal',bandc=None,stripe=None,seed=0,edgefn=None,r0=.98):
    """brim radius in R, h in R, spine list of (x,y,z) offsets in R"""
    R=c.R; H=A(c.H); M=np.array(Matrix.Rotation(tilt,3,'X')); O=H+A([0,.03*R,z*R]); sp=spline([(0,0,0)]+spine); c.hatf=None
    c.hs=[O+M@(A(sp(t))*R) for t in (0,.45,.75,1)]
    def wh(v):
        p=A(v); d=[np.linalg.norm(p-(O+M@(A(sp(t/20))*R))) for t in range(21)]; k=int(np.argmin(d))/20; q=float((M.T@(p-O))[2])/R
        if q<.25 and np.linalg.norm((M.T@(p-O))[:2])>.3*R and k<.3: return {'head':1}
        a=ss(.3,.55,k); b=ss(.62,.88,k); return {'head':1-a,'hat1':a*(1-b),'hat2':a*b}
    W('head'); e=edgefn or (lambda a:0)
    def br(u,v):   # brim
        a=2*pi*u; k=r0*.74+(brim*(1+e(a))-r0*.74)*v; zz=curl*v*v*(.6+.7*abs(sin(a))**2)+.05*v*sin(3*a+seed)-.03*v+.02*sin(7*a+seed)*v; return tuple(O+M@(R*A([k*sin(a),-k*1.0*cos(a),zz])))
    grid(br,64,8,mat,lambda u,v:mix(col,under,.25*v) ,True,solid=.035*R)
    def cone(u,v):
        a=2*pi*u; p=A(sp(v)); q=A(sp(min(1,v+.01)))-A(sp(max(0,v-.01))); q/=np.linalg.norm(q); X=np.cross([0,1,0],q); X/=np.linalg.norm(X); Y=np.cross(q,X)
        k=r0*(1-v)**.85*(1+.0*v)+.03; k*=1+wr*sin(v*34+2.2*sin(a+seed))*min(1,v*5)*(1-.3*v)+wr*.8*sin(3*a+9*v)*v
        return tuple(O+M@(R*(p+X*k*sin(a)-Y*k*cos(a))))
    cc=(lambda u,v:stripe(u,v)) if stripe else (lambda u,v:mix(col,under,.35*(1-v)*0+.45*ss(.25,0,v)))
    W(wh); grid(cone,40,44,mat,cc,True,flip=False)
    c.brimp=lambda a,k=1,dz=0:tuple(A(br(a/2/pi,k))+M@A([0,0,dz*R])); c.conep=cone; c.hM=Matrix.Rotation(tilt,4,'X')
    if trim: W('head'); tube(lambda t:A(br(t,1.0)),.028*R,tmat,trim,6,64); W(wh)
    if bandc:
        def bn(u,v): p=A(cone(u,.015+.085*v)); o=O+M@(R*A(sp(.015+.085*v))); d=p-o; return tuple(o+d*(1.05+.02*sin(pi*v)))
        grid(bn,40,4,'leather',bandc,True,solid=.012,flip=False)
        if trim:
            for v in (0,1): tube(lambda t,v=v:A(bn(t,v)),.022*R,tmat,trim,6,40)
        c.bandp=bn
def staff_twist(c,g,z0,z1,r,col,col2,strands=3,twist=9,lean=0):
    W('hand.R')
    for i in range(strands):
        def f(t,i=i):
            z=z0+(z1-z0)*t; a=2*pi*i/strands+twist*t; k=r*.62*(1+.15*sin(13*t+i)); w=.012*sin(7*t); return A([g[0]+k*cos(a)+w,g[1]+k*sin(a),z])
        tube(f,lambda t,i=i:r*(.72+.1*sin(17*t+2*i)),'wood',lambda t,i=i:mix(col,col2,.5+.5*sin(11*t+i*2)),8,54)
def belt(f,z,h,mat,col,off=.012,buckle='#d6a23e',bs=1,buckmat='metal'):
    grid(lambda u,v:f(2*pi*u,z+h*(v-.5),off+.008*sin(pi*v)),48,3,mat,col,True,solid=.01,flip=True)
    for q in (-.5,.5): tube(lambda t:A(f(2*pi*t,z+h*q,off+.006)),.004,mat,mul(col,.6),5,48,1,up=(0,0,1))
    if buckle:
        p=A(f(0,z,off+.018)); s=h*.72*bs
        for a,b in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): tube([p+A([a[0]*s,0,a[1]*s]),p+A([b[0]*s,0,b[1]*s])],.0085*bs,buckmat,buckle,8,2)
def pouch(f,th,z,s,mat,col,metal):
    p=Vector(f(th,z,.045*s)); X=Matrix.Rotation(th,4,'Z')
    def fn(d): return Vector((max(-.8,min(.8,d.x*1.2))*.052*s,max(-.8,min(.8,d.y*1.2))*.034*s,max(-.85,min(.8,d.z*1.2))*.06*s))
    ell(p,1,mat,col,18,fn,X); ell(p+X@Vector((0,-.004*s,.022*s)),1,mat,mul(col,.7),18,lambda d:Vector((max(-.8,min(.8,d.x*1.2))*.057*s,max(-.8,min(.8,d.y*1.2))*.037*s,max(-.6,min(.8,d.z*1.2))*.036*s)),X)
    ell(p+X@Vector((0,-.036*s,.004*s)),.009*s,'metal',metal,10)
def flask(f,th,z,s,col):
    p=Vector(f(th,z,.05*s)); ell(p,.034*s,glow(col,.9),col,14); tube([p+Vector((0,0,.028*s)),p+Vector((0,0,.055*s))],.012*s,'gloss','#cfd8d8',8,3); tube([p+Vector((0,0,.052*s)),p+Vector((0,0,.072*s))],.014*s,'wood','#7a5230',8,3)

