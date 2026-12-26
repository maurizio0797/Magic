from lib import *
A=np.array
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def W(n): G.node=n
class C:
    def __init__(c): c.patches=[]; c.grip=None
    def patch(c,f,th,z,w,h,turn,cloth,thread): c.patches.append((f(th,z,.014),(sin(th),-cos(th),0),w,h,turn,cloth,thread))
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
    fuse(o,.0065*k,mat,knuckle(skin,mat),3,.45)
    if mat=='skin':
        a=ph-sg*2.55; q=A([g[0]+.058*k*cos(a),g[1]+.058*k*sin(a),g[2]+.058*k]); ell(q,(.011*k,.006*k,.009*k),'nail',mix(skin,'#f6d3c4',.55),10,rot=Matrix.Rotation(a+pi/2,4,'Z'))
def knuckle(skin,mat):
    return mix(skin,'#c9705a',.16) if mat=='skin' else skin
def hand_open(c,s,skin,mat,k=1):
    W('hand.'+s); E,w=A(c.arm[s][1]),A(c.arm[s][2]); d=(w-E)/np.linalg.norm(w-E); sg=1 if s=='L' else -1
    front=A([0,-1,0.]); front-=d*(front@d); front/=np.linalg.norm(front); side=np.cross(d,front) # palm normal ~ side
    P=lambda a,b,e:w+d*a*k+front*b*k+side*e*k
    pn=-1 if (side[0]*sg)>0 else 1
    nails=[]; o=[tube([w-d*.01,P(.05,0,0),P(.085,0,0)],lambda t:(.034+.012*sin(pi*t))*k,mat,skin,10,6,.62,up=side)]
    for i in range(4):
        b=(.036-.024*i); l=(.074,.088,.080,.058)[i]; cu=(.012,.024,.034,.030)[i]; sp_=(1.45,1.15,1.1,1.45)[i]; tip=P(.075+l*.95,b*sp_,cu*pn); nails.append((P(.075+l*.5,b*1.15,.006*pn),tip)); o.append(tube([P(.075,b*.9,0),P(.075+l*.5,b*1.15,.006*pn),tip],lambda t:.0145*k*(1-.25*t),mat,skin,8,8))
    o.append(tube([P(.02,.03,.005*pn),P(.05,.062,.018*pn),P(.085,.066,.03*pn)],lambda t:.0165*k*(1-.2*t),mat,skin,8,8))
    fuse(o,.0065*k,mat,knuckle(skin,mat),3,.45)
    if mat=='skin':
        for m_,tip in nails:
            f_=(tip-m_)/np.linalg.norm(tip-m_); up=-side*pn; up=up-f_*(up@f_); up/=np.linalg.norm(up); X=Matrix([list(np.cross(up,f_)),list(f_),list(up)]).transposed().to_4x4()
            ell(tip-f_*.004*k+up*.0095*k,(.0075*k,.010*k,.0035*k),'nail',mix(skin,'#f6d3c4',.55),8,rot=X)
def sleeve(c,s,mat,col,trim,r0=.085,r1=.075,r2=.12,end=.93,inner='#141018',tmat='metal',tr=.009):
    W(w_arm(c,s)); S,E,w=c.arm[s]; e=tuple(A(E)*(1-end)+A(w)*end); pts=[tuple(A(S)*1.0+A([-.03 if s=='L' else .03,0,.02])),S,E,e]; f=spline([S,E,e])
    rr=curve([(0,r0),(.45,r1),(.6,r1*1.02),(1,r2)]); up=(0,-1,.01)
    def rad(t): return rr(t)*(.80+.20*ss(0,.12,t))*(1+.05*sin(38*t)*(1-abs(2*t-1))+.035*sin(21*t))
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
def bump2(x,z,cx,cz,rx,rz): return math.exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)
def head(c,skin,blush,female=False,nose=1,ears=1,bend=.03):
    """bend: how crooked the nose is, no real face is mirrored"""
    W('head'); R=c.R; H=Vector((0,0,c.J['head'])); c.H=H; c.skin=skin
    def fn(d):
        z=d.z; low=max(0,-z); k=1-(.36 if female else .24)*low**1.7; x=d.x*k; y=d.y*(1-.12*low**2)
        if d.y<0: y-=.05*low*max(0,1-abs(d.x)*1.8)      # chin forward
        return Vector((x*.86*R,y*.94*R,z*1.1*R))
    P3=lambda x,y,z:H+Vector((x+bend*bump2(0,z,0,-.12,1,.16),y,z))*R
    P0=lambda x,y,z:H+Vector((x,y,z))*R
    o=[ell(H,1,'face',skin,56,fn)]; n=nose; nw=.72 if female else 1
    o+=[ell(P3(0,-.95,-.2),(.075*R*n*nw,.12*R*n,.07*R*n*nw),'face',skin,14),
        tube([P3(0,-.84,.12),P3(0,-.90,-.04),P3(0,-.985,-.19)],lambda t:(.045+.03*t)*R*n*nw,'face',skin,8,8)]
    for s in (1,-1): o+=[ell(P3(s*.078*n*nw,-.91,-.225-.006*s),(.046*R*n*nw,.07*R,.042*R*n*nw),'face',skin,10)]
    if not female:
        for s in (1,-1): o+=[ell(P0(s*.41,-.68,-.2+.012*s),(.2*R,.16*R,.14*R),'face',skin,14),tube([P0(s*.12,-.86,.19),P0(s*.36,-.8,.24+.012*s),P0(s*.6,-.6,.17)],lambda t:.065*R,'face',skin,8,8)]
    for s in (1,-1): o+=[ell(H+Vector((s*.86*R,.02*R,-.06*R)),(.07*R*ears,.15*R*ears,.23*R*ears),'face',skin,16,rot=Matrix.Rotation(-s*.35,4,'Y'))]
    o.append(tube([(0,.02,c.J['neck']-.05),(0,.015,c.J['head']-.45*R)],lambda t:.36*R,'face',skin,14,5))
    def col(v):
        p=(v-H)/R; b=sum(math.exp(-(((p.x-s*.44)/.22)**2+((p.z+.24)/.15)**2))*(1 if s>0 else .8) for s in (1,-1)) if p.y<-.3 else 0
        b+=math.exp(-((p.x/.1)**2+((p.z+.22)/.1)**2))*(.8 if p.y<-.9 else 0); return mix(skin,blush,min(1,b*.42))
    h=fuse(o,.0072,'face',col,4,.5)
    for v in h.data.vertices:      # sculpt: sockets, cheekbones, chin
        p=(v.co-H)/R
        if p.y<-.25:
            w=ss(-.25,-.5,p.y); dy=sum(.055*bump2(p.x,p.z,s*.35,.0,.2,.17)-.045*bump2(p.x,p.z,s*(.47+.01*s),-.30,.15,.11) for s in (1,-1))-.05*bump2(p.x,p.z,.015,-.93,.17,.11)+.02*bump2(p.x,p.z,0,-.72,.16,.05)
            v.co.y+=dy*w*R
    h.data.update(); bpy.context.view_layer.update(); c.bvh=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get())
