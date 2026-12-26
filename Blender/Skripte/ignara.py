from figur import *
import os
# =================== IGNARA (fire witch) ===================
# ---------- small tools ----------
def V(*a): return np.array(a,float)
def un(v): v=np.array(v,float); return v/(np.linalg.norm(v)+1e-12)
def rot_to(d): return Vector((0,0,1)).rotation_difference(Vector(un(d))).to_matrix().to_4x4()
def basis(x,y,z): return Matrix(((x[0],y[0],z[0]),(x[1],y[1],z[1]),(x[2],y[2],z[2]))).to_4x4()
def wrap(th): return (th+pi)%(2*pi)-pi
def mats():
    def cp(src,name,bump=None,metal=None,rough=None):
        m=G.mats[src].copy(); m.name=name; G.mats[name]=m
        for n in m.node_tree.nodes:
            if n.type=='BUMP' and bump is not None: n.inputs['Strength'].default_value=bump
            if n.type=='BSDF_PRINCIPLED' and metal is not None: n.inputs['Metallic'].default_value=metal
    cp('skin','fein_skin'); cp('skin','fein_lip'); cp('metal','iron',bump=.7); cp('metal','brass',bump=.04)
def glow(c,s=1.0):
    s=min(s,1.0); n='glow_%s_%s'%(c,s)
    if n not in G.mats:
        mt=bpy.data.materials.new(n)
        try: mt.use_nodes=True
        except Exception: pass
        b=next(x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); l=(*lin(c),1); w=c=='#ffffff'
        b.inputs['Base Color'].default_value=l if w else (*[x*.25 for x in lin(c)],1); b.inputs['Emission Color'].default_value=l; b.inputs['Emission Strength'].default_value=s; b.inputs['Roughness'].default_value=.6
        G.mats[n]=mt
    return n
def tears(seed,n,amp,pw=2.2,small=.012):
    r=random.Random(seed); ks=sorted(r.random() for _ in range(n)); vs=[r.random()**pw for _ in ks]; ks=ks+[ks[0]+1]; vs=vs+[vs[0]]; sm=[r.random() for _ in range(97)]
    def f(th):
        x=(th%(2*pi))/(2*pi)
        if x<ks[0]: x+=1
        i=max(j for j in range(n) if ks[j]<=x); t=(x-ks[i])/(ks[i+1]-ks[i]+1e-9); return amp*(vs[i]*(1-t)+vs[i+1]*t)+small*sm[int(x*97*3)%97]
    return f
def sheet(f,nu,nv,mat,col,closed=False,solid=0,flip=False,mask=None,uvs=(4,4),jitter=True):
    """grid with optional face mask(u,v)->bool (real holes)"""
    P=[];UV=[];CC=[]; cu=nu if closed else nu+1
    for j in range(nv+1):
        for i in range(cu):
            u,v=i/nu,j/nv; P.append(tuple(f(u,v))); UV.append((u*uvs[0],v*uvs[1])); CC.append(lin(col(u,v)) if callable(col) else lin(col))
    F=[]
    for j in range(nv):
        for i in range(nu):
            if mask and not mask((i+.5)/nu,(j+.5)/nv): continue
            a=j*cu+i; b=j*cu+(i+1)%cu; F.append((a,b,b+cu,a+cu))
    if mask:   # ragged outline: jitter the vertices on hole borders
        kept={((q[0]%cu),q[0]//cu) for q in F}
        for j in range(1,nv if jitter else 0):
            for i in range(cu):
                if not closed and i in (0,nu): continue
                st=[(((i+di)%nu if closed else i+di),j+dj) in kept for di in (-1,0) for dj in (-1,0)]
                if any(st) and not all(st): rr=random.Random(i*131+j*7); P[j*cu+i]=tuple(f((i+rr.uniform(-.45,.45))/nu,(j+rr.uniform(-.45,.45))/nv))
        used=sorted({k for q in F for k in q}); ix={k:i for i,k in enumerate(used)}
        P=[P[k] for k in used]; UV=[UV[k] for k in used]; CC=[CC[k] for k in used]; F=[tuple(ix[k] for k in q) for q in F]
    return mesh(P,F,lambda i:CC[i],mat,UV,True,solid,flip)
def jag(seed,n,amp,lo=-1,hi=1,pw=1):
    r=random.Random(seed); vals=[r.uniform(lo,hi) for _ in range(n)]
    def f(th):
        x=(th%(2*pi))/(2*pi)*n; i=int(x)%n; t=x-int(x); return amp*(vals[i]*(1-t)+vals[(i+1)%n]*t)**pw
    return f
def frame_on(f,th,z,off=0):
    p=V(*f(th,z,off)); e=2e-3; tx=un(V(*f(th+e,z,off))-p); tz=un(V(*f(th,z+e,off))-p); n=un(np.cross(tx,tz)); return p,tx,tz,n
def band_on(f,path,w,off,mat,col,solid=.004,n=40,bul=.002,nv=3):
    """strap following surface f along path t->(th,z); w = width"""
    def g(u,v):
        th,z=path(u); e=1e-3; t0,z0=path(max(0,u-e)); t1,z1=path(min(1,u+e)); r=math.hypot(*f(th,z,0)[:2])+1e-6
        d=un(V((t1-t0)*r,z1-z0)); q=(v-.5)*w; return f(th-d[1]*q/r,z+d[0]*q,off+bul*sin(pi*v))
    return sheet(g,n,nv,mat,col,False,solid)
def seg(pts): # piecewise linear path in (th,z)
    pts=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0)*[.15,1],axis=1))]; d/=d[-1]
    return lambda t:(float(np.interp(t,d,pts[:,0])),float(np.interp(t,d,pts[:,1])))
def hoop(cen,R,w,mat,col,axis=(0,0,1),sx=1,sy=1,n=28,solid=.005,bul=.002,flare=0):
    X=rot_to(axis); cen=Vector(cen)
    def f(u,v): a=2*pi*u; k=R+bul*sin(pi*v)+flare*v; return tuple(cen+X@Vector((k*sin(a)*sx,-k*cos(a)*sy,(v-.5)*w)))
    sheet(f,n,3,mat,col,True,solid); return X
def buckle(p,tx,tz,n,w,h,r,col='#b58a3e',mat='brass',tongue=True):
    p=A(p)+A(n)*r*.6; cs=[p+A(tx)*a*w+A(tz)*b*h for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4):
        a,b=cs[i],cs[(i+1)%4]; d=un(b-a); tube([a-d*r*.8,b+d*r*.8],r,mat,col,6,1,up=tuple(n))
    if tongue: tube([p-A(tx)*w,p+A(tx)*w*1.05+A(n)*r*.5],r*.75,mat,col,6,1,up=tuple(n))
def stud(p,r,col='#c09548',mat='brass'): ell(tuple(p),r,mat,col,6)
def prism(pts,zb,zt,mat,col,inset=.9):
    """closed extruded outline (CCW seen from above); zb,zt functions of (x,y)"""
    n=len(pts); cx=sum(p[0] for p in pts)/n; cy=sum(p[1] for p in pts)/n
    P=[(x,y,zb(x,y)) for x,y in pts]+[(x,y,zt(x,y)-.004) for x,y in pts]+[(cx+(x-cx)*inset,cy+(y-cy)*inset,zt(x,y)) for x,y in pts]+[(cx,cy,zb(cx,cy)),(cx,cy,zt(cx,cy))]
    F=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[(i+n,(i+1)%n+n,(i+1)%n+2*n,i+2*n) for i in range(n)]+[(i+2*n,(i+1)%n+2*n,3*n+1) for i in range(n)]+[((i+1)%n,i,3*n) for i in range(n)]
    return mesh(P,F,col,mat,None,True)
def flame(p,h,w,col='#ff5a00',lean=(0,0,0),seed=0,n=5,st=1.0):
    r=random.Random(seed); p=A(p); L=A(lean); ph=r.random()*6; pr=curve([(0,.5),(.22,1),(.65,.55),(1,.03)])
    pts=[p+V(0,0,-.12*h),p+L*.25+V(.14*w*sin(ph),.14*w*cos(ph),.3*h),p+L*.6+V(-.16*w*sin(ph+1),-.12*w*cos(ph),.68*h),p+L+V(.1*w*sin(ph+2),.05*w,h)]
    up=un(np.cross(V(0,0,1)+L,V(sin(ph*3),cos(ph*3),0))); tube(pts,lambda t:w*.5*pr(t),glow(col,st),col,n,6,1,up=tuple(up))
def sculpt(o,fn):
    for v in o.data.vertices: v.co=v.co+fn(v.co)
    o.data.update()
# ---------- weights ----------
def w_torso(c):
    J=c.J
    def f(v):
        z=v[2]; a=ss(J['hip'],J['spine'],z); b=ss(J['spine'],J['chest'],z); n=ss(1.455,1.52,z); h=ss(1.53,1.58,z)
        return {'hips':1-a,'spine':a*(1-b),'chest':a*b*(1-n),'neck':a*b*n*(1-h),'head':a*b*n*h}
    return f
def w_up(c):
    base=w_torso(c); arm={s:w_arm(c,s) for s in 'RL'}
    def f(v):
        x,y,z=v[0],v[1],v[2]; d=base(v); s='L' if x>0 else 'R'; S,E=A(c.arm[s][0]),A(c.arm[s][1]); u=un(E-S)
        t=float((A((x,y,z))-S)@u); wx=c.wx(min(z,1.43)); k=ss(-.05,.04,t)*ss(wx-.005,wx+.03,abs(x))*ss(1.53,1.47,z)
        if k<=0: return d
        d={q:w*(1-k) for q,w in d.items()}
        for q,w in arm[s]((x,y,z)).items(): d[q]=d.get(q,0)+w*k
        return d
    return f