def on(c,x,z,off=0):
    r=c.bvh.ray_cast(Vector((x*c.R,-2,c.H.z+z*c.R)),Vector((0,1,0))); y=r[0].y if r[0] else -.7*c.R; return (x*c.R,y-off*c.R,c.H.z+z*c.R)
def patch(c,cx,cz,rx,rz,off,bulge,mat,col,sh=None,n=24,m=5):
    def g(u,v):
        a=2*pi*u; k=v; x=rx*k*sin(a); z=rz*k*cos(a)
        if sh: x,z=sh(x,z)
        p=on(c,cx+x,cz+z,off+bulge*(1-k*k)); return p
    return grid(g,n,m,mat,col,True)
def eyes(c,iris,iris2,lash,rx=.19,rz=.16,ex=.35,ez=0,lid=.25,skin='#e8b48e',fem=False,smile=.0,uneven=.05):
    """uneven: difference between left and right lid"""
    c.eyes=[]; c.gaze={}; R=c.R; rr=random.Random(3); flesh=mix(c.skin,'#b9604e',.32)
    for s in (1,-1):
        W('head'); S='L' if s>0 else 'R'; cx=s*ex; ez_=ez+.012*s; lid_=lid+uneven*s*.5
        def sh(x,z,s=s,lid=lid_):
            z=min(z,rz*(1-lid)*(1-.25*(x/rx)**2)+(.05*x/rx*s if fem else -.03*x/rx*s)); return x,(z*(.92-smile) if z<0 else z)
        c.eyes.append((cx,ez_,rx,rz,lid_))
        patch(c,cx,ez_,rx*1.07,rz*1.07,.004,.006,'eye',mix(lash,flesh,.55),sh,26,3)
        inner=lambda u:.5-.5*s*sin(2*pi*u)      # 1 at the nose side
        patch(c,cx,ez_,rx,rz,.014,.018,'eye',lambda u,v:mix(mix('#f6f0e8','#c3aba6',ss(.62,1,v)*.75+(.22 if cos(2*pi*u)>.4 else 0)),'#d98d82',ss(.82,1,v)*inner(u)**4),sh,28,6)
        ix=cx-s*.02*(rx/.19); r=min(rx,rz)*(.76 if fem else .74)
        def shi(x,z,ix=ix,cx=cx,sh=sh): X,Z=sh(x+ix-cx,z); return X-(ix-cx),Z
        c.gaze[S]=[on(c,ix+q,ez_)[1]-on(c,ix,ez_)[1] for q in (-.03,.03)]
        W('eye.'+S); fib=[rr.uniform(.74,1.22) for _ in range(30)]
        def ic(u,v):       # iris fibres, dark rim, light lower half
            k=fib[int(round(u*30))%30]; q=mix(mix(iris2,iris,.35-.45*cos(2*pi*u)),iris2,ss(.5,.15,v)*.5)
            return mix(mul(q,k if .3<v<.95 else 1),'#17111a',ss(.78,1,v)*.8)
        patch(c,ix,ez_-.005,r*.94,r,.036,.012,'gloss',ic,shi,30,7)
        patch(c,ix,ez_-.005,r*.40,r*.43,.049,.004,'gloss','#0b090d',shi,16,2)
        patch(c,ix-.30*r,ez_+.30*r,r*.17,r*.19,.058,.003,glow('#ffffff',1.2),'#ffffff',shi,10,2)
        W('head'); up=[];lo=[]
        for i in range(11):
            t=-1+i/5; q=math.sqrt(max(0,1-(t*.98)**2)); x,z=sh(t*rx*1.06,rz*1.2*q); up.append((x,z)); x,z=sh(t*rx*1.05,-rz*1.15*q); lo.append((x,z))
        prof=lambda t:.3+.8*sin(pi*max(.04,min(.96,t)))
        tube([on(c,cx+x,ez_+z,.036) for x,z in up],lambda t:(.021 if fem else .013)*R*prof(t),'eye',lash,6,18,.7)
        tube([on(c,cx+x*1.03,ez_+z+.030,.022) for x,z in up],lambda t:(.030 if fem else .042)*R*prof(t),'face',lambda t:mix(c.skin,flesh,.35),8,18,.8)
        tube([on(c,cx+x*1.0,ez_+z-.012,.012) for x,z in lo],lambda t:(.016 if fem else .022)*R*prof(t),'face',lambda t:mix(c.skin,flesh,.6),7,18,.8)
        if fem:
            for k,(t,l) in enumerate(((.62,.055),(.80,.075),(.95,.085))):
                x,z=sh(s*t*rx*1.06,rz*1.2*math.sqrt(max(0,1-(t*.98)**2))); lock([on(c,cx+x,ez_+z,.04),on(c,cx+x+s*l*.6,ez_+z+l*.35,.06),on(c,cx+x+s*l,ez_+z+l*(.9-.1*k),.06)],.013*R,'eye',lash,.7,n=5,m=4)
        # closed lid, parked inside the head; the bone lid.* pushes it out for a blink
        W('lid.'+S); hid=A(c.lidhide)*R
        def lg(u,v):
            x=(-1+2*u)*rx*1.03; q=math.sqrt(max(0,1-(-1+2*u)**2*.96)); zt=sh(x,rz*1.2*q)[1]+.03; zb=-rz*.80*q-.010; p=A(on(c,cx+x,ez_+zt+(zb-zt)*v,-.004+.074+.022*q*sin(pi*(.15+.75*v)))); return tuple(p+hid)
        grid(lg,14,9,'lid',lambda u,v:mix(lash,mul(mix(c.skin,flesh,.75),.80),ss(.99,.80,v)))
c_lid=(0,.24,.10); C.lidhide=c_lid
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
def brows(c,col,w=.075,z=.27,ang=0,mat='hair',l=.5,x0=.13,n=9,lift=.03,seed=4):
    """lift: one brow sits higher than the other"""
    W('head'); r=random.Random(seed); R=c.R
    for s in (1,-1):
        zz=z+lift*(.5 if s>0 else -.5); mid=lambda t:(x0+l*t,zz-.035+ang*.12*(2*t-1)+.075*sin(pi*min(1,t*1.15))*(1.1 if s>0 else .9))
        for i in range(n):
            t=i/(n-1)*.8; x,y=mid(t); up=(.75-1.05*t)*w*(.7+.5*r.random()); d=l*(.26+.14*r.random())
            x1,y1=mid(min(1,t+d/l*.55)); x2,y2=mid(min(1.05,t+d/l)); k=.62+.38*sin(pi*(.15+.75*t))
            lock([on(c,s*x,y-w*.35,.012),on(c,s*x1,y1+up*.35,.045+.25*w),on(c,s*x2,y2+up*.30,.03)],w*k*R*(.62+.2*r.random()),mat,mul(col,.80+.3*r.random()),.6,n=6,m=6,base=.5,peak=.4)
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

# =================== ALDEMAR ===================
def aldemar():
    c=C(); c.name='Aldemar'; c.w=1; c.R=.205; c.fx=.12; c.J=dict(hip=.9,spine=1.02,chest=1.2,neck=1.47,head=1.68,knee=.5)
    c.arm={'R':[(-.225,.01,1.375),(-.40,.03,1.13),(-.47,-.17,1.05)],'L':[(.225,.01,1.375),(.42,.03,1.15),(.52,-.10,.98)]}
    navy,dk,gold,br='#22306f','#121838','#d9a441','#6b4226'
    for s in (1,-1): leg(c,s,'#6d4a2e' if s>0 else '#664329','#3d2818','#2a2740',.4 if s>0 else .375)
    W(w_body(c)); inn=surf(c,[(.5,.225),(.8,.2),(1.03,.175),(1.25,.2),(1.4,.17),(1.5,.085)],.8,.05,8)
    grid(lambda u,v:inn(2*pi*u,.5+1.0*v+.02*sin(4*pi*u)*(1-v)),64,24,'cloth',lambda u,v:mix('#2f3f63','#55688f',v),True,solid=.01,flip=True)
    op=curve([(.33,.62),(.75,.42),(1.03,.3),(1.3,.24),(1.42,.3)]); f=surf(c,[(.33,.37),(.6,.30),(.85,.24),(1.03,.2),(1.25,.225),(1.42,.17)],.82,.075,9,1)
    coat(c,f,.33,1.42,op,'cloth',lambda u,v:mix(dk,navy,ss(0,.55,v)))
    edge(c,f,.33,1.42,op,.0085,'metal',gold,off=.004); band(f,.355,.41,op,'cloth',gold,.005); band(f,.363,.402,op,'cloth',dk,.008)
    r=random.Random(5)
    for i in range(16):
        a=op(.38)+.12+(2*pi-2*op(.38)-.24)*i/15; decal(f,a,.383,star(4,.35) if i%2 else [(sin(q*pi/4),cos(q*pi/4)) for q in range(8)],.015 if i%2 else .006,'metal',gold,.021,.4*(r.random()-.5))
    # real constellations, sewn on by hand: Big Dipper (his left), Cassiopeia (his right), Orion (back), Lyra
    def const(a0,z0,k,pts,links):
        P=[(a0+x*k,z0+y*k*.33) for x,y in pts]
        for i,(a,z) in enumerate(P): decal(f,a,z,star(5 if i%3 else 4,.36+.08*r.random()),(.018,.026,.021)[i%3]*(.85+.3*r.random()),'metal',mul(gold,.8+.35*r.random()),.018,r.random()*2)
        for i,j in links:
            p,q=P[i],P[j]; tube(lambda t,p=p,q=q:A(f(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,.015)),.0026,'metal',mul(gold,.8),4,6)
    const(.98,.52,.42,[(-.55,1.75),(-.25,1.6),(.0,1.35),(.18,1.0),(.62,.85),(.55,.3),(.08,.42)],[(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,3)])
    const(-1.0,.62,.42,[(-.7,.75),(-.35,.1),(.0,.62),(.36,.0),(.62,.80)],[(0,1),(1,2),(2,3),(3,4)])
    const(pi,.50,.40,[(-.5,2.3),(.42,2.15),(-.16,1.25),(.0,1.32),(.17,1.40),(-.42,.25),(.52,.4)],[(0,2),(1,4),(2,3),(3,4),(2,5),(4,6)])
    const(2.15,.72,.35,[(0,.9),(.18,.45),(.42,.3),(.35,-.35),(.10,-.2)],[(0,1),(1,2),(2,3),(3,4),(4,1)])
    c.patch(f,-.86,.50,.050,.044,.22,'#3f4f8c','#d8c9a0'); c.patch(f,2.62,.66,.055,.05,-.3,'#5a3f3a','#d8c9a0'); c.patches.append(((-.40,.09,1.13),(-.3,1,.1),.05,.055,.15,'#6b4a30','#d8c9a0'))
    belt(inn,1.02,.065,'leather',br,.032,gold,1.05); belt(f,1.02,.05,'leather',mul(br,.8),.012,None)
    pouch(f,.85,.93,1.25,'leather','#8a5a34',gold); pouch(f,-1.0,.94,1.0,'leather','#7a4d2b',gold); flask(f,-.62,.95,1,'#5fd0ff')
    # hanging book
    p=Vector(f(1.35,.9,.05)); X=Matrix.Rotation(1.35,4,'Z')@Matrix.Rotation(.1,4,'Y')
    for k,(w_,d_,h_,m_,cl) in enumerate(((.06,.02,.078,'leather','#5b1f2b'),(.055,.024,.071,'cloth','#e8d9b0'))): plate(p,[(-w_,-h_),(w_,-h_),(w_,h_),(-w_,h_)],1,d_ if k==0 else d_*.6,m_,cl,X)
    plate(p+X@Vector((0,-.045,0)),star(4,.3),.03,.003,'metal',gold,X)
    for s in 'RL':
        X=sleeve(c,s,'cloth',lambda t:mix(navy,dk,t*.6),gold,.088,.08,.125,.86); forearm(c,s,'cloth','#33406a',.043)
        W('forearm.'+s); E,w=A(c.arm[s][1]),A(c.arm[s][2]); tube([w-(w-E)*.2,w-(w-E)*.02],lambda t:.046-.004*t,'leather','#5a3a22',14,4)
    g=(-.515,-.245); c.grip=(g[0],g[1],1.03); hand_grip(c,'R',c.grip,'#e2ab84','skin',1.08); hand_open(c,'L','#e2ab84','skin',1.08)
    # mantle + hood
    W(w_cape(c)); mp=curve([(0,.115),(.25,.2),(.6,.315),(1,.36)]); mz=curve([(0,1.5),(.25,1.46),(.6,1.38),(1,1.2)])
    def man(u,v):
        a=.16+(2*pi-.32)*u; k=mp(v)*(1+.035*v*sin(11*a)); return (k*sin(a),-(k*.72)*cos(a)-.01,mz(v)-.05*v*v*cos(a)**2+.0*v-.05*v*abs(cos(2*a)))
    grid(man,64,14,'cloth',lambda u,v:mix('#2c3d86',navy,v),solid=.014,flip=True)
    tube(lambda t:A(man(t,1)),.0095,'metal',gold,6,72,up=(0,0,1)); 
    for u in (0,1): tube(lambda t,u=u:A(man(u,t)),.0085,'metal',gold,6,16)
    tube(lambda t:A(man(t,.86))+A([0,0,.012]),.004,'metal',gold,5,72,up=(0,0,1))
    ms=lambda th,z,off=0:(lambda q:tuple(q))(A(man((th%(2*pi)-.16)/(2*pi-.32),(1.5-z)/.3))*1.0+A([sin(th),-cos(th),.7])*off)
    for i in range(12):
        if i!=8: decal(ms,.4+(2*pi-.8)*i/11+.05*r.random(),1.285+.012*(r.random()-.5),star(4,.3),.017+.006*r.random(),'metal',mul(gold,.8+.3*r.random()),.014,.5*(r.random()-.5))   # one star got lost
    W('chest'); torus((0,.035,1.475),.125,.045,'cloth','#1a2558',sy=.85,n=36,tw=10)
    p=Vector((0,-.225,1.385)); ell(p,(.032,.02,.032),glow('#6fdcff',1.5),'#6fdcff',16); torus(p,.036,.009,'metal',gold,'Y',n=24)
    head(c,'#deab88','#c4604c',nose=1.45,bend=.045); eyes(c,'#86b9d6','#2f5f8f','#4a342e',.165,.140,.35,.0,.24,uneven=.05); brows(c,'#eeeef2',.115,.27,.06,l=.54,n=11,lift=.05)
    ell(A(c.H)+c.R*A([0,-.83,-.54]),(.26*c.R,.15*c.R,.17*c.R),'hair','#cfcac4',14)
    beard(c,'#a9a7ad','#f7f3ea',.62,11,1.0,4,.075); mustache(c,'#ece8e0',.72,.13,droop=.42,n=4)
    W(w_beard(c)); H=A(c.H); r=random.Random(9)
    for i,x in enumerate((-.24,.22,-.08,.10,.01)):   # long strands from under the moustache
        l=1.5+.35*r.random(); lock([tuple(H+c.R*A(p)) for p in ((x*.6,-.84,-.46),(x*.95,-1.05,-.72),(x*1.0+.05*(r.random()-.5),-1.13,-1.15),(x*.5+.12*(r.random()-.5),-1.05,-.5-l))],.15*c.R,'hair',mix('#a9a7ad','#f1ece2',.35+.6*r.random()),.55,n=7,m=12)
    for i in range(9):   # loose hairs
        x=-.55+1.1*r.random(); l=1.4+1.3*r.random(); lock([tuple(H+c.R*A(p)) for p in ((x*.9,-.88,-.6),(x*1.05+.05,-1.10,-.6-l*.45),(x*.75+.35*(r.random()-.5),-1.08,-.6-l))],.045*c.R,'hair',mul('#e9e6e0',.75+.3*r.random()),.6,n=5,m=8)
    W('beard2'); H=A(c.H); torus(tuple(H+A([0,-.62*c.R-.03,-.50])),.03,.012,'metal',gold,n=20,sy=1.1); ell(tuple(H+A([0,-.62*c.R-.065,-.5])),.012,glow('#6fdcff',2),'#6fdcff',10)
    W('head'); r=random.Random(2)
    for i in range(15):
        a=pi+(-1+2*i/14)*1.95; x,y=.84*sin(a),-.9*cos(a); lock([tuple(H+c.R*A(p)) for p in ((x*.92,y*.92,.35),(x*1.08,y*1.1,-.2),(x*1.12+.05*sin(i*2),y*1.15,-.75),(x*1.0+.12*sin(i*3),y*1.25,-1.3-.25*r.random()))],.2*c.R,'hair',mul('#dedbd8',.72+.33*r.random()),.5,up=(sin(a),-cos(a),.01))
    for i in range(16):
        a=pi+(-1+2*r.random())*1.9; x,y=.93*sin(a),-1.0*cos(a); e=-1.0-.7*r.random(); lock([tuple(H+c.R*A(p)) for p in ((x,y,.25),(x*1.17,y*1.2,-.35),(x*(1.1+.25*r.random()),y*1.3,e))],.055*c.R,'hair',mul('#eceae6',.75+.3*r.random()),.6,up=(sin(a),-cos(a),.01),n=5,m=8)
    hat(c,1.95,0,1,[(0,.05,.7),(.06,.12,1.35),(.32,.2,1.85),(.85,.2,1.95)],'cloth',navy,dk,trim=gold,bandc=br,wr=.055)
    p=Vector(c.bandp(0,.5)); plate(p+Vector((0,-.012,0)),star(5,.45),.058,.008,'metal',gold,c.hM)
    for i in range(12):
        v=.2+.5*((i*.37)%1); u=(i*.19)%1; a=A(c.conep(u,v)); n_=a-A(c.conep((u+.5)%1,v)); n_/=np.linalg.norm(n_); R_=Vector((0,-1,0)).rotation_difference(Vector(n_)).to_matrix().to_4x4(); plate(a+n_*.004,star(4 if i%2 else 5,.35),.026 if i%2 else .02,.003,'metal',gold,R_)
    W('hat2'); e=Vector(c.hs[3]); plate(e+Vector((.02,0,-.045)),star(5,.45),.036,.008,'metal',gold)
    # staff
    staff_twist(c,g,.03,1.72,.024,'#6b432a','#3a2415'); top=A([g[0],g[1],1.9])
    for i in range(4):
        a=i*pi/2+.5; tube([(g[0]+.02*cos(a),g[1]+.02*sin(a),1.68),(g[0]+.11*cos(a+.3),g[1]+.11*sin(a+.3),1.80),(g[0]+.125*cos(a+.7),g[1]+.125*sin(a+.7),1.94),(g[0]+.06*cos(a+1.1),g[1]+.06*sin(a+1.1),2.07)],lambda t:.027*(1-.8*t),'wood',lambda t:mix('#6b432a','#93643c',t),8,18)
    gem(top,.052,.095,glow('#59c8ff',2.6),'#59c8ff',6); torus((g[0],g[1],1.68),.036,.011,'metal',gold,n=20); torus((g[0],g[1],.05),.03,.014,'metal',gold,n=20); torus((g[0],g[1],1.22),.031,.008,'metal',gold,n=18); torus((g[0],g[1],.84),.031,.008,'metal',gold,n=18)
    c.top=tuple(top); return c