def w_legs(c):
    J=c.J
    def f(v):
        x,y,z=v[0],v[1],v[2]; L=ss(-.03,.03,x); a=ss(J['hip']+.03,J['hip']-.13,z); k=ss(J['knee']+.05,J['knee']-.05,z); ft=ss(.15,.08,z); d={'hips':1-a}
        for s,w in (('L',L),('R',1-L)): d['thigh.'+s]=a*(1-k)*w; d['shin.'+s]=a*k*(1-ft)*w; d['foot.'+s]=a*k*ft*w
        return d
    return f
def w_skirt(c):
    t=w_torso(c); h=c.J['hip']
    def f(v):      # Rock folgt den Beinen eng, damit die Hose beim Laufen nicht durchsticht
        x,y,z=v[0],v[1],v[2]
        if z>=h: return t(v)
        a=ss(h,h-.22,z)*.94; b=.045+.075*ss(-.02,.12,y); L=ss(-b,b,x); return {'hips':1-a,'thigh.L':a*L,'thigh.R':a*(1-L)}
    return f
# ---------- surfaces ----------
def make_T(c):
    wx=curve([(.84,.150),(.93,.168),(1.0,.160),(1.10,.125),(1.17,.112),(1.25,.127),(1.33,.145),(1.40,.150),(1.44,.135),(1.475,.075),(1.50,.05)])
    df=curve([(.84,.10),(.93,.105),(1.0,.098),(1.10,.085),(1.17,.082),(1.25,.094),(1.33,.103),(1.40,.092),(1.44,.075),(1.475,.05),(1.5,.045)])
    db=curve([(.84,.115),(.93,.125),(1.0,.11),(1.10,.085),(1.17,.08),(1.25,.09),(1.33,.098),(1.40,.095),(1.44,.085),(1.475,.055),(1.5,.048)])
    cy=curve([(.84,.01),(1.17,.0),(1.33,.012),(1.45,.02),(1.5,.02)]); c.wx=wx; c.cy=cy
    def f(th,z,off=0):
        s,c_=sin(th),cos(th); e=.85; x=(wx(z)+off)*math.copysign(abs(s)**e,s); d=(df(z) if c_>0 else db(z))+off; y=cy(z)-d*math.copysign(abs(c_)**e,c_)
        if c_>0: y-=.040*math.exp(-((z-1.322)/.056)**2)*sum(math.exp(-((x-q*.068)/.054)**2) for q in (1,-1))
        return (x,y,z)
    return f
def make_S(c):
    rx=curve([(.08,.53),(.2,.50),(.4,.40),(.6,.295),(.8,.218),(.93,.186),(1.0,.173),(1.1,.138),(1.22,.127)])
    rf=curve([(.08,.34),(.2,.325),(.4,.265),(.6,.20),(.8,.152),(.93,.122),(1.0,.111),(1.1,.097),(1.22,.094)])
    rb=curve([(.08,.47),(.2,.44),(.4,.345),(.6,.24),(.8,.175),(.93,.142),(1.0,.124),(1.1,.097),(1.22,.092)])
    def f(th,z,off=0):
        s,c_=sin(th),cos(th); q=ss(1.02,.25,z); bk=ss(.3,-.5,c_); k=1+q*((.055+.05*bk)*sin(9*th+.6)+.035*sin(15*th+2+3*z)+.03*sin(5*th+7*z)+.05*bk*sin(6*th+1.3))
        e=.9; x=(rx(z)*k+off)*math.copysign(abs(s)**e,s); d=(rf(z) if c_>0 else rb(z))*k+off; y=c.cy(z)-d*math.copysign(abs(c_)**e,c_); return (x,y,z)
    return f
# ---------- legs / boots ----------
def legs(c,pant):
    T=c.T; fx=c.fx; W(w_legs(c))
    o=[sheet(lambda u,v:T(2*pi*u,.90+.18*v),40,8,'cloth',pant,True),ell((0,.008,.915),(.162,.112,.075),'cloth',pant,20),ell((0,.0,1.07),(.12,.08,.02),'cloth',pant,16)]
    rr=curve([(0,.094),(.22,.087),(.5,.060),(.56,.058),(.72,.060),(1,.043)])
    for s in (1,-1):
        o.append(tube([(s*.082,.006,.96),(s*.104,-.004,.74),(s*fx*.97,-.012,.51),(s*fx,.008,.36),(s*fx,.012,.12)],lambda t:rr(t),'cloth',pant,14,26))
        o.append(ell((s*fx*.97,-.03,.505),(.045,.04,.05),'cloth',pant,12)); o.append(ell((s*.05,.004,.875),(.06,.075,.07),'cloth',pant,12))
    fuse(o,.0105,'cloth',lambda v:mul(pant,.85+.25*ss(.4,1.0,v.z)),9,.3)
def foot_outline(n=36,k=1,y0=-.18,y1=.082,sg=1):
    P=[]
    for i in range(n):
        a=2*pi*i/n; s_,c_=sin(a),cos(a); ym=-.052; y=ym+(ym-y0)*(-c_) if c_>0 else ym+(y1-ym)*(-c_)
        w=(.052 if c_>0 else .044); x=w*math.copysign(abs(s_)**(.75 if c_>0 else .85),s_)
        if c_>0: x*=1-.25*c_**3; x+=sg*.007*c_**2      # tapered toe, slightly inward
        P.append((x*k,ym+(y-ym)*k))
    return P
def boot(c,s,bc,brown,brz):
    L='L' if s>0 else 'R'; M0=G.M.copy(); G.M=Matrix.Translation((s*c.fx,0,0))@Matrix.Rotation(s*.2,4,'Z')
    wt=lambda v:(lambda a:{'shin.'+L:1-a,'foot.'+L:a})(ss(.16,.08,v[2])); W(wt)
    rr=curve([(0,.044),(.12,.043),(.3,.047),(.62,.056),(1,.058)])
    def rs(t): z=.07+.39*t; return rr(t)*(1+.05*sin(z*140)*ss(.25,.14,z)*ss(.07,.11,z))
    o=[ell((0,-.106,.036),(.040,.070,.027),'leather',bc,20),ell((0,-.04,.060),(.040,.08,.043),'leather',bc,20),ell((0,.03,.086),(.039,.046,.05),'leather',bc,20),
       tube([(0,.03,.07),(0,.02,.16),(0,.012,.30),(0,.008,.46)],rs,'leather',bc,18,34)]
    up_=fuse(o,.006,'leather',lambda v:mul(bc,.75+.5*ss(.0,.3,v.z)),3,.3)
    # sole follows the outline of the upper (3.5 mm welt), block heel is part of it
    Mi=G.M.inverted(); N_=40; rad=[0]*N_; cy_=-.045
    for v in up_.data.vertices:
        q=Mi@v.co
        if q.z<.085: i=int(((math.atan2(q.x,-(q.y-cy_))%(2*pi))/(2*pi))*N_)%N_; rad[i]=max(rad[i],math.hypot(q.x,q.y-cy_))
    rad=[(rad[i-1]+2*rad[i]+rad[(i+1)%N_])/4+.0035 for i in range(N_)]
    ol=[(rad[i]*sin(2*pi*(i+.5)/N_),cy_-rad[i]*cos(2*pi*(i+.5)/N_)) for i in range(N_)]
    zt=lambda x,y:.017+.03*ss(-.07,.02,y); zb=lambda x,y:.027*ss(-.078,-.05,y)*ss(-.002,-.022,y)
    prism(ol,zb,zt,'leather','#17110e',.97)
    tube([(x,y,zt(x,y)-.0035) for x,y in ol+ol[:1]],.0032,'leather','#3a281c',6,60,loop=True,up=(0,0,1))
    # brass toe cap, flush with the toe shape
    ell((0,-.106,.036),1,'brass',mul(brz,.36),16,lambda d:Vector((d.x*.0412,min(d.y*.0712,-.047),max(d.z*.0282,-.019))))
    # straps + buckles
    for cen,R,ax,sy in (((0,.016,.128),.0495,(0,-.32,1),1.12),((0,.013,.295),.052,(0,0,1),1.0)):
        X=hoop(cen,R,.022,'leather',brown,ax,1,sy,26,.005); p=Vector(cen)+X@Vector((R*.75,-R*sy*.72,0)); nn=A(X@Vector((.72,-.7,0)))
        buckle(p,A(X@Vector((.7,.72,0))),A(X@Vector((0,0,1))),nn,.011,.014,.0028,brz)
    # cuff
    sheet(lambda u,v:((.059+.008*v+.003*sin(10*pi*u))*sin(2*pi*u),.008-(.059+.008*v+.003*sin(10*pi*u))*cos(2*pi*u),.395+.075*v),28,3,'leather',brown,True,.008)
    tube(lambda t:A([.0675*sin(2*pi*t),.008-.0675*cos(2*pi*t),.47]),.005,'leather',mul(brown,.6),6,28,loop=True,up=(0,0,1))
    # knee guard
    W('shin.'+L)
    def kg(u,v): a=(u-.5)*2.5*(1-.45*(2*v-1)**2); R=.066+.016*sin(pi*v)**.8-.004*cos(a*2); return (R*sin(a),-.01-R*cos(a),.43+.16*v)
    sheet(kg,16,8,'leather',lambda u,v:mul(brown,1.15-.4*abs(2*v-1)**2),False,.008)
    tube(lambda t:A(kg(t,.5))+V(0,-.002,0),.0035,'leather',mul(brown,.55),5,16)
    for a in (-1,1): stud(A(kg(.5+.36*a,.5))+V(0,-.003,0),.0055,brz)
    hoop((0,-.006,.51),.0615,.02,'leather',mul(brown,.7),(0,0,1),1,1,24,.004)
    G.M=M0
# ---------- upper body ----------
def cast(bvh,x,z,off=0,y0=-2,d=1):
    r=bvh.ray_cast(Vector((x,y0,z)),Vector((0,d,0)))
    if r[0] is None: return None
    return A(r[0])+A(r[1])*off
def body(c,skin):
    T=c.T; W(w_up(c)); S_,E,Wr=[A(q) for q in c.arm['R']]
    o=[sheet(lambda u,v:T(2*pi*u,1.25+.225*v),44,14,'skin',skin,True),ell((0,.01,1.26),(.125,.085,.02),'skin',skin,16),ell((0,.02,1.468),(.08,.055,.016),'skin',skin,16)]
    o.append(tube([(0,.026,1.43),(0,.017,1.50),(0,.009,1.585)],lambda t:.047-.004*t,'skin',skin,14,8))
    for s in (1,-1):
        o.append(tube([(s*.035,.032,1.487),(s*.10,.024,1.464),(s*.158,.008,1.442)],lambda t:.025+.013*t,'skin',skin,10,8))
        o.append(ell((s*.168,.004,1.428),(.05,.05,.048),'skin',skin,14))
    ru=curve([(0,.049),(.2,.05),(.6,.041),(1,.036)]); rf=curve([(0,.037),(.25,.039),(.7,.031),(1,.0255)])
    o+=[tube([S_,E],lambda t:ru(t),'skin',skin,12,10),ell(E,.036,'skin',skin,12),tube([E,Wr],lambda t:rf(t),'skin',skin,12,10)]
    b=fuse(o,.0065,'skin',skin,4,.3); c.bvb=BVHTree.FromObject(b,bpy.context.evaluated_depsgraph_get()); return b
def corset(c,base,dark,brown,brz):
    T=c.T; W(w_torso(c))
    zlo=lambda th:1.125-.04*max(0,cos(th))**4
    zhi=lambda th:(lambda at:1.332+.046*ss(1.3,.45,at)-.010*math.exp(-(at/.1)**2))(abs(wrap(th)))
    c.zhi=zhi
    sheet(lambda u,v:T(2*pi*u,zlo(2*pi*u)+(zhi(2*pi*u)-zlo(2*pi*u))*v,.007),60,10,'leather',lambda u,v:mul(base,(.8+.2*(sin(2*pi*u*7+.4)>0))*(.85+.3*v)),True,.006)
    for th0 in (.21,.58,1.02,1.6,2.25,2.9):
        for s in (1,-1): tube(lambda t,th=s*th0:A(T(th,zlo(th)+(zhi(th)-zlo(th))*t,.0085)),.0028,'leather',dark,4,8)
    for zf,r in ((zhi,.0052),(zlo,.0045)): tube(lambda t,zf=zf:A(T(2*pi*t,zf(2*pi*t),.008)),r,'leather',dark,5,48,loop=True,up=(0,0,1))
    for th in (-.8,-.55,-.3,.3,.55,.8): stud(T(th,zhi(th)-.016,.0095),.0048,brz)
    for z in (1.13,1.168,1.206):
        tube([T(-.085,z,.0095),T(0,z,.0115),T(.085,z,.0095)],.0038,'brass',brz,6,6)
        for s in (1,-1): stud(T(s*.09,z,.0095),.0055,brz)
    for i,sg in enumerate((1,-1)):
        band_on(T,seg([(-sg*1.0,1.372),(-sg*.55,1.33),(0,1.262),(sg*.5,1.215),(sg*.85,1.17)]),.02,.0095+.0045*i,'leather',brown,.004,36)
    p,tx,tz,n=frame_on(T,0,1.262,.017); torus(tuple(p+n*.002),.014,.0038,'brass',brz,rot=basis(tx,tz,n),n=18,tw=6)
def collar(c,dark,brown,brz):
    # halter yoke projected on the skin + choker
    W(w_torso(c)); hw=lambda v:.03+.04*(1-v)**1.5
    def f(u,v,off=.0045):
        z=1.366+.124*v; x=(2*u-1)*hw(v); p=cast(c.bvb,x,z,off); return tuple(p) if p is not None else (x,-.05,z)
    sheet(f,16,14,'leather',lambda u,v:mul(dark,.85+.3*abs(sin(u*16))),False,.004)
    for u in (0,1): tube(lambda t,u=u:A(f(u,t,.006)),.0036,'leather',brown,5,14)
    for u in (.36,.64): tube(lambda t,u=u:A(f(u,t,.0058)),.002,'leather',mul(dark,.6),5,14)
    X=hoop((0,.0145,1.5),.0478,.03,'leather',dark,(0,-.1,1),1,1,28,.004)
    for q in (-.5,.5): torus(tuple(Vector((0,.0145,1.5))+X@Vector((0,0,q*.03))),.049,.003,'leather',brown,rot=X,n=28,tw=5)
    p=Vector((0,.0145,1.5))+X@Vector((0,-.052,0)); torus(tuple(p+Vector((0,0,-.012))),.0085,.0026,'brass',brz,'Y',n=14,tw=5); stud(tuple(p),.0055,brz)
def sash(c,col):
    T=c.T; W(w_torso(c))
    sheet(lambda u,v:T(2*pi*u,1.118+.082*v+.010*sin(2*pi*u+.5),.0145+.004*sin(pi*v)+.0022*sin(v*19+3*sin(6*pi*u))),48,6,'cloth',lambda u,v:mul(col,.7+.45*abs(sin(v*9.5+1.5*sin(6*pi*u)))),True,.006)
def panel(f,z0,z1,op,hem,nu,nv,mat,col,off,mask=None,solid=.006):
    def g(u,v,o=off):
        zl=z0+(z1-z0)*v; a=op(zl); th=a+(2*pi-2*a)*u; return f(th,zl+hem(th)*(1-v)**2.2,o)
    sheet(g,nu,nv,mat,col,False,solid,mask=mask); return g
def holes(L): return lambda u,v: not any(((u-a)/ru)**2+((v-b)/rv)**2<1 for a,b,ru,rv in L)
def skirt(c,blk,red,gold):
    S=c.S; W(w_skirt(c)); zt=1.115
    opi=curve([(.1,.52),(.5,.47),(.9,.34),(1.115,.26)]); opo=curve([(.1,1.12),(.5,.98),(.9,.66),(1.115,.5)]); opt=curve([(.6,.62),(.9,.5),(1.115,.42)])
    ji=tears(11,30,.26); jo=tears(5,26,.30)
    hi=lambda th:.20*(.5+.5*cos(th))**1.3+ji(th); ho=lambda th:.24*(.5+.5*cos(th))**1.2+jo(th)
    ht=lambda th:.15*(1-math.exp(-((abs(wrap(th))-.72)/.42)**2))
    ci=lambda u,v:mix(mix('#1c0506',red,ss(0,.3,v)),'#a8340a',ss(.035,0,v)*.5)
    co=lambda u,v:mix(mix('#080707',blk,ss(0,.25,v)),'#a8340a',ss(.035,0,v)*.5)
    hl_i=holes([(.09,.13,.012,.05),(.10,.17,.006,.05),(.3,.10,.010,.05),(.315,.13,.007,.03),(.63,.11,.011,.04),(.645,.07,.006,.05),(.86,.14,.009,.05),(.5,.3,.012,.12),(.505,.2,.007,.1)])
    hl_o=holes([(.12,.12,.010,.05),(.13,.16,.005,.05),(.33,.16,.009,.06),(.34,.12,.012,.03),(.71,.14,.010,.05),(.70,.19,.005,.04),(.9,.11,.008,.04),(.22,.26,.006,.04),(.62,.3,.005,.05)])
    slit=lambda u,v:(abs(u-.5)<.032*(1-v/.62) and v<.62) or (abs(u-.27)<.014*(1-v/.3) and v<.3) or (abs(u-.8)<.012*(1-v/.24) and v<.24)
    gi=panel(S,.12,zt,opi,hi,128,9,'cloth',ci,-.012,hl_i)
    go=panel(S,.10,zt,opo,ho,120,10,'leather',co,0,lambda u,v:hl_o(u,v) and not slit(u,v))
    St=lambda th,z,o=0:S(th,z,o+.007*(.5+.5*sin(11*th+.8))*ss(1.05,.75,z)*ss(.3,-.5,cos(th)))
    gt=panel(St,.64,zt,opt,ht,72,8,'leather',lambda u,v:mul(blk,1.25),.009)
    def strip(g,u0,u1,v0,v1,off,n1,n2,mat='brass',col=gold): sheet(lambda a,b:g(u0+(u1-u0)*a,v0+(v1-v0)*b,off),n1,n2,mat,col,False,.0025)
    for a,b in ((.012,.024),(.976,.988)): strip(go,a,b,.12,.985,.003,1,26); strip(gt,a,b,.0,.98,.0118,1,14)
    for a,b in ((.034,.038),(.962,.966)): strip(go,a,b,.14,.985,.0028,1,26)
    strip(gt,.03,.97,.045,.085,.0118,72,1); strip(gt,.03,.97,.13,.142,.0116,72,1)
    for u in (.33,.5,.67): tube(lambda t,u=u:A(gt(u,.16+.8*t,.011)),.003,'leather','#0d0b0c',4,10)
    for i in range(5):       # lacing on the back of the tier
        z0=.80+.045*i
        for sg in (1,-1): tube([St(pi-sg*.07,z0,.0115),St(pi,z0+.02,.0135),St(pi+sg*.07,z0+.04,.0115)],.0028,'leather','#6a4428',4,4)
    for sg in (1,-1):
        for z0 in (.80,.845,.89,.935,.98,1.02): stud(St(pi+sg*.075,z0,.0115),.0042,gold)
    for u in (.16,.3,.4,.6,.7,.84): tube(lambda t,u=u:A(go(u,.2+.79*t,.0015)),.003,'leather','#0d0b0c',4,12)   # panel seams
    for g,o_,u0,u1 in ((gi,-.015,0,1),(go,-.003,0,.254),(go,-.003,.286,.466),(go,-.003,.534,.786),(go,-.003,.814,1)): tube(lambda t,g=g,o_=o_:A(g(u0+(u1-u0)*t,0,o_)),.0026,glow('#ff5a00',1.0),'#ff5a00',3,int(100*(u1-u0))+2,up=(0,0,1))
    r=random.Random(3)
    for g,o_,us in ((gi,-.015,(.06,.42,.78)),(go,-.003,(.03,.55,.95))):
        for u in us:
            p=A(g(u,0,o_)); flame(p,.03+.025*r.random(),.02,('#ff5a00','#ff9a10')[r.random()>.5],(p[0]*.03,p[1]*.03,0),r.random()*9)