# =================== IGNARA ===================
def ignara():
    c=C(); c.name='Ignara'; c.w=.9; c.R=.19; c.fx=.095; c.J=dict(hip=.95,spine=1.06,chest=1.2,neck=1.45,head=1.655,knee=.52)
    c.arm={'R':[(-.175,.01,1.365),(-.35,.03,1.14),(-.44,-.15,1.07)],'L':[(.175,.01,1.365),(.335,.03,1.13),(.43,-.10,.97)]}
    crim,dk,brz,blk='#a3172a','#3b0a14','#c98a45','#1d1a20'
    skin='#eeb797'
    for s in (1,-1): leg(c,s,'#2c2227','#4a2620','#241d24',.62,fs=.92,metal=brz)
    W(w_body(c)); b=surf(c,[(.84,.165),(.95,.16),(1.08,.118),(1.25,.158),(1.36,.142),(1.46,.06)],.78)
    o=[grid(lambda u,v:b(2*pi*u,.84+.6*v),40,22,'leather',blk,True,flip=True)]+[ell((s*.062,-.085,1.25),(.072,.065,.068),'leather',blk,20) for s in (1,-1)]
    # close ends for remesh
    for z,k in ((.85,.155),(1.43,.075)): o.append(ell((0,0,z),(k,k*.78,.03),'leather',blk,20))
    fuse(o,.011,'leather',lambda v:mix('#54121d',crim,ss(1.0,1.25,v.z)) if abs(v.x)<.07+.12*max(0,v.z-1.1) and v.y<0 else lin('#2a2127'),6,.5)
    for i in range(5):
        z=1.03+.035*i; tube([(-.03,-.125-.04*ss(1.0,1.2,z),z),(.03,-.125-.04*ss(1.0,1.2,z),z+.03)],.004,'metal',brz,5,4); tube([(.03,-.125-.04*ss(1.0,1.2,z),z),(-.03,-.125-.04*ss(1.0,1.2,z),z+.03)],.004,'metal',brz,5,4)
    # flame hem skirt coat, asymmetrical
    hem=lambda t:.10*abs(sin(4.5*t+.4))**.7-.05+.13*sin(t+.5)
    op=curve([(.40,.75),(.8,.45),(1.0,.22),(1.08,.18)]); f=surf(c,[(.40,.34),(.65,.27),(.88,.205),(1.0,.155),(1.08,.132)],.84,.09,8,.6,1.02)
    coat(c,f,.40,1.08,op,'cloth',lambda u,v:mix(dk,crim,ss(.05,.6,v)),hem,96,24)
    edge(c,f,.40,1.08,op,.007,'metal',brz,hem,.004,ring=False)
    H0=lambda t:A(f(op(.4)+(2*pi-2*op(.4))*t,.40+hem(op(.4)+(2*pi-2*op(.4))*t),.0)); tube(H0,.0085,glow('#ff6a14',2.5),'#ff6a14',6,130,up=(0,0,1))
    for i in range(22):
        a=op(.5)+.15+(2*pi-2*op(.5)-.3)*i/21; h_=.06+.05*((i*7)%5)/4; decal(f,a,.40+hem(a)*.75+.05,[(-.5,-.3),(-.55,.1),(-.2,.5),(-.25,.9),(.05,1.6),(.2,.8),(.5,.5),(.5,-.2),(0,-.5)],h_*.55,glow('#ff8a1f',1.2),'#ff8a1f',.006,.1*sin(i))
    c.patch(f,-1.02,.60,.042,.05,-.25,'#6e2a24','#e0b070'); c.patch(f,2.3,.62,.05,.045,.3,'#4a1c22','#e0b070')
    f2=surf(c,[(.70,.262),(.88,.215),(1.0,.165),(1.09,.14)],.85,.07,7,2,1.05); op2=curve([(.70,.95),(1.0,.55),(1.09,.5)])
    hem2=lambda t:.05*abs(sin(5*t))-.02
    coat(c,f2,.70,1.09,op2,'leather',lambda u,v:mix('#120f14','#2d2329',v),hem2,72,12); edge(c,f2,.70,1.09,op2,.006,'metal',brz,hem2,.004)
    belt(f2,1.055,.05,'leather','#53301f',.012,brz,1.1); pouch(f2,1.1,.98,.9,'leather','#5b3422',brz); flask(f2,-.95,.985,1,'#ff7a1a'); pouch(f2,-1.45,.97,.8,'leather','#4a2a1c',brz)
    # chest neck
    W('chest'); torus((0,.012,1.435),.075,.016,'leather','#3a1a1e',sy=.9,n=30); ell((0,-.066,1.418),(.02,.014,.026),glow('#ff7a1a',2),'#ff7a1a',12); torus((0,-.068,1.418),.024,.006,'metal',brz,'Y',n=18)
    for s in 'RL':
        X=sleeve(c,s,'cloth',lambda t:mix(crim,dk,t),brz,.062,.05,.066,.62,tr=.006); W(w_arm(c,s)); forearm(c,s,'leather','#2a2127',.038)
        E,w=A(c.arm[s][1]),A(c.arm[s][2])
        W('forearm.'+s); tube([w-(w-E)*.62,w-(w-E)*.05],lambda t:.050-.011*t,'leather','#3a1f1c',14,6)
        for t in (.6,.35,.08): q=w-(w-E)*t; torus(q,.0505-.011*(1-t),.005,'metal',brz,rot=Vector((0,0,1)).rotation_difference(Vector(w-E)).to_matrix().to_4x4(),n=20,tw=6)
    g=(-.485,-.22); c.grip=(g[0],g[1],1.05); hand_grip(c,'R',c.grip,'#241c22','leather',.95); hand_open(c,'L','#241c22','leather',.95)
    W('hand.L'); w=A(c.arm['L'][2])
    # pauldrons
    for s,k in (('L',1.0),('R',.8)):
        W({'upper_arm.'+s:.6,'chest':.4}); sx=1 if s=='L' else -1; S=Vector(c.arm[s][0])
        for i in range(3):
            q=S+Vector((sx*(.012+.032*i),0,.028-.04*i)); r_=(.092-.008*i)*k
            grid(lambda u,v,q=q,r_=r_:(lambda d:tuple(q+Matrix.Rotation(sx*.55,4,'Y')@d))(Vector((r_*sin(v*1.45)*sin(2*pi*u),-r_*1.05*sin(v*1.45)*cos(2*pi*u),r_*.95*cos(v*1.45)))),28,7,'metal',mix('#5d3820',brz,.5+.25*i),True,solid=.008)
            torus(q+Matrix.Rotation(sx*.55,4,'Y')@Vector((0,0,r_*.115)),r_,.006,'metal','#e8b063',rot=Matrix.Rotation(sx*.55,4,'Y'),n=28,tw=6)
        if s=='L': gem(S+Vector((.05,-.075,.05)),.018,.028,glow('#ff6a14',2),'#ff6a14')
    # short tattered cape
    def w_cp(v): k=ss(1.4,.75,v[2]); return {'chest':1-k,'hair1':0,'spine':k*.6,'hips':k*.4}
    W(w_cp); ch=lambda u:.09*abs(sin(9*u))**.8
    cp=lambda u,v:((.15+.15*v)*sin(pi*(u-.5)*1.25)*1.05,.075+.17*v*(.6+.4*cos(pi*(u-.5)))+.05*cos(pi*(u-.5))+.02*v*sin(22*u),1.415-v*(.72-ch(u)))
    grid(cp,48,18,'cloth',lambda u,v:mix(crim,dk,v),solid=.012); tube(lambda t:A(cp(t,1)),.007,glow('#ff6a14',2.5),'#ff6a14',6,80,up=(0,0,1))
    head(c,skin,'#d9705c',True,.92,.8,.02); eyes(c,'#d9932f','#7d3410','#3a1a16',.195,.172,.36,-.04,.20,fem=True,uneven=.06); brows(c,'#8a3018',.052,.275,.22,l=.44,x0=.15,n=10,lift=.05)
    H=A(c.H); R=c.R; W('head')
    # mouth: closed half smile, pulled up on one side
    lipc='#b4574e'; ml=lambda x:-.545+.10*x+1.15*x*x-.012*math.exp(-(x/.03)**2)
    def lip(z0,h,bow,k):
        def g(u,v):
            x=.02+(-1+2*u)*.185; e=max(0,1-(-1+2*u)**2)**.6; z=ml(x)+(z0+h*v)*e*(1-bow*math.exp(-((x-.02)/.035)**2)*v); return on(c,x,z,.006+k*e*sin(pi*min(1,.12+.88*v)))
        grid(g,22,6,'face',lambda u,v:mix(mix(skin,lipc,.85 if k>.03 else 1),skin,max(ss(.72,1,v),ss(.80,1,abs(2*u-1))*.8)),flip=h<0)
    lip(.0,.052,.28,.030); lip(.0,-.070,0,.040)
    tube([on(c,x,ml(x),.022) for x in (-.18,-.12,-.05,.02,.09,.16,.222)],lambda t:.0095*R*(.5+.7*sin(pi*t)),'eye','#5e2422',5,14)
    # hair
    W(w_hair(c)); c.hz=c.J['head']-3.0*R; r=random.Random(4)
    ell(H+A([0,.05*R,.12*R]),(.94*R,.97*R,1.05*R),'hair','#7e1d0c',28,lambda d:Vector((d.x*.94*R,(d.y if d.y>-.35 else -.35)*.98*R,(d.z if d.z>-.6 else -.6)*1.06*R)))
    for q in range(3):
        for i in range(17-2*q):
            N=16-2*q; a=pi+(-1+2*i/N)*(2.0-.25*q); x,y=sin(a),-cos(a); l=(2.2+.9*r.random())*(1-.18*q); wv=.14*r.random()+.08; ph=r.random()*6
            pts=[(x*.86,y*.88,.45),(x*1.08,y*1.05,-.1)]+[(x*(1.12+.25*t)+wv*sin(ph+6*t),y*(1.1+.3*t*(1 if y>0 else .2))+wv*.6*cos(ph+5*t)+.06*q,-.1-l*t) for t in (.35,.7,1)]
            k=lin(('#b03a16','#bf4519','#a23312','#c9521f')[(i*3+q)%4]); e=lin('#e89a3c'); d_=.75+.4*r.random(); pr=curve([(0,.7),(.35,1),(.8,.65),(1,.03)]); wd=(.19+.05*r.random())*R
            tube([tuple(H+R*A(p)) for p in pts],lambda t:wd*pr(t),'hair',lambda t:tuple(k[j]*d_*(1-ss(.55,1,t))+e[j]*ss(.55,1,t) for j in range(3)),7,14,.45,up=(x,y,.01),ridge=.08)
    for i in range(22):   # flyaway strands
        a=pi+(-1+2*r.random())*2.2; x,y=sin(a),-cos(a); l=1.2+1.6*r.random(); lock([tuple(H+R*A(p)) for p in ((x*.95,y*.97,.35),(x*1.22,y*1.2,-.25),(x*(1.25+.35*r.random())+.1*sin(i),y*1.35,-.25-l))],.042*R,'hair',mul('#cf5a24',.7+.5*r.random()),.6,up=(x,y,.01),n=5,m=9)
    for s in (1,-1):   # fringe
        for (x0,x1,z1,w_) in ((.1,.52,.12,.17),(.0,.66,-.12,.17),(.25,.80,-.5,.15),(.4,.88,-1.0,.14)):
            if s<0 and x0==0: continue
            lock([tuple(H+R*A(p)) for p in ((s*x0-.05,-.80,.72),(s*(x0+x1)/2-.03,-.98,.50),(s*x1,-.86+.25*(x1>.7),(z1+.5)/2),(s*x1*1.02,-.72+.25*(x1>.7),z1))],w_*R*(1 if s>0 else .88),'hair','#c4481f' if s>0 else '#cc4e22',.4)
    lock([tuple(H+R*A(p)) for p in ((.12,-.86,.66),(.02,-1.07,.42),(-.13,-1.05,.17),(-.10,-1.04,.06))],.05*R,'hair','#d4551f',.5,n=6)
    hat(c,2.05,0,1,[(0,.06,.65),(-.05,.2,1.25),(-.3,.4,1.75),(-.75,.5,1.95)],'cloth','#2a2026','#141014',tilt=-.2,z=.45,bandc='#6b1422',wr=.06,curl=.16,edgefn=lambda a:.05*sin(5*a)+.05*abs(sin(8*a+1)),r0=1.0)
    W('head'); tube(lambda t:A(c.brimp(2*pi*t,1.0,0)),.034*R,glow('#ff6a14',2.5),'#ff6a14',6,90)
    for i in range(34):
        a=2*pi*i/34+.1*sin(i*3); h_=.045+.075*((i*5)%7)/6; p=A(c.brimp(a,.99)); o=A([sin(a),-cos(a),0]); lock([p-A([0,0,.01]),p+o*.02+A([0,0,h_*.5]),p+o*.0+A([.03*sin(i*2),0,h_])],.017,glow('#ffa32e' if i%3 else '#ff5a10',2.2),'#ff8f24',.7,up=tuple(o+A([0,0,.01])),n=6,m=6,base=.8,peak=.25)
    p=Vector(c.bandp(0,.5)); gem(p+Vector((0,-.012,0)),.026,.04,glow('#ff6a14',2.2),'#ff6a14',6); torus(p+Vector((0,-.008,0)),.034,.008,'metal',brz,'Y',n=20)
    # staff
    W('hand.R'); tube([(g[0],g[1],.02),(g[0],g[1],1.72)],.0155,'metal','#3b3438',10,3)
    for i in range(2): tube(lambda t,i=i:A([g[0]+.019*cos(26*t+i*pi),g[1]+.019*sin(26*t+i*pi),.1+1.58*t]),.0065,'metal','#6b4a35',5,90)
    for z in (.04,.86,1.22,1.7): torus((g[0],g[1],z),.024,.011,'metal',brz,n=18)
    gem((g[0],g[1],.0),.02,.05,'metal',brz)
    for i in range(6):
        a=i*pi/3; tube([(g[0]+.02*cos(a),g[1]+.02*sin(a),1.70),(g[0]+.085*cos(a),g[1]+.085*sin(a),1.79),(g[0]+.08*cos(a),g[1]+.08*sin(a),1.93),(g[0]+.115*cos(a),g[1]+.115*sin(a),2.03)],lambda t:.012*(1.1-.75*t),'metal',brz if i%2 else '#4a4044',7,14)
    torus((g[0],g[1],1.93),.082,.008,'metal',brz,n=28); ell((g[0],g[1],1.84),(.05,.05,.055),glow('#ff5a0c',3),'#ff5a0c',16)
    for i in range(7):
        a=i*2.4; k=.028*(i>0); lock([(g[0]+k*cos(a),g[1]+k*sin(a),1.83),(g[0]+k*1.7*cos(a+.4),g[1]+k*1.7*sin(a+.4),1.93),(g[0]+k*.9*cos(a+1),g[1]+k*.9*sin(a+1),2.0+.12*((i*3)%4)/3+.03*(i==0))],.036,glow('#ffb52e' if i%2 else '#ff7a18',3),'#ff9a24',.8,n=7,m=9,base=.7)
    c.top=(g[0],g[1],1.9); c.bz=c.J['head']-.3; return c

# =================== MOOSBART ===================
def leaf(p,n,d,s,col,mat='moss',curl=.25):
    p,n,d=A(p),A(n),A(d); n=n/np.linalg.norm(n); d=d-n*(d@n); d/=np.linalg.norm(d)+1e-9; x=np.cross(d,n)
    L=[(0,0,0),(.38,.35,.03),(.42,.6,0),(0,1,-curl),(-.42,.6,0),(-.38,.35,.03),(0,.5,.14)]
    V=[p+s*(x*a+d*b+n*e) for a,b,e in L]; k=lin(col); mesh(V,[(6,0,1),(6,1,2),(6,2,3),(6,3,4),(6,4,5),(6,5,0)],lambda i:tuple(q*(1.25 if i==6 else .8 if i==0 else 1) for q in k),mat,None,True)
def dry(r,col,k):
    """now and then a leaf has turned"""
    q=r.random(); return col if q>k else mix(col,('#b98a35','#8f5a2a','#c9b04a')[int(q*997)%3],.75)
def shroom(p,n,s,cap,W_=None):
    p,n=A(p),A(n)/np.linalg.norm(n); X=Vector((0,0,1)).rotation_difference(Vector(n)).to_matrix().to_4x4()
    tube([p-n*.3*s,p+n*.8*s],lambda t:s*(.28-.06*t),'cloth','#efe3c8',7,3)
    q=Vector(p+n*.75*s); ell(q,1,'gloss',cap,14,lambda d:Vector((d.x*s*.75,d.y*s*.75,max(-.12,d.z)*s*.62)),X)
    for i in range(4): a=i*1.6; d=X@Vector((sin(a)*.42,-cos(a)*.42,.47)); ell(Vector(p+n*.75*s)+d*s,s*.11,'cloth','#fff6e6',6)