def belts(c,brown,brown2,brz):
    S=c.S; W(w_skirt(c)); zA=lambda th:1.104+.012*sin(th+.3); zB=lambda th:1.058-.04*sin(th-.25); c.zB=zB
    for zf,h,off,col in ((zA,.046,.016,brown),(zB,.03,.0235,brown2)):
        sheet(lambda u,v:S(2*pi*u,zf(2*pi*u)+h*(v-.5),off+.003*sin(pi*v)),64,3,'leather',col,True,.006)
        for q in (-.5,.5): tube(lambda t:A(S(2*pi*t,zf(2*pi*t)+h*q*.78,off+.002)),.003,'leather',mul(col,.5),4,40,loop=True,up=(0,0,1))
    p,tx,tz,n=frame_on(S,.0,zA(0),.021); buckle(p,tx,tz,n,.027,.031,.0052,brz)
    p,tx,tz,n=frame_on(S,.62,zB(.62),.0275); buckle(p,tx,tz,n,.017,.02,.004,brz)
    for th in (-.5,-.9,-1.3,.45,.85,1.25,2.2,-2.3): stud(S(th,zA(th),.0195),.0052,brz)
    for th in (2.65,3.62,pi): band_on(S,seg([(th,zA(th)-.034),(th,zA(th)+.034)]),.014,.0235,'leather',mul(brown,.65),.003,4)
def pouch(f,th,z,sc,col,brz,off=.02):
    p,tx,tz,n=frame_on(f,th,z,off*sc); tz=V(0,0,1); tx=un(np.cross(tz,n)); n=np.cross(tx,tz); X=basis(tx,-n,tz); p=Vector(p); cl=lambda x,a=-.8,b=.8:max(a,min(b,x*1.25))
    ell(p,1,'leather',col,18,lambda d:Vector((cl(d.x)*.045*sc,cl(d.y)*.026*sc,cl(d.z,-.85,.8)*.05*sc)),X)
    ell(p+X@Vector((0,-.003*sc,.02*sc)),1,'leather',mul(col,.72),18,lambda d:Vector((cl(d.x)*.049*sc,cl(d.y)*.029*sc,cl(d.z,-.62,.8)*.032*sc)),X)
    stud(tuple(p+X@Vector((0,-.026*sc,.003*sc))),.0065*sc,brz)
    tube([tuple(p+X@Vector((0,.012*sc,.03*sc))),tuple(p+X@Vector((0,.014*sc,.075*sc)))],.012*sc,'leather',mul(col,.6),6,2,.35,up=tuple(n))
def lantern(f,th,z,zb,brz):
    p,tx,tz,n=frame_on(f,th,z,.036); u=V(0,0,1); dk=mul(brz,.6)
    ell(tuple(p),(.023,.023,.03),glow('#ff5a00',1.0),'#ff5a00',14); ell(tuple(p+n*.012+u*.003),(.011,.011,.016),glow('#ffd040',1.0),'#ffd040',10)
    tube([p+u*.024,p+u*.04],lambda t:.019-.006*t,'brass',dk,10,2); tube([p-u*.04,p-u*.025],lambda t:.016+.004*t,'brass',dk,10,2)
    for i in range(4):
        a=i*pi/2+pi/4; d=tx*cos(a)+n*sin(a); tube([p+d*.018+u*.028,p+d*.0265,p+d*.018-u*.028],.0028,'brass',brz,5,8,up=tuple(np.cross(d,u)))
    torus(tuple(p+u*.05),.009,.003,'brass',brz,rot=basis(u,n,tx),n=14,tw=5)
    q=V(*f(th,zb,.02)); tube([p+u*.056,q],.006,'leather','#3a2418',6,3,.4,up=tuple(n))
def medallion(f,th,z,zb,brz):
    p,tx,tz,n=frame_on(f,th,z,.016); X=basis(tx,tz,n)
    ell(tuple(p),(.033,.033,.006),'brass',mul(brz,.75),20,rot=X); torus(tuple(p+n*.002),.033,.0055,'brass',brz,rot=X,n=24,tw=6); torus(tuple(p+n*.005),.018,.003,'brass',brz,rot=X,n=18,tw=5)
    ell(tuple(p+n*.005),(.011,.011,.006),glow('#ff5a00',1.0),'#ff5a00',10,rot=X)
    for i in range(3): a=i*2*pi/3+pi/2; d=tx*cos(a)+tz*sin(a); tube([p+d*.012+n*.006,p+d*.03+n*.005],.003,'brass',brz,5,1,up=tuple(n))
    band_on(f,seg([(th,zb),(th,z+.03)]),.014,.013,'leather','#3a2418',.003,8)
def bracer(c,brown,dark,brz):
    W('forearm.R'); E,Wr=A(c.arm['R'][1]),A(c.arm['R'][2]); d=un(Wr-E); L=np.linalg.norm(Wr-E); X=rot_to(d)
    rf=curve([(0,.037),(.25,.039),(.7,.031),(1,.0255)]); P=lambda t:E+d*L*t
    def f(u,v):
        t=.17+.77*v; a=2*pi*u; R=rf(t)+.0055+.007*ss(.22,0,v); return tuple(Vector(P(t))+X@Vector((R*sin(a),-R*cos(a),0)))
    sheet(f,24,10,'leather',lambda u,v:mul(brown,.8+.25*sin(pi*v)),True,.005)
    b=un(V(-.2,-1,.5)-d*(V(-.2,-1,.5)@d)); sd=np.cross(d,b)
    for t in (.34,.57,.8):
        R=rf(t)+.0085; hoop(P(t),R,.017,'leather',dark,d,1,1,22,.004); buckle(P(t)+b*(R+.003),sd,d,b,.009,.0115,.0024,brz)
    for t,k in ((.17,.016),(.94,.0075)): torus(tuple(P(t)),rf(t)+k,.0042,'brass',brz,rot=X,n=24,tw=6)
def arm_L(c,cloth,glv,brown,brz):
    W(w_arm(c,'L')); S_,E,Wr=[A(q) for q in c.arm['L']]
    ru=curve([(0,.052),(.25,.05),(.7,.043),(1,.04)]); rf=curve([(0,.041),(.3,.041),(.75,.032),(1,.027)]); wr=lambda t,k:1+.04*sin(t*k)+.022*sin(t*k*2.3+1)
    o=[ell(S_,(.054,.052,.05),'cloth',cloth,14),tube([S_,E],lambda t:ru(t)*wr(t,34),'cloth',cloth,12,30),ell(E,.041,'cloth',cloth,12),tube([E,Wr],lambda t:rf(t)*wr(t,40),'cloth',cloth,12,30)]
    fuse(o,.0065,'cloth',lambda v:mul(cloth,.85+.3*ss(.9,1.4,v.z)),3,.3)
    W('forearm.L'); d=un(Wr-E); L=np.linalg.norm(Wr-E); X=rot_to(d); jg=jag(5,12,.07,0,1); P=lambda t:E+d*L*t
    def f(u,v):
        a=2*pi*u; t0=.06+jg(a); t=t0+(.98-t0)*v; R=rf(t)+.0065+.004*ss(.2,0,v); return tuple(Vector(P(t))+X@Vector((R*sin(a),-R*cos(a),0)))
    sheet(f,24,10,'leather',lambda u,v:mul(glv,.8+.5*v),True,.005)
    b=un(V(.3,-1,0)-d*(V(.3,-1,0)@d)); sd=np.cross(d,b)
    for t in (.45,.86):
        R=rf(t)+.009; hoop(P(t),R,.015,'leather',brown,d,1,1,22,.004); buckle(P(t)+b*(R+.003),sd,d,b,.008,.0105,.0022,brz)
def pauldron(c,brz):
    S_=Vector(c.arm['L'][0]); W({'upper_arm.L':.55,'chest':.45}); lt=mul(brz,1.25)
    def dome(cen,r,vmax,tilt,col,spin=0):
        X=Matrix.Rotation(spin,4,'Z')@Matrix.Rotation(tilt,4,'Y'); cen=Vector(cen)
        D=lambda a,b,dr=0:tuple(cen+X@Vector(((r+dr)*sin(b)*sin(a),-(r+dr)*1.06*sin(b)*cos(a),(r+dr)*.9*cos(b))))
        sheet(lambda u,v:D(2*pi*u,max(.02,v)*vmax),30,8,'brass',lambda u,v:mul(col,.8+.35*(1-v)),True,.006,flip=True)
        tube(lambda t:A(D(2*pi*t,vmax,.005)),.0058,'brass',lt,6,30,loop=True,up=tuple(X@Vector((0,0,1))))
        return D
    D3=dome(S_+Vector((.058,.004,-.092)),.066,1.15,1.25,mul(brz,.8))
    D2=dome(S_+Vector((.042,.002,-.04)),.079,1.2,.95,mul(brz,.9))
    D1=dome(S_+Vector((.012,0,.022)),.089,1.33,.42,brz)
    for D,vm in ((D2,1.2),(D3,1.15)):
        for a in (-2.2,-1.6,-1.0,-.4): stud(D(a+pi/2-.6,vm*.82,.004),.005,lt)
        tube(lambda t,D=D,vm=vm:A(D(-2.6+3.2*t,vm*.62,.0045)),.003,'brass',lt,5,18)
    # embossed flame swirl + rays on the main plate
    tube(lambda t:A(D1(-1.2+5.2*t,.2+.5*t,.0052)),lambda t:.0034*(1-.5*t),'brass',lt,5,36)
    tube(lambda t:A(D1(2*pi*t,.9,.005)),.003,'brass',lt,5,30,loop=True,up=(0,0,1))
    for i in range(8): a=i*2*pi/8; tube([D1(a,.96,.0045),D1(a+.06,1.08,.0045),D1(a+.12,1.2,.0045)],.003,'brass',lt,5,4)
    stud(D1(0,.02,.004),.009,lt)
def cape(c,col):
    W(lambda v:(lambda k:{'chest':(1-k)*.8,'upper_arm.L':(1-k)*.2,'spine':k})(ss(1.35,.95,v[2])))
    jg=jag(9,16,.07,0,1)
    def f(u,v): return (.10+(.10+.12*ss(0,.45,v))*u+.03*v*(u-.2),.086-.008*u+.012*sin(pi*u)*ss(0,.3,v)+.014*v*sin(9*u+1)+.03*v,1.445-.025*sin(pi*u)*(1-v)*-1-.03*u-v*(.455-jg(u*2*pi*.999)*v))
    sheet(f,22,12,'cloth',lambda u,v:mix(col,'#0a0a0d',ss(.7,1,v)*.6),False,.008,mask=holes([(.3,.86,.05,.05),(.72,.8,.045,.05),(.55,.93,.03,.04)]))
# ---------- hands ----------
def digit(pts,r,nt,up,skin,glv=None,gl=.38,joints=(.4,.7),n=8,nail='#6a1018'):
    f=spline([A(p) for p in pts])
    def rad(t):
        b=sum(math.exp(-((t-j)/.075)**2) for j in joints); e=1 if t<.92 else max(.4,math.sqrt(max(0,1-((t-.92)/.085)**2)))
        return r*(1.07-.2*t)*(1+.11*b)*e
    tube(f,rad,'skin',skin,n,20,1,up=tuple(up))
    if glv: tube(lambda t:f(t*gl),lambda t:rad(t*gl)*1.16+.0005,'leather',glv,n,10,1,up=tuple(up))
    al=un(f(.97)-f(.88)); nt=un(A(nt)-al*(A(nt)@al)); sd=np.cross(al,nt); p=f(.925)+nt*r*.80
    ell(tuple(p),(r*.62,r*.85,r*.22),'skin',nail,8,rot=basis(sd,al,nt))
def chain(B,d,n,Ls,angs):
    pts=[A(B)]; a=0; out=[A(B)-A(d)*.006]
    for L,ang in zip(Ls,angs):
        a+=ang; dv=A(d)*cos(a)-A(n)*sin(a); pts.append(pts[-1]+dv*L); out+=[pts[-2]+dv*L*.5,pts[-1]]
    return out,A(n)*cos(a)+A(d)*sin(a)
def hand_L(c,skin,glv,k=.9):
    W('hand.L'); E,w=A(c.arm['L'][1]),A(c.arm['L'][2]); d=un(w-E); n=V(.5,-.85,0); n=un(n-d*(n@d)); s=np.cross(n,d)
    if s[0]>0: s=-s
    P=lambda a,b,e=0:w+d*a*k+s*b*k+n*e*k
    o=[ell(tuple(P(.043,0,0)),(.040*k,.047*k,.0135*k),'leather',glv,16,rot=basis(s,d,n) if np.dot(np.cross(s,d),n)>0 else basis(-s,d,n)),
       tube([w-d*.03,P(.01,0),P(.035,0)],lambda t:(.027+.006*t)*k/.9,'leather',glv,10,6,.72,up=tuple(n)),
       ell(tuple(P(.03,.028,-.006)),.017*k,'leather',glv,10)]
    bs=(.029,.0098,-.0095,-.0275)
    for b in bs: o.append(ell(tuple(P(.084,b,.003)),.0105*k,'leather',glv,8))
    fuse(o,.0038,'leather',glv,3,.6)
    Ls=(.066,.074,.068,.054); rs=(.0084,.0088,.0083,.0072); sp=(.10,.02,-.05,-.13)
    for i in range(4):
        di=un(d+s*sp[i]); cu=(.22+.07*i,.38+.06*i,.28+.04*i); pts,nt=chain(P(.086,bs[i]),di,n,[Ls[i]*k*q for q in (.45,.3,.25)],cu)
        digit(pts,rs[i]*k,nt,s,skin,glv,.4)
    dt=un(d*.72+s*.6-n*.3); ntb=un(n*.5+s*.3); ntb=un(ntb-dt*(ntb@dt)); pts,nt=chain(P(.024,.034,-.004),dt,ntb,[q*k for q in (.036,.03,.026)],(.05,.22,.25))
    digit(pts,.0098*k,nt,np.cross(dt,ntb),skin,glv,.5,(.38,.7))
def hand_R(c,g3,rs,f,p,skin,glv,k=.9):
    W('hand.R'); z=V(0,0,1); g3=A(g3); Wr=A(c.arm['R'][2]); E=A(c.arm['R'][1]); fa=un(Wr-E)
    Q=lambda ph,r,dz=0:g3+(-p*cos(ph)+f*sin(ph))*r+z*dz
    Pc=g3-p*(rs+.0135*k)-f*.024*k
    o=[ell(tuple(Pc),(.047*k,.0145*k,.043*k),'leather',glv,16,rot=basis(f,p,z)),tube([Wr-fa*.03,Wr,Pc-f*.012*k],lambda t:.03+.004*t,'leather',glv,10,6,.72,up=tuple(p)),
       ell(tuple(Pc-f*.022*k+z*.026*k+p*.004),(.024*k,.016*k,.02*k),'leather',glv,10,rot=basis(f,p,z))]
    dzs=(.031,.0105,-.0095,-.029); rfs=(.0084,.0088,.0083,.0072); ph1=(4.15,4.3,4.15,3.85)
    for i in range(4): o.append(ell(tuple(Q(.8,rs+.0105*k,dzs[i]*k)),.0105*k,'leather',glv,8))
    fuse(o,.0038,'leather',glv,3,.6)
    for i in range(4):
        rf_=rfs[i]*k; rc=rs+rf_*.97; pts=[Q(.72+(ph1[i]-.72)*t,rc*(1+.05*sin(pi*t)),dzs[i]*k-.003*(i-1.5)*t) for t in np.linspace(0,1,10)]
        digit(pts,rf_,un(Q(ph1[i]-.25,1)-g3),z,skin,glv,.36,(.36,.68))
    rc=rs+.0098*k; pts=[Pc-f*.03*k+z*.036*k-p*.004,Q(-1.1,rc+.005,.047*k),Q(-1.8,rc+.002,.049*k),Q(-2.6,rc,.049*k),Q(-3.3,rc,.047*k)]
    digit(pts,.0098*k,un(Q(-3.1,1)-g3),z,skin,glv,.45,(.42,.72))
# ---------- head ----------
FACE=dict(ex=.039,ez=-.006,w=.0205,Hu=.0056,Hl=.0114,tilt=.16,Re=.0245,dep=.60,slope=.46,lid=.0012)
def on(c,x,z,off=0):
    r=c.bvh.ray_cast(Vector((x,-2,c.H.z+z)),Vector((0,1,0)))
    if r[0] is None: return V(x,-.07,c.H.z+z)
    return A(r[0])+A(r[1])*off