def flower(p,n,s,col):
    p,n=A(p),A(n)/np.linalg.norm(n); X=Vector((0,-1,0)).rotation_difference(Vector(n)).to_matrix().to_4x4()
    for i in range(5): a=2*pi*i/5; ell(Vector(p)+X@Vector((sin(a)*s*.6,0,cos(a)*s*.6)),(s*.42,s*.42,s*.42),'cloth',col,8,lambda d:Vector((d.x*s*.42,d.y*s*.14,d.z*s*.42)),X)
    ell(Vector(p)+Vector(n)*s*.12,s*.3,'cloth','#ffcf3a',8)
def moosbart():
    c=C(); c.name='Moosbart'; c.w=1.55; c.R=.27; c.fx=.16; c.J=dict(hip=.5,spine=.6,chest=.72,neck=.93,head=1.12,knee=.27)
    c.arm={'R':[(-.30,.0,.86),(-.47,.02,.68),(-.55,-.17,.66)],'L':[(.30,.0,.86),(.49,.02,.68),(.57,-.13,.56)]}
    bk,dk,rope,gr='#6b4a30','#3a2618','#c9a566','#5d8a2f'; skin='#eab38c'
    for s in (1,-1): leg(c,s,'#8a5c38' if s<0 else '#80532f','#573620','#4a3524',.2 if s>0 else .185,fs=1.45,metal='#a8854a',cuff=False)
    W(w_body(c)); op=lambda z:.0
    hem=lambda t:.018*sin(9*t)+.022*abs(sin(6.5*t)); f=surf(c,[(.17,.41),(.35,.40),(.52,.37),(.72,.355),(.86,.29),(.95,.15)],.86,.045,11,.4,.52)
    grid(lambda u,v:f(2*pi*u,.17+.78*v+hem(2*pi*u)*(1-v)**4,.006*sin(40*u*pi+6*v)),88,34,'wood',lambda u,v:mix(dk,bk,ss(0,.5,v)),True,solid=.016,flip=True)
    opf=curve([(.17,.55),(.45,.4),(.6,.3),(.9,.2)]); f2=lambda th,z,off=0:f(th,z,off+.022)
    coat(c,f2,.21,.9,opf,'cloth',lambda u,v:mix('#4b3422','#7d5838',v),lambda t:.03*abs(sin(7*t)),88,22)
    edge(c,f2,.21,.9,opf,.010,'moss',gr,lambda t:.03*abs(sin(7*t)),.004)
    r=random.Random(8)
    for i in range(46):
        a=opf(.25)+(2*pi-2*opf(.25))*i/45; z=.235+.03*abs(sin(7*a)); p=f2(a,z,.012); leaf(p,(sin(a),-cos(a),.15),(.4*sin(i*5),0,-1),.05+.02*r.random(),mix('#3f6b22','#8fb944',r.random()))
    c.patch(f2,.92,.66,.062,.055,.2,'#8a6a3c','#e0d0a0'); c.patch(f2,-1.12,.33,.058,.05,-.3,'#5d6b34','#e0d0a0'); c.patch(f2,2.4,.62,.075,.065,.15,'#7a5a46','#e0d0a0'); c.patch(f2,-2.3,.36,.06,.06,-.2,'#8a6a3c','#e0d0a0')
    # rope belt
    for i in range(2): tube(lambda t,i=i:(lambda th:A(f(th,.52+.011*cos(38*th/2+i*pi),.04+.011*sin(38*th/2+i*pi))))(2*pi*t),.0135,'cloth',rope,7,170,up=(0,0,1))
    p=A(f(.05,.52,.065)); ell(p,.034,'cloth',rope,14)
    for s,l in ((-1,.2),(1,.16)):
        for i in range(2): tube(lambda t,i=i:p+A([s*(.02+.05*t)+.008*cos(22*t+i*pi),-.012*sin(pi*t)+.008*sin(22*t+i*pi),-l*t]),.009,'cloth',rope,6,24)
        e=p+A([s*.07,0,-l]); ell(e,(.017,.017,.022),'cloth',mul(rope,.8),10)
    pouch(f2,.75,.45,1.5,'leather','#7a4d2b','#c9a566'); flask(f2,-.6,.44,1.35,'#ff8a2a'); flask(f2,-.95,.44,1.25,'#3fd0c0'); pouch(f2,-1.4,.44,1.3,'leather','#6d4427','#c9a566')
    for s in 'RL':
        sleeve(c,s,'cloth',lambda t:mix('#7d5838','#4b3422',t),gr,.115,.105,.135,.83,'#2a1c12','moss',.013); forearm(c,s,'skin',skin,.055)
    g=(-.60,-.27); c.grip=(g[0],g[1],.655); hand_grip(c,'R',c.grip,skin,'skin',1.35); hand_open(c,'L',skin,'skin',1.35)
    # moss collar
    W(w_cape(c)); 
    for i in range(70):
        a=2*pi*r.random(); k=r.random(); rr=.2+.15*k; p=(rr*sin(a),-rr*.82*cos(a),.955-.10*k**1.5); leaf(p,(sin(a)*.6,-cos(a)*.6,1),(sin(a)+.5*r.random()-.25,-cos(a),-.6),.085+.04*r.random(),mix('#2f5a1c','#86b03c',r.random()))
    torus((0,.01,.93),.235,.05,'moss','#3d6a24',sy=.86,n=40,tw=8)
    head(c,skin,'#cf5f48',nose=1.8,ears=1.25,bend=-.04); eyes(c,'#93b45a','#3f6a2e','#43301f',.175,.160,.36,.0,.13,smile=.20,uneven=-.05); brows(c,'#4f7a2a',.12,.30,-.05,'moss',.5,n=9,lift=-.05)
    # moss beard
    c.bz=c.J['head']-.50; H=A(c.H); R=c.R; W(w_beard(c))
    def bv(u,v): 
        a=-pi/2*1.12+pi*1.12*u; k=(1-v**2.2)**.6; return A([(.84-.08*v)*R*sin(a)*(k*.95+.02),(-.66*cos(a)*(.75+.35*sin(pi*min(1,v*1.2)))-.24)*R,H[2]+(-.30+.42*abs(sin(a))**3*(1-v))*R-v*(.46-.18*abs(sin(a))**2)])
    grid(lambda u,v:tuple(bv(u,v)),34,18,'moss',lambda u,v:mix('#4d7a28','#2c5219',.5+.5*sin(19*u+13*v)),solid=.02,flip=True)
    def bn(u,v): e=.01; q=np.cross(bv(u+e,v)-bv(u-e,v),bv(u,v-e)-bv(u,v+e)); q/=np.linalg.norm(q)+1e-9; return q if q[1]<0 or True else q
    sgn=1 if bn(.5,.4)[1]<0 else -1
    for i in range(330):
        u,v=.03+.94*r.random(),.02+.93*r.random()**.9; n_=sgn*bn(u,v); leaf(bv(u,v)+n_*.004,n_+A([0,0,.35]),(1.2*(u-.5)+1.1*(r.random()-.5),0,-1),.050+.050*r.random(),dry(r,mix('#33601f','#98ba4c',r.random()**1.3),.09),curl=-.15)
    for i,(u,v,s_,cl) in enumerate(((.3,.35,.04,'#d8452e'),(.68,.52,.045,'#d8452e'),(.47,.72,.034,'#e8902e'),(.8,.25,.032,'#e8902e'),(.2,.12,.032,'#d8452e'))): n_=sgn*bn(u,v); shroom(bv(u,v)+n_*.012,n_+A([0,0,.6]),s_,cl)
    for u,v,s_,cl in ((.42,.3,.026,'#fff'),(.58,.2,.026,'#ff9ac0'),(.36,.58,.028,'#ff9ac0'),(.6,.78,.026,'#ffffff'),(.78,.45,.024,'#b99aff'),(.23,.3,.024,'#b99aff')):
        n_=sgn*bn(u,v); flower(bv(u,v)+n_*.032,n_,s_,'#ffffff' if cl=='#fff' else cl)
    mustache(c,'#5f8a2c',.74,.17,'moss',.22,2)
    for s in (1,-1):
        for i in range(34):
            t=r.random(); x=(.08+.66*t); p=H+R*A([s*x,-1.10+.24*t+.06*r.random(),-.36-.30*t**1.4-.13*r.random()+.10*r.random()]); leaf(p,(s*.5*t+.5*(r.random()-.5),-1,.35+.5*(r.random()-.5)),(s*1,0,-.75+1.1*(r.random()-.5)),.045+.035*r.random(),dry(r,mix('#5f8f2c','#a5c455',r.random()),.06),curl=-.1)
        for i in range(11):
            t=i/10; q=on(c,s*(.12+.5*t),.28+(.025 if s<0 else -.02)+.07*sin(pi*t)+.05*(r.random()-.5),.10); leaf(q,(s*.3,-1,.3+.5*(r.random()-.5)),(s,0,.75-1.2*t+.7*(r.random()-.5)),.038+.026*r.random(),mix('#4f7a2a','#86b03c',r.random()))
    W('head')
    for i in range(80):
        a=pi+(-1+2*r.random())*1.95; z=.35-1.2*r.random(); p=H+R*A([.95*sin(a),-1.0*cos(a),z]); leaf(p,(sin(a),-cos(a),.2),(.3*r.random(),0,-1),.095+.04*r.random(),mix('#2f5a1c','#7fa93a',r.random()))
    ell(H+A([0,.12*R,-.05*R]),(.88*R,.88*R,.95*R),'moss','#355d20',24)
    # leaf hat
    st=lambda u,v:mix('#4a7a26','#a4c552',ss(.2,.8,.5+.5*sin(2*pi*(u*3+v*7))))
    hat(c,1.85,0,1,[(0,.02,.55),(-.12,.05,1.1),(-.55,.05,1.5),(-1.05,.0,1.35),(-1.1,-.02,.95),(-.8,-.02,.9)],'moss','#5f9130','#2f5a1c',tilt=-.17,z=.42,wr=.03,curl=.10,stripe=st,trim='#3b6420',tmat='moss',edgefn=lambda a:.09*sin(4*a+.4)+.03*sin(11*a),r0=1.0)
    W('head')
    for i in range(14): a=2*pi*i/14; tube(lambda t,a=a:A(c.brimp(a+.12*t,.12+.84*t,.03)),lambda t:.012*(1-.7*t),'moss','#a9c95a',5,10)
    # band of vine + mushrooms + flowers
    W('head')
    for i in range(3): tube(lambda t,i=i:(lambda u:A(c.conep(u%1,.035+.012*sin(10*pi*t+i*2.1)))+A([sin(2*pi*t),-cos(2*pi*t),0])*.012)(t),.011,'wood','#7a5a34',6,60)
    for i in range(20): a=2*pi*i/20; p=A(c.conep(i/20,.05))+A([sin(a),-cos(a),0])*.02; leaf(p,(sin(a),-cos(a),.4),(sin(3*i),cos(2*i),.8),.075,'#8fb944' if i%2 else '#46761f')
    for a,s_,cl in ((.55,.058,'#d8452e'),(.85,.042,'#d8452e'),(-.7,.045,'#e8902e')): p=A(c.brimp(a,.42,.12)); shroom(p,(sin(a)*.3,-cos(a)*.3,1),s_,cl)
    for a,s_,cl in ((.2,.036,'#ffffff'),(-.35,.034,'#ff9ac0'),(1.25,.032,'#b99aff')): p=A(c.conep(a/2/pi%1,.055)); flower(p+A([sin(a),-cos(a),.1])*.028,(sin(a),-cos(a),.2),s_,cl)
    # root staff with spiral
    staff_twist(c,g,.03,1.28,.027,'#8a6238','#4b3119',3,8); W('hand.R')
    def sp(t): a=-pi/2+ t*4.6*pi/2.2; k=.155*(1-.62*t); return A([g[0]-.01+k*cos(a),g[1]+.02*sin(5*t),1.44+k*sin(a)])
    q0=sp(0); tube(lambda t:sp(t),lambda t:.030*(1-.72*t),'wood',lambda t:mix('#8a6238','#5a3c20',.5+.5*sin(20*t)),9,48); tube([(g[0],g[1],1.24),tuple(q0)],.031,'wood','#8a6238',9,5)
    top=(g[0]-.005,g[1]-.01,1.45); ell(top,(.044,.044,.054),glow('#7dff5a',2.6),'#7dff5a',18)
    for i in range(26):
        t=(i%13)/13; p=sp(t) if i<13 else A([g[0]+.03*cos(i*2),g[1]+.03*sin(i*2),.3+.9*t]); a=i*2.4; leaf(p,(cos(a),-1,.3),(cos(a),0,sin(a)+.6),.06+.02*(i%3),'#8fc244' if i%2 else '#4f8a2a')
    tube(lambda t:A([g[0]+.036*cos(20*t),g[1]+.036*sin(20*t),.12+1.1*t]),.007,'moss','#6fa034',5,80)
    shroom((g[0]+.03,g[1]-.02,.42),(1,-.4,.8),.036,'#d8452e'); flower((g[0],g[1]-.045,1.17),(0,-1,.2),.03,'#ff9ac0')
    c.top=top; return c