def face_tools():
    e=FACE; w=e['w']; g=lambda a,b,sa,sb:math.exp(-(a/sa)**2-(b/sb)**2); mw=.0255
    def base(d):   # smooth egg with a narrow jaw; d = unit direction
        low=max(0,-d[2]); k=1-.27*low**2.0; y=d[1]*.094*(1-.10*low**2)
        if d[1]<0: y-=.036*low*math.exp(-(d[0]*1.7)**2)
        return (d[0]*k*.079,y+.008,d[2]*(.118 if d[2]>0 else .106))
    def Yb(x,z):
        dz=max(-1,min(1,z/(.118 if z>0 else .106))); low=max(0,-dz); k=1-.27*low**2.0; dx=x/(.079*k); q=max(1e-4,1-dx*dx-dz*dz)
        return -math.sqrt(q)*.094*(1-.10*low**2)-.036*low*math.exp(-(dx*1.7)**2)+.008
    zc=lambda x:-.0685+.0068*(abs(x)/mw)**2.0+.0013*x/mw
    def lips(x,z):  # (upper thickness, lower thickness, q=z above mouth line)
        tp=max(0,1-(x/mw)**2); tu=.0066*tp**.6*(1-.2*math.exp(-(x/.0045)**2))+.0012*math.exp(-((abs(x)-.0055)/.004)**2)*tp; tl=.0088*tp**.7; return tu,tl,z-zc(x),tp
    def F(x,z):
        ax=abs(x); nz=.0155*ss(.034,-.034,z)**1.25*ss(-.056,-.041,z); sx=.0088+.0022*ss(.01,-.04,z)
        f=nz*math.exp(-(x/sx)**2)+.0036*g(x,z+.0385,.0105,.0075)+.0036*g(ax-.0112,z+.0445,.0052,.0055)-.0013*g(ax-.0064,z+.0482,.003,.0022)
        f+=.0045*g(x,z+.067,.026,.015)+.0055*g(x,z+.092,.017,.012)+.0055*g(ax-.036,z+.043,.026,.03)+.0018*g(ax-.036,z-.027,.026,.009)
        tu,tl,q,tp=lips(x,z)
        if tp>0:
            f+=.0022*tp**.3*math.exp(-((q+.001)/.0075)**2)
        f+=.0015*g(ax-mw-.004,z-zc(mw)+.002,.007,.008)      # smile cheeks
        return f
    YF=Yb(e['ex'],e['ez'])+.0012
    def eyeY(dx,dz,s): rho2=min(.9**2,(dx*dx+dz*dz)/e['Re']**2); return YF+e['slope']*dx*s+e['dep']*e['Re']*(1-math.sqrt(1-rho2))
    zu=lambda dx,s:e['tilt']*dx*s+e['Hu']*max(0,1-(dx/w)**2)**.62
    zl=lambda dx,s:e['tilt']*dx*s-e['Hl']*max(0,1-(dx/w)**2)**.85
    def eyeloc(x,z): s=1 if x>0 else -1; return s,x-s*e['ex'],z-e['ez']
    def inside(x,z): s,dx,dz=eyeloc(x,z); return abs(dx)<w and zl(dx,s)<dz<zu(dx,s)
    def Yface(x,z,yb):
        s,dx,dz=eyeloc(x,z); ra=math.hypot(dx/w,(dz-e['tilt']*dx*s)/.0118); m=ss(1.75,1.08,ra); return (yb-F(x,z))*(1-m)+(eyeY(dx,dz,s)-e['lid'])*m
    return dict(Yb=Yb,base=base,F=F,Yface=Yface,eyeY=eyeY,zu=zu,zl=zl,inside=inside,eyeloc=eyeloc,lips=lips,zc=zc,mw=mw,g=g)
def head(c,skin):
    H=A(c.H); W('head'); e=FACE; ft=face_tools(); c.ft=ft; w=e['w']; cache={}
    def pos(u,v):
        k=(round(u,6),round(v,6))
        if k in cache: return cache[k]
        a=2*pi*(u-.5); lon=a-.55*sin(a); b=pi*(v-.5); lat=b-.3*sin(2*(b+.25))*cos(b)
        d=(sin(lon)*cos(lat),-cos(lon)*cos(lat),sin(lat)); x,y,z=ft['base'](d)
        if d[1]<0: y+=ss(0,.3,-d[1])*(ft['Yface'](x,z,y)-y)
        cache[k]=(x,y,z); return cache[k]
    lipc=lin('#d8685c'); sk=lin(skin)
    def col(u,v):
        x,y,z=pos(u,v); q=sk
        if y<-.02:
            ax=abs(x); g=ft['g']; s,dx,dz=ft['eyeloc'](x,z)
            q=mix(q,'#e98672',.40*g(ax-.045,z+.04,.022,.017))            # blush
            q=mix(q,'#e59a84',.25*g(x,z+.04,.008,.008))                 # nose tip warmth
            ra=math.hypot(dx/w,(dz-e['tilt']*dx*s-.004)/.014); q=mix(q,'#b0604c',.5*math.exp(-(dx/(w*1.15))**2)*ss(.0015,.006,dz-e['tilt']*dx*s)*ss(.019,.009,dz-e['tilt']*dx*s))   # eye shadow on the upper lid   # lids a little darker
            q=mix(q,'#8f4e3c',.75*g(ax-.0064,z+.0482,.003,.0022)); q=mix(q,'#fbd2b6',.35*g(x,z+.014,.0038,.024)); q=mix(q,'#d99c82',.3*g(ax-.0125,z+.022,.004,.022))        # nostrils barely marked
        return q
    nu,nv=104,60
    def keep(u,v):
        cs=[pos(u+a/nu,v+b/nv) for a in (-.5,.5) for b in (-.5,.5)]; return not all(p[1]<-.03 and ft['inside'](p[0],p[2]) for p in cs)
    h=sheet(lambda u,v:tuple(H+A(pos(u,v))),nu,nv,'skin',col,True,0,False,mask=keep,jitter=False)
    # snap the hole borders exactly onto the almond outline
    for vtx in h.data.vertices:
        x,y,z=A(vtx.co)-H
        if y<-.03 and ft['inside'](x,z):
            s,dx,dz=ft['eyeloc'](x,z); best=None
            for i in range(121):
                qx=-w+2*w*i/120
                for qz in (ft['zu'](qx,s),ft['zl'](qx,s)):
                    dd=(qx-dx)**2+(qz-dz)**2
                    if best is None or dd<best[0]: best=(dd,qx,qz)
            _,qx,qz=best; vtx.co=Vector(H+V(s*e['ex']+qx,ft['eyeY'](qx,qz,s)-e['lid'],e['ez']+qz))
    h.data.update(); c.bvh=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get())
    for s in (1,-1): ell(tuple(H+V(s*.075,.014,-.008)),(.006,.016,.027),'skin',skin,10,rot=Matrix.Rotation(-s*.3,4,'Y')@Matrix.Rotation(s*.25,4,'Z'))
    return h
def eye(c,s,skin):
    W('head'); e=FACE; ft=c.ft; H=A(c.H); Re=e['Re']; w=e['w']; O=H+V(s*e['ex'],0,e['ez'])
    rs=[0,.09,.16,.185,.27,.35,.415,.445,.49,.62,.78,.9]; n=22; ir=.445
    def col(rho,a):
        if rho<.172: return lin('#080405')
        if rho<ir-.02: return mix(mix('#ffbe34','#c2560c',ss(.18,ir,rho)**1.2),'#ffd668',.5*max(0,-sin(a))**.7*(rho<.4))
        if rho<ir+.03: return lin('#3a1608')
        return mix('#f7f1ea','#d9c6c0',ss(.55,.9,rho))
    P=[];CC=[]; g0=(0,0)    # iris centre: both eyes look straight ahead
    for j,rho in enumerate(rs):
        for i in range(n):
            a=2*pi*i/n; dx=rho*Re*cos(a); dz=rho*Re*sin(a); P.append(tuple(O+V(dx,ft['eyeY'](dx,dz,s),dz))); CC.append(col(math.hypot(dx-g0[0],dz-g0[1])/Re,a))
    for i in range(n): P.append(tuple(A(P[(len(rs)-1)*n+i])+V(0,.006,0))); CC.append(lin('#d9c6c0'))
    P.append(tuple(O+V(0,ft['eyeY'](0,0,s)+.02,0))); CC.append(lin('#d9c6c0')); L=len(rs)
    F=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(L) for i in range(n) if j>0]+[(i,n+i,n+(i+1)%n) for i in range(n)]+[(L*n+(i+1)%n,L*n+i,(L+1)*n) for i in range(n)]
    mesh(P,F,lambda i:CC[i],'eye',None,True,0,False)
    ell(tuple(O+V(-.0045,ft['eyeY'](-.0045,.0018,s)-.0002,.0018)),(.0022,.0009,.0022),glow('#ffffff',1.0),'#ffffff',8)
    ell(tuple(O+V(.0042,ft['eyeY'](.0042,-.0052,s)-.0002,-.0052)),(.0011,.0006,.0011),glow('#ffffff',1.0),'#ffffff',6)
    # lash lines exactly on the lid edge
    def edge(fz,dx,lift): return O+V(dx,ft['eyeY'](dx,fz(dx,s),s)-e['lid']-lift,fz(dx,s))
    xs=[(-w+2*w*i/16)*s for i in range(17)]   # inner -> outer
    up=[edge(ft['zu'],dx,.0006) for dx in xs]; oc=up[-1]
    wing=[on(c,oc[0]+s*k*.006,oc[2]-c.H.z+k*.0038,.0008) for k in (.5,1.0)]
    tube(up+wing,lambda t:.0009+.0019*sin(pi*min(1,.1+t*.98))**.8,'eye','#1a0c0a',6,26,.7,up=(0,-1,.01))
    cr=[on(c,O[0]+dx,O[2]-c.H.z+ft['zu'](dx,s)+.0042+.0022*max(0,1-(dx/w)**2),.0002) for dx in xs[1:]]
    tube(cr,lambda t:.0003+.0006*sin(pi*t),'fein_skin','#8a4a3a',5,14,.6,up=(0,-1,.01))
    tube([edge(ft['zl'],dx,.0004) for dx in xs],lambda t:.0005+.0005*sin(pi*t),'eye','#6b3a2c',5,16,.7,up=(0,-1,.01))
def brows_(c,col):
    W('head')
    for s in (1,-1):
        pts=[on(c,s*x,z+.0018*(s>0)+.0015*(s>0)*(x>.03),.001) for x,z in ((.014,.0235),(.026,.029),(.04,.0335),(.054,.0335),(.066,.028))]
        tube(pts,lambda t:.0048*(1-.75*t**1.6)*(.7+.5*sin(pi*min(1,t*2.2))),'hair',col,7,14,.4)
def mouth(c):
    W('head'); ft=c.ft; w=ft['mw']; H=A(c.H)
    def P(x,z,off): return tuple(H+V(x,ft['Yface'](x,z,ft['Yb'](x,z))-off,z))
    def up(u,v): x=(2*u-1)*w*.995; tu,tl,_,tp=ft['lips'](x,0); return P(x,ft['zc'](x)+v*tu,.0005+.0012*sin(pi*v)**.7*tp**.5)
    def lo(u,v): x=(2*u-1)*w*.995; tu,tl,_,tp=ft['lips'](x,0); return P(x,ft['zc'](x)-(1-v)*tl,.0005+.0017*sin(pi*v)**.7*tp**.5)
    sheet(up,26,4,'fein_lip',lambda u,v:mix('#b84c42','#c4574a',v))
    sheet(lo,26,4,'fein_lip',lambda u,v:mix('#c4574a','#de8272',.5*sin(pi*u)**2*sin(pi*v)**2))
    tube([P(x,ft['zc'](x),.0007) for x in np.linspace(-w*.97,w*.97,15)],lambda t:.0004+.0007*sin(pi*t),'eye','#4a1512',5,20,.8)
    tube([P(x,ft['zc'](x)+.0003,.0011) for x in np.linspace(-w*.38,w*.38,7)],lambda t:.0003+.0008*sin(pi*t)**.6,'eye','#f4ede4',5,8,.6)
def freckles(c):
    W('head'); r=random.Random(12)
    for x,z in ((.006,-.02),(-.008,-.026),(.016,-.03),(-.018,-.027),(.027,-.034),(-.029,-.031),(.037,-.03),(-.04,-.035),(.031,-.042),(-.034,-.044),(.045,-.039),(-.047,-.04),(.002,-.012),(.022,-.038)):
        h=c.bvh.ray_cast(Vector((x,-2,c.H.z+z)),Vector((0,1,0)))
        if h[0] is None: continue
        p=A(h[0]); n=A(h[1]); t1=un(np.cross(n,V(0,0,1))); t2=np.cross(n,t1); rr=.0007+.0003*r.random()
        P=[tuple(p+n*.0003)]+[tuple(p+n*.00012+(t1*cos(k*pi/3)+t2*sin(k*pi/3))*rr) for k in range(6)]
        fl=np.dot(np.cross(A(P[1])-A(P[0]),A(P[2])-A(P[0])),n)<0
        mesh(P,[(0,1+k,1+(k+1)%6) for k in range(6)],mix('#b06f4c','#c98a66',r.random()),'skin',None,True,0,bool(fl))
# ---------- hair ----------
def hair(c,base,hi,dk,tip):
    H=A(c.H); r=random.Random(7); c.hz=c.J['head']-.55
    W('head'); ell(tuple(H+V(0,.014,.02)),1,'hair',dk,18,lambda d:Vector((d.x*.085,max(d.y,-.42)*.10,max(d.z,-.7)*.108)))
    pr=curve([(0,.55),(.25,1),(.7,.75),(.92,.32),(1,.03)])
    def strand(pts,w,shade=1,flat=.5,tg=1,m=16,wave=.012,fq=10,wind=.3):
        f0=spline([H+A(p) for p in pts]); mid=f0(.5)-H; up=un(V(mid[0],mid[1]-.012,.02)); ph=r.random()*6; P_=[]
        for i in range(13):
            t=i/12; T_=un(f0(min(1,t+.02))-f0(max(0,t-.02))); S_=un(np.cross(T_,up)); k=wave*ss(.1,.5,t)*(.7+.6*t); p=f0(t)
            P_.append(p+S_*k*sin(ph+fq*t)+up*k*.45*cos(ph+fq*t*1.3)+V(wind*max(0,H[2]-.1-p[2])**2,0,0))
        a=lin(mul(base,shade)); b=lin(hi); e=lin(tip)
        tube(P_,lambda t:w*pr(t),'hair',lambda t:mix(mix(a,b,ss(.3,.8,t)*tg),e,ss(.74,1,t)*.95*tg),7,m,flat,up=tuple(up))
    W(w_hair(c))
    for layer in (0,1,2):                     # back mass, one common flow
        N=11-layer
        for i in range(N):
            a=(-1+2*i/(N-1))*(1.35-.12*layer); sx,cy=sin(a),cos(a); ly=layer*.014; wv=.015*(r.random()-.5); l=.47+.12*r.random()-.06*layer; fl=1+.3*abs(sx)+.1*layer
            strand([(sx*.07,.03+cy*.075,.085),(sx*.09,.036+cy*.086,-.02),(sx*.10,.045+cy*.075+ly,-.13),(sx*.135+wv,.09+cy*.055+ly,-.25),(sx*.165*fl-wv,.105+cy*.045+ly,-.25-(l-.25)*.55),(sx*.185*fl+wv,.118+cy*.035+ly,-l),(sx*.19*fl,.12+cy*.03+ly,-l-.045)],.022+.02*r.random(),.75+.4*r.random()-.1*(layer==0),wave=.015+.006*layer)
    for s in (1,-1):
        for j in range(6):                  # side volume, behind the shoulders
            q=j/5; l=.07*r.random()
            strand([(s*.078,.03-.02*q,.07),(s*(.1+.008*q),.05-.03*q,-.04),(s*(.128+.01*q),.085-.02*q,-.14),(s*(.165+.03*q),.112,-.24),(s*(.19+.05*q),.118,-.33-.05*q-l),(s*(.2+.06*q),.118,-.40-.08*q-l),(s*(.2+.065*q),.115,-.44-.09*q-l)],.02+.018*r.random(),.8+.35*r.random(),wave=.018,fq=12)
        for j in range(4):                  # wavy locks framing the face, lying on the chest
            l=.03*r.random()
            strand([(s*(.06+.005*j),-.03-.004*j,.085),(s*(.086+.003*j),-.044,.0),(s*(.096+.004*j),-.05,-.09),(s*(.104+.008*j),-.074,-.19),(s*(.108+.012*j),-.104,-.28-.015*j-l),(s*(.1+.014*j),-.112,-.33-.02*j-l),(s*(.105+.014*j),-.11,-.36-.02*j-l)],.016+.012*r.random(),.8+.4*r.random(),.6,wave=.02,fq=14,wind=.12)
    W('head')                               # bangs swept from the parting to the temples
    for x0,x1,zt,w in ((.008,.046,.04,.017),(-.004,-.044,.044,.016),(.022,.066,.03,.018),(-.018,-.066,.034,.017),(.04,.08,-.005,.016),(-.04,-.081,-.002,.016),(.058,.086,-.05,.014),(-.058,-.086,-.055,.014),
                      (.012,.03,.05,.008),(-.01,-.027,.052,.008),(.03,.052,.02,.007),(-.034,-.056,.046,.007),(.064,.079,-.085,.008),(-.064,-.08,-.095,.008),(.07,.09,-.12,.007),(-.07,-.089,-.13,.007),(.05,.074,.026,.008)):
        pts=[(x0,-.06,.108),(x0+(x1-x0)*.15,-.083,.085)]+[tuple(on(c,x0+(x1-x0)*q+.004*sin(7*q+x0*90)*(w<.01),.062+(zt-.062)*q**1.6,.0075-.0035*q)-H) for q in (.4,.7,1)]
        strand(pts,w,.85+.25*r.random(),.45,0,12,wave=0,wind=0)
# ---------- hat ----------
def hat_(c,col,under,brown,brz):
    H=A(c.H); O=H+V(0,.012,.066); M=np.array(Matrix.Rotation(-.20,3,'Y')@Matrix.Rotation(-.16,3,'X')); r0=.097
    sp=spline([(0,0,0),(0,.004,.08),(.008,.012,.16),(.04,.026,.225),(.095,.036,.25),(.145,.04,.232)]); c.hs=[O+M@A(sp(t)) for t in (0,.45,.75,1)]
    def wh(v):
        p=A(v); d=[np.linalg.norm(p-(O+M@A(sp(t/20)))) for t in range(21)]; k=int(np.argmin(d))/20; q=M.T@(p-O)
        if q[2]<.03 and np.linalg.norm(q[:2])>.045 and k<.3: return {'head':1}
        a=ss(.3,.55,k); b=ss(.62,.88,k); return {'head':1-a,'hat1':a*(1-b),'hat2':a*b}
    W('head'); tj=tears(3,40,.075,2.0,.01); jg=lambda a:.02-tj(a); ab=1.7; bs=lambda a:ss(1.0,.45,abs(wrap(a-ab)))
    Rb=lambda a:.30+.04*sin(a)**2-.035*max(0,cos(a))**2
    def br(u,v,dz=0):
        a=2*pi*u; k=r0*.86+(Rb(a)+jg(a)*ss(.55,1,v)-r0*.86)*v
        zz=-.03*v+.035*v*v*(.35+.9*max(0,sin(a)))+.04*v*sin(2*a+.6)+.022*v*v*sin(5*a+1)+.012*v*v*sin(9*a)+dz; return tuple(O+M@V(k*sin(a),-k*cos(a),zz))
    def cb(u,v):
        a=2*pi*u; q=mix(mix(col,'#4a3626',.35*ss(.75,.95,v)),'#0b0909',ss(.86,1,v)*.75); return mix(q,'#ff5a00',bs(a)*ss(.9,1,v)*.95)
    hl=[(.19,.70,.011,.1),(.2,.76,.006,.12),(.39,.80,.012,.08),(.4,.72,.006,.07),(.845,.74,.011,.09),(.835,.8,.006,.1),(.645,.84,.011,.07),(.067,.84,.008,.08),(.525,.68,.01,.09),(.295,.84,.007,.07)]
    sheet(br,128,9,'leather',cb,True,.007,flip=True,mask=holes(hl))
    tube(lambda t:A(br((ab-.9+1.8*t)/(2*pi),1.0,-.0035)),lambda t:.0052*sin(pi*t)**.5+.001,glow('#ff5a00',1.0),'#ff5a00',6,50,up=(0,0,1))
    r=random.Random(5)
    for i in range(13):
        a=ab-.8+1.6*i/12+.05*(r.random()-.5); p=A(br(a/(2*pi),.985)); h=(.022+.045*r.random())*(.5+.5*bs(a))+.012*(i%2)
        flame(p,h,.034,('#ff5a00','#ff9a10','#ff7a08')[i%3],(.012,.02,0),i)
    for i in range(4): a=ab-.5+.33*i; p=A(br(a/(2*pi),.9+.05*i))+V(.02*(i-1.5),.01,.11+.03*((i*7)%3)); gem(tuple(p),.005,.008,glow('#ff9a10',1.0),'#ff9a10',4)
    def cone(u,v,off=0):
        a=2*pi*u; p=A(sp(v)); q=un(A(sp(min(1,v+.01)))-A(sp(max(0,v-.01)))); Xv=un(np.cross([0,1,0],q)); Yv=np.cross(q,Xv)
        k=r0*(1-v)**.85+.004+off; k*=1+(.06*sin(v*30+2.2*sin(a+1))*min(1,v*6)*(1-.3*v)+.05*sin(3*a+9*v)*ss(.05,.4,v))*(0 if off else 1)*1.0
        return O+M@(p+Xv*k*sin(a)-Yv*k*cos(a))
    W(wh); sheet(lambda u,v:tuple(cone(u,v)),40,30,'leather',lambda u,v:mix(mul(col,.85+.4*abs(sin(v*30+2.2*sin(2*pi*u+1)))),'#4a3626',.3*ss(.6,1,v)),True)
    ell(tuple(cone(0,1)+M@V(.004,0,-.002)),.0075,'leather',col,8)
    for v0,v1,cl in ((.03,.085,brown),(.115,.14,mul(brown,.7))):
        sheet(lambda u,v:tuple(cone(u,v0+(v1-v0)*v,.0075+.002*sin(pi*v))),48,2,'leather',cl,True,.004)
    u0=.92; p=cone(u0,.058,.012); tx=un(cone(u0+.01,.058,.012)-p); tz=un(cone(u0,.07,.012)-p); buckle(p,tx,tz,np.cross(tx,tz),.017,.02,.004,brz)
    for u in (.2,.45,.7): stud(tuple(cone(u,.058,.0105)),.006,brz)
# ---------- staff ----------
def staff(c,g,gz,brz):
    W('hand.R'); gx,gy=g; iron='#26232a'; dkb=mul(brz,.62); P=lambda x,y,z:(gx+x,gy+y,z); Pr=lambda r,a,z:(gx+r*cos(a),gy+r*sin(a),z)
    tube([P(0,0,.09),P(0,0,1.53)],.0125,'iron',iron,9,84,twist=78,ridge=.22)
    tube([P(0,0,gz-.125),P(0,0,gz+.125)],lambda t:.0158+.0012*sin(t*88)**2,'leather','#5c3521',12,70)
    for z in (gz-.13,gz+.13,.45,.80,1.49): torus(P(0,0,z),.0165,.0062,'brass',dkb,n=16,tw=7)
    # foot: collar, barbs, spike down to the ground
    ell(P(0,0,.135),(.021,.021,.02),'iron',iron,12); gem(P(0,0,.215),.021,.04,'iron',mul(iron,1.3),6); torus(P(0,0,.17),.016,.006,'brass',dkb,n=14,tw=6)
    tube([P(0,0,.125),P(0,0,.0)],lambda t:.017*(1-t)**.75+.0007,'iron',iron,8,10)
    for i in range(4): a=i*pi/2+.4; tube([Pr(.012,a,.14),Pr(.034,a,.125),Pr(.043,a,.09),Pr(.036,a,.055)],lambda t:.0075*(1-t)**.7+.0006,'iron',iron,6,10)
    # lantern cage
    ell(P(0,0,1.53),(.021,.021,.019),'iron',iron,12); tube([P(0,0,1.54),P(0,0,1.57)],lambda t:.017+.043*t**.7,'iron',iron,14,6)
    torus(P(0,0,1.571),.059,.0065,'brass',dkb,n=24,tw=7); torus(P(0,0,1.80),.047,.0065,'brass',dkb,n=24,tw=7)
    for i in range(6): a=i*pi/3+pi/6; tube([Pr(.056,a,1.572),Pr(.075,a,1.63),Pr(.072,a,1.72),Pr(.047,a,1.80)],.0055,'iron',iron,6,16)
    tube([P(0,0,1.80),P(0,0,1.865)],lambda t:.05*(1-t)**1.25+.009,'iron',iron,12,8)
    for i in range(6):
        a=i*pi/3+pi/6; k=1 if i%2 else .72
        tube([Pr(.046,a,1.805),Pr(.046+.04*k,a,1.815),Pr(.046+.06*k,a,1.815+.06*k),Pr(.046+.04*k,a,1.815+.125*k)],lambda t:.009*(1-t)**.75+.0006,'iron',iron,6,12)
        if i%2: tube([Pr(.058,a,1.568),Pr(.09,a,1.548),Pr(.104,a,1.585),Pr(.092,a,1.628)],lambda t:.008*(1-t)**.75+.0006,'iron',iron,6,12)
    tube([P(0,0,1.86),P(.011,0,1.905),P(-.008,.004,1.945),P(.002,0,1.99)],lambda t:.0115*(1-t)**.7+.0006,'iron',iron,8,14,twist=9,ridge=.2)
    # fire: ember bed, bright core, orange tongues
    ell(P(0,0,1.578),(.046,.046,.014),glow('#ff4a00',1.0),'#ff4a00',14)
    pf=curve([(0,.6),(.25,1),(.7,.55),(1,.04)]); tube([P(0,0,1.58),P(.004,0,1.64),P(-.006,.003,1.71),P(.004,0,1.775)],lambda t:.036*pf(t),glow('#ffd040',1.0),'#ffd040',10,14)
    for i in range(6):
        a=i*pi/3+.2; h=.12+.06*((i*5)%3)/2; flame(Pr(.03,a,1.59),h,.042,('#ff5a00','#ff7a08')[i%2],(-.022*cos(a),-.022*sin(a),0),i*3+1)
    c.top=(gx,gy,1.68)
# =================== assemble ===================
def ignara():
    mats(); c=C(); c.name='Ignara'; c.w=.9; c.R=.115; c.fx=.125; c.J=dict(hip=.95,spine=1.08,chest=1.24,neck=1.47,head=1.63,knee=.50)
    skin='#efb896'; brz='#a8823a'; blk='#211c1e'; red='#74141f'; brown='#5c3a25'
    g=(-.50,-.16); gz=1.19; rs=.0165; E=A((-.275,.045,1.20)); f=un(V(g[0]-E[0],g[1]-E[1],0)); p=V(-f[1],f[0],0); k=.9
    Wr=A((g[0],g[1],gz))-p*(rs+.0135*k)-f*.078*k
    c.arm={'R':[(-.175,.0,1.43),tuple(float(q) for q in E),tuple(float(q) for q in Wr)],'L':[(.175,.0,1.43),(.255,.035,1.185),(.315,-.035,.965)]}
    c.H=Vector((0,0,c.J['head'])); c.T=make_T(c); c.S=make_S(c); c.bz=c.J['head']-.3; c.hz=c.J['head']-.55
    only=os.environ.get('IGN','').split(',') if os.environ.get('IGN') else None; do=lambda n:only is None or n in only
    if do('legs'):
        legs(c,'#3b3230')
        for s in (1,-1): boot(c,s,'#2a2120',brown,brz)
        W('thigh.R'); hoop((-.108,-.005,.725),.0875,.03,'leather',brown,(-.02,0,1),1,1,26,.005); buckle((-.108-.03,-.005-.0875*.93,.725),V(1,0,0),V(0,0,1),un(V(-.3,-1,0)),.013,.018,.0032,brz)
        hoop((-.108,-.005,.69),.0845,.014,'leather',mul(brown,.7),(-.02,0,1),1,1,26,.004)
    if do('body'):
        body(c,skin); corset(c,'#43362f','#231a17',brown,brz); collar(c,'#241d1e',brown,brz); sash(c,red)
        bracer(c,'#553523','#2c1e17',brz); arm_L(c,'#221c20','#19161a',brown,brz); pauldron(c,brz); cape(c,'#17161d')
    if do('skirt'):
        skirt(c,blk,red,'#96762f'); belts(c,brown,'#42291b',brz)
        pouch(c.S,1.25,1.03,.95,'#5a3824',brz,.036); pouch(c.S,2.3,1.035,.8,'#4a2e1f',brz,.036); pouch(c.S,-1.75,1.04,.85,'#523322',brz,.036)
        lantern(c.S,-.85,.985,1.09,brz); medallion(c.S,.45,.93,c.zB(.45),brz)
    if do('hands'):
        hand_R(c,(g[0],g[1],gz),rs,f,p,skin,'#3a2a22',k); hand_L(c,skin,'#19161a',k)
    if do('head'):
        head(c,skin)
        for s in (1,-1): eye(c,s,skin)
        brows_(c,'#5a1d0e'); mouth(c); freckles(c); hair(c,'#a82a0c','#e65a14','#6e1a0a','#ffae28')
    else: c.hs=[A(c.H)]*4
    if do('hat'): hat_(c,'#262022','#141112',brown,brz)
    if do('staff'): staff(c,g,gz,brz)
    else: c.top=(g[0],g[1],1.68)
    return c
