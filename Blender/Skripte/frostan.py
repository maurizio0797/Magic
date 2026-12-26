from figur import *
import os
# ---------- small tools ----------
def V(*a): return np.array(a,float)
def un(v): v=np.array(v,float); return v/(np.linalg.norm(v)+1e-12)
def rot_to(d): return Vector((0,0,1)).rotation_difference(Vector(un(d))).to_matrix().to_4x4()
def basis(x,y,z): return Matrix(((x[0],y[0],z[0]),(x[1],y[1],z[1]),(x[2],y[2],z[2]))).to_4x4()
def wrap(th): return (th+pi)%(2*pi)-pi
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
def sculpt(o,fn):
    for v in o.data.vertices: v.co=v.co+fn(v.co)
    o.data.update()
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
        a=ss(h,h-.22,z)*.94; b=.045+.075*ss(-.02,.12,y); L=ss(-b,b,x); kn=c.J['knee']; k=ss(kn+.08,kn-.27,z)*(.2+.55*ss(-.06,.10,y))
        return {'hips':1-a,'thigh.L':a*L*(1-k),'thigh.R':a*(1-L)*(1-k),'shin.L':a*L*k,'shin.R':a*(1-L)*k}
    return f
def cast(bvh,x,z,off=0,y0=-2,d=1):
    r=bvh.ray_cast(Vector((x,y0,z)),Vector((0,d,0)))
    if r[0] is None: return None
    return A(r[0])+A(r[1])*off
def digit(pts,r,nt,up,skin,glv=None,gl=.38,joints=(.4,.7),n=8,nail='#c9c2c6'):
    f=spline([A(p) for p in pts])
    def rad(t):
        b=1.5*sum(math.exp(-((t-j)/.07)**2) for j in joints); e=1 if t<.92 else max(.4,math.sqrt(max(0,1-((t-.92)/.085)**2)))
        return r*(1.07-.2*t)*(1+.11*b)*e
    tube(f,rad,'skin',skin,n,20,1,up=tuple(up))
    if glv: tube(lambda t:f(t*gl),lambda t:rad(t*gl)*1.16+.0005,'skin',skin,n,10,1,up=tuple(up))
    al=un(f(.97)-f(.88)); nt=un(A(nt)-al*(A(nt)@al)); sd=np.cross(al,nt); p=f(.925)+nt*r*.80
    ell(tuple(p),(r*.62,r*.85,r*.22),'skin',nail,8,rot=basis(sd,al,nt))
def chain(B,d,n,Ls,angs):
    pts=[A(B)]; a=0; out=[A(B)-A(d)*.006]
    for L,ang in zip(Ls,angs):
        a+=ang; dv=A(d)*cos(a)-A(n)*sin(a); pts.append(pts[-1]+dv*L); out+=[pts[-2]+dv*L*.5,pts[-1]]
    return out,A(n)*cos(a)+A(d)*sin(a)
def hand_L(c,skin,glv,k=.9):
    W('hand.L'); E,w=A(c.arm['L'][1]),A(c.arm['L'][2]); d=un(w-E); n=V(.93,-.36,0); n=un(n-d*(n@d)); s=np.cross(n,d)
    if s[1]>0: s=-s
    P=lambda a,b,e=0:w+d*a*k+s*b*k+n*e*k
    o=[ell(tuple(P(.043,0,0)),(.040*k,.047*k,.0135*k),'skin',skin,16,rot=basis(s,d,n) if np.dot(np.cross(s,d),n)>0 else basis(-s,d,n)),
       tube([w-d*.03,P(.01,0),P(.035,0)],lambda t:(.027+.006*t)*k/.9,'skin',skin,10,6,.72,up=tuple(n)),
       ell(tuple(P(.03,.028,-.006)),.017*k,'skin',skin,10)]
    bs=(.029,.0098,-.0095,-.0275)
    for b in bs: o.append(ell(tuple(P(.084,b,.004)),.0118*k,'skin',skin,8)); o.append(tube([P(.012,b*.35,.0105),P(.05,b*.8,.0125),P(.08,b,.0105)],.0034*k,'skin',skin,6,6))
    cavity(fuse(o,.0038,'skin',skin,3,.6),'#a39aa2',.0015,4,amt=.8)
    Ls=(.066,.074,.068,.054); rs=(.0084,.0088,.0083,.0072); sp=(.10,.02,-.05,-.13)
    for i in range(4):
        di=un(d+s*sp[i]); cu=(.34+.08*i,.5+.06*i,.36+.04*i); pts,nt=chain(P(.086,bs[i]),di,n,[Ls[i]*k*q for q in (.45,.3,.25)],cu)
        digit(pts,rs[i]*k,nt,s,skin,glv,.4)
    dt=un(d*.72+s*.6-n*.3); ntb=un(n*.5+s*.3); ntb=un(ntb-dt*(ntb@dt)); pts,nt=chain(P(.024,.034,-.004),dt,ntb,[q*k for q in (.036,.03,.026)],(.05,.22,.25))
    digit(pts,.0098*k,nt,np.cross(dt,ntb),skin,glv,.5,(.38,.7))
def hand_R(c,g3,rs,f,p,skin,glv,k=.9):
    W('hand.R'); z=V(0,0,1); g3=A(g3); Wr=A(c.arm['R'][2]); E=A(c.arm['R'][1]); fa=un(Wr-E)
    Q=lambda ph,r,dz=0:g3+(-p*cos(ph)+f*sin(ph))*r+z*dz
    Pc=g3-p*(rs+.0135*k)-f*.024*k
    o=[ell(tuple(Pc),(.047*k,.0145*k,.043*k),'skin',skin,16,rot=basis(f,p,z)),tube([Wr-fa*.03,Wr,Pc-f*.012*k],lambda t:.03+.004*t,'skin',skin,10,6,.72,up=tuple(p)),
       ell(tuple(Pc-f*.022*k+z*.026*k+p*.004),(.024*k,.016*k,.02*k),'skin',skin,10,rot=basis(f,p,z))]
    dzs=(.031,.0105,-.0095,-.029); rfs=(.0084,.0088,.0083,.0072); ph1=(4.15,4.3,4.15,3.85)
    for i in range(4): o.append(ell(tuple(Q(.8,rs+.0112*k,dzs[i]*k)),.0118*k,'skin',skin,8))
    cavity(fuse(o,.0038,'skin',skin,3,.6),'#a39aa2',.0015,4,amt=.8)
    for i in range(4):
        rf_=rfs[i]*k; rc=rs+rf_*.97; pts=[Q(.72+(ph1[i]-.72)*t,rc*(1+.05*sin(pi*t)),dzs[i]*k-.003*(i-1.5)*t) for t in np.linspace(0,1,10)]
        digit(pts,rf_,un(Q(ph1[i]-.25,1)-g3),z,skin,glv,.36,(.36,.68))
    rc=rs+.0098*k; pts=[Pc-f*.03*k+z*.036*k-p*.004,Q(-1.1,rc+.005,.047*k),Q(-1.8,rc+.002,.049*k),Q(-2.6,rc,.049*k),Q(-3.3,rc,.047*k)]
    digit(pts,.0098*k,un(Q(-3.1,1)-g3),z,skin,glv,.45,(.42,.72))
FACE=dict(ex=.0355,ez=-.006,w=.0165,Hu=.0040,Hl=.0056,tilt=.02,Re=.0245,dep=.60,slope=.46,lid=.0012)
def on(c,x,z,off=0):
    r=c.bvh.ray_cast(Vector((x,-2,c.H.z+z)),Vector((0,1,0)))
    if r[0] is None: return V(x,-.07,c.H.z+z)
    return A(r[0])+A(r[1])*off
def face_tools():
    e=FACE; w=e['w']; g=lambda a,b,sa,sb:math.exp(-(a/sa)**2-(b/sb)**2); mw=.0255
    def base(d):   # smooth egg with a narrow jaw; d = unit direction
        low=max(0,-d[2]); k=1-.13*low**2.4; y=d[1]*.094*(1-.10*low**2)
        if d[1]<0: y-=.036*low*math.exp(-(d[0]*1.7)**2)
        return (d[0]*k*.079,y+.008,d[2]*(.118 if d[2]>0 else .106))
    def Yb(x,z):
        dz=max(-1,min(1,z/(.118 if z>0 else .106))); low=max(0,-dz); k=1-.13*low**2.4; dx=x/(.079*k); q=max(1e-4,1-dx*dx-dz*dz)
        return -math.sqrt(q)*.094*(1-.10*low**2)-.036*low*math.exp(-(dx*1.7)**2)+.008
    zc=lambda x:-.0690-.0030*(abs(x)/mw)**2.0
    def lips(x,z):  # (upper thickness, lower thickness, q=z above mouth line)
        tp=max(0,1-(x/mw)**2); tu=.0036*tp**.6*(1-.2*math.exp(-(x/.0045)**2)); tl=.0052*tp**.7; return tu,tl,z-zc(x),tp
    def F(x,z):
        ax=abs(x); nz=.0195*ss(.040,-.036,z)**1.05*ss(-.058,-.043,z); sx=.0092+.0030*ss(.01,-.04,z)
        f=nz*math.exp(-(x/sx)**2)+.0036*g(x,z+.0385,.0105,.0075)+.0036*g(ax-.0112,z+.0445,.0052,.0055)-.0013*g(ax-.0064,z+.0482,.003,.0022)
        f+=.0045*g(x,z+.067,.026,.015)+.0055*g(x,z+.092,.017,.012)+.0015*g(ax-.036,z+.043,.026,.03)+.0085*g(ax-.030,z-.019,.034,.0075)+.0050*g(x,z-.019,.013,.010)-.0030*g(ax-.036,z+.016,.022,.008)+.0050*g(ax-.052,z+.024,.020,.011)-.0050*g(ax-.044,z+.058,.017,.020)-.0012*g(ax-.004,z-.022,.0025,.010)
        tu,tl,q,tp=lips(x,z)
        if tp>0:
            f+=.0022*tp**.3*math.exp(-((q+.001)/.0075)**2)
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
    sk=lin(skin)
    def col(u,v):
        x,y,z=pos(u,v); q=sk
        if y<-.02:
            ax=abs(x); g=ft['g']; s,dx,dz=ft['eyeloc'](x,z)
            q=mix(q,'#d3a7a1',.35*g(ax-.047,z+.03,.02,.014)); q=mix(q,'#d4a39c',.4*g(x,z+.04,.009,.009))      # slight redness: cheekbones, nose
            q=mix(q,'#a9a2ac',.32*math.exp(-(dx/(w*1.4))**2)*math.exp(-((dz-.003)/.013)**2))                       # cool shadow in the sockets
            q=mix(q,'#b3a8ad',.3*g(ax-.044,z+.058,.017,.022)+.2*g(ax-.07,z-.01,.012,.03))                         # hollow cheeks, temples
            q=mix(q,'#8a7f86',.6*g(ax-.0064,z+.0482,.003,.0022)); q=mix(q,'#e9e2df',.3*g(x,z+.014,.0038,.024)); q=mix(q,'#bfb0af',.3*g(ax-.0125,z+.022,.004,.022))
        return q
    nu,nv=104,60
    def keep(u,v):
        cs=[pos(u+a/nu,v+b/nv) for a in (-.5,.5) for b in (-.5,.5)]
        if all(p[1]>.045 for p in cs): return False      # back of the head is inside the hood
        return not all(p[1]<-.03 and ft['inside'](p[0],p[2]) for p in cs)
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
    return h
def eye(c,s,skin):
    W('head'); e=FACE; ft=c.ft; H=A(c.H); Re=e['Re']; w=e['w']; O=H+V(s*e['ex'],0,e['ez'])
    rs=[0,.09,.16,.185,.29,.39,.465,.495,.535,.65,.8,.9]; n=22; ir=.495
    def col(rho,a):
        if rho<.13: return lin('#10355c')
        if rho<ir-.02: return mix(mix(mix('#e8f8ff','#58b8f0',ss(.14,ir,rho)**1.3),'#ffffff',.4*max(0,-sin(a))**.7*(rho<.4)),'#3d6a98',.45*ss(.0,.9,sin(a)))
        if rho<ir+.03: return lin('#3d6a98')
        return mix(mix('#cdd2d9','#a3aab8',ss(.58,.9,rho)),'#8d93a3',.55*ss(-.1,.9,sin(a)))
    P=[];CC=[]; g0=(0,0)    # iris centre: both eyes look straight ahead
    for j,rho in enumerate(rs):
        for i in range(n):
            a=2*pi*i/n; dx=rho*Re*cos(a); dz=rho*Re*sin(a); P.append(tuple(O+V(dx,ft['eyeY'](dx,dz,s),dz))); CC.append(col(math.hypot(dx-g0[0],dz-g0[1])/Re,a))
    for i in range(n): P.append(tuple(A(P[(len(rs)-1)*n+i])+V(0,.006,0))); CC.append(lin('#b4bccb'))
    P.append(tuple(O+V(0,ft['eyeY'](0,0,s)+.02,0))); CC.append(lin('#b4bccb')); L=len(rs)
    F=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(L) for i in range(n) if j>0]+[(i,n+i,n+(i+1)%n) for i in range(n)]+[(L*n+(i+1)%n,L*n+i,(L+1)*n) for i in range(n)]
    mesh(P,F,lambda i:CC[i],'eye',None,True,0,False)
    gp=[];gf=[]
    for j,rho in enumerate((.19,.32,.45)):
        for i in range(16): a=2*pi*i/16; dx=rho*Re*cos(a); dz=rho*Re*sin(a); gp.append(tuple(O+V(dx,ft['eyeY'](dx,dz,s)-.00035,dz)))
    gf=[(j*16+i,(j+1)*16+i,(j+1)*16+(i+1)%16,j*16+(i+1)%16) for j in range(2) for i in range(16)]
    mesh(gp,gf,'#a9dcf5',glow('#a9dcf5',.45),None,True,0,False)
    ell(tuple(O+V(-.0045,ft['eyeY'](-.0045,.0018,s)-.0002,.0018)),(.0018,.0011,.0018),glow('#ffffff',1.0),'#ffffff',8)
    ell(tuple(O+V(.0042,ft['eyeY'](.0042,-.0052,s)-.0002,-.0052)),(.0011,.0006,.0011),glow('#ffffff',1.0),'#ffffff',6)
    # lash lines exactly on the lid edge
    def edge(fz,dx,lift): return O+V(dx,ft['eyeY'](dx,fz(dx,s),s)-e['lid']-lift,fz(dx,s))
    xs=[(-w+2*w*i/16)*s for i in range(17)]   # inner -> outer
    up=[edge(ft['zu'],dx,.0006) for dx in xs]; oc=up[-1]
    wing=[]
    tube(up+wing,lambda t:.0003+.0005*sin(pi*min(1,.1+t*.98))**.8,'eye','#6e6468',6,26,.7,up=(0,-1,.01))
    cr=[on(c,O[0]+dx,O[2]-c.H.z+ft['zu'](dx,s)+.0042+.0022*max(0,1-(dx/w)**2),.0002) for dx in xs[1:]]
    tube(cr,lambda t:.0003+.0007*sin(pi*t),'fein_skin','#cbb8b1',5,14,.5,up=(0,-1,.01))
    tube([edge(ft['zl'],dx,.0004) for dx in xs],lambda t:.0004+.0004*sin(pi*t),'eye','#c9b6b0',5,16,.7,up=(0,-1,.01))
def brows_(c,col):
    """flat brows of short fine hairs lying on the skin"""
    W('head'); r=random.Random(2); zb=lambda q:.0078+.0115*ss(0,.7,q)-.004*ss(.7,1,q)
    for s in (1,-1):
        tube([on(c,s*(.0075+.054*q),zb(q)+.0012,.0006) for q in np.linspace(0,1,9)],lambda t:.0036*(1-.55*t)*min(1,.5+t*5),'fein_braue',mul(col,.95),6,14,.35,up=(0,-1,.01))
        o=[]
        for i in range(46):
            q=(i+r.random())/46; x=.008+.05*q; z=zb(q)+.0012+r.uniform(-.0028,.0028)*(1-.5*q)
            L=.0075+.003*r.random(); an=.75-.95*q+r.uniform(-.2,.2)
            pts=[on(c,s*(x+L*cos(an)*k),z+L*sin(an)*k,.0014+.0005*sin(pi*k)) for k in (0,.5,1)]
            o.append(tube(pts,lambda t:.0013*(1-.75*t),'hair',mul(col,.85+.4*r.random()),4,2,.6))
        join(o)
def wrinkles(c):
    """frown lines, crow's feet, lines under the eyes, nasolabial folds"""
    W('head'); cl='#d1bdb4'; o=[]
    def ln(pts,wd=.0007,col=cl): o.append(tube([on(c,x,z,.00035) for x,z in pts],lambda t:.00025+wd*1.5*sin(pi*t)**.7,'fein_skin',col,4,8,.35))
    for s in (1,-1):
        ln([(s*.0045,.006),(s*.0038,.016),(s*.0052,.025)],.0009); ln([(s*.0105,.012),(s*.011,.021)],.0006)
        ln([(s*.0155,-.041),(s*.021,-.05),(s*.0255,-.06)],.001)
    join(o)
def mouth(c):
    W('head'); ft=c.ft; w=ft['mw']; H=A(c.H)
    def P(x,z,off): return tuple(H+V(x,ft['Yface'](x,z,ft['Yb'](x,z))-off,z))
    def up(u,v): x=(2*u-1)*w*.995; tu,tl,_,tp=ft['lips'](x,0); return P(x,ft['zc'](x)+v*tu,.0005+.0012*sin(pi*v)**.7*tp**.5)
    def lo(u,v): x=(2*u-1)*w*.995; tu,tl,_,tp=ft['lips'](x,0); return P(x,ft['zc'](x)-(1-v)*tl,.0005+.0017*sin(pi*v)**.7*tp**.5)
    sheet(up,26,4,'fein_lip',lambda u,v:mix('#9a8286','#a48d90',v))
    sheet(lo,26,4,'fein_lip',lambda u,v:mix('#a48d90','#b9a5a6',.5*sin(pi*u)**2*sin(pi*v)**2))
    tube([P(x,ft['zc'](x),.0007) for x in np.linspace(-w*.97,w*.97,15)],lambda t:.0004+.0007*sin(pi*t),'eye','#3a2c36',5,20,.8)
import bmesh
# =================== FROSTAN (ice mage) ===================
def sp(x,e): return math.copysign(abs(x)**e,x)
def fixn(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); return o
def weld(o,d=.0004):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=d); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); return o
def facet(o):
    o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons)); o.data.update(); return o
def join(objs):
    objs=[o for o in objs if o is not None]
    if len(objs)<2: return objs[0]
    for o in objs[1:]: G.parts=[p for p in G.parts if p[1]!=o]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); return objs[0]
def cavity(o,dark,k=.004,it=6,light=None,amt=1.0):
    """paint creases darker (and ridges lighter) into the vertex colours"""
    me=o.data; n=len(me.vertices); co=np.zeros(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.zeros(n*3); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
    e=np.zeros(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); s=co.copy(); deg=np.bincount(e.ravel(),minlength=n)[:,None]+1e-9
    for _ in range(it):
        acc=np.zeros_like(s); np.add.at(acc,e[:,0],s[e[:,1]]); np.add.at(acc,e[:,1],s[e[:,0]]); s=.5*s+.5*acc/deg
    h=np.einsum('ij,ij->i',co-s,no); ca=me.color_attributes['Col']; c=np.zeros(n*4,'f4'); ca.data.foreach_get('color',c); c=c.reshape(-1,4)
    t=(np.clip(-h/k,0,1)*amt)[:,None]; c[:,:3]=c[:,:3]*(1-t)+np.array(lin(dark))*t
    if light is not None: t=(np.clip(h/k,0,1)*amt)[:,None]; c[:,:3]=c[:,:3]*(1-t)+np.array(lin(light))*t
    ca.data.foreach_set('color',c.ravel()); return o
def _lst(n): return np.linspace(0,1,n+1) if isinstance(n,int) else np.array(n,float)
def sheet2(f,us,vs,mat,col,th=.01,closed=False,col_in=None,out=None,uv=None):
    """cloth with real thickness; outer side col, inner side col_in"""
    us=_lst(us); vs=_lst(vs)
    if closed: us=us[:-1]
    nu,nv=len(us),len(vs); P=np.array([[f(u,v) for u in us] for v in vs],float)
    du=(np.roll(P,-1,1)-np.roll(P,1,1)) if closed else np.gradient(P,axis=1)
    N=np.cross(du,np.gradient(P,axis=0)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12
    if out is None: D=(P-P.mean(axis=1,keepdims=True)) if closed else P*np.array([1,1,0.])
    else: D=np.broadcast_to(np.array(out,float),P.shape)
    if np.sum(N*D)<0: N=-N
    T=np.array([[th(u,v) if callable(th) else th for u in us] for v in vs])[:,:,None]; Q=P-N*T; n=nu*nv
    V_=[tuple(p) for p in P.reshape(-1,3)]+[tuple(p) for p in Q.reshape(-1,3)]
    co=[lin(col(u,v)) if callable(col) else lin(col) for v in vs for u in us]; ci=col_in if col_in is not None else col
    ci=[lin(ci(u,v)) if callable(ci) else lin(ci) for v in vs for u in us]; UV=[(u*4,v*4) for v in vs for u in us]*2
    if uv: UV=[uv(u,v) for v in vs for u in us]+[(.5,.5)]*(nu*nv)
    F=[]; cu=nu if closed else nu-1
    for j in range(nv-1):
        for i in range(cu):
            a=j*nu+i; b=j*nu+(i+1)%nu; F.append((a,b,b+nu,a+nu)); F.append((a+n,a+nu+n,b+nu+n,b+n))
    for j in (0,nv-1):
        for i in range(cu):
            a=j*nu+i; b=j*nu+(i+1)%nu; F.append((a,b,b+n,a+n))
    if not closed:
        for i in (0,nu-1):
            for j in range(nv-1):
                a=j*nu+i; b=a+nu; F.append((a,b,b+n,a+n))
    C_=co+ci; return fixn(mesh(V_,F,lambda i:C_[i],mat,UV,True))
def spike(p0,p1,r,mat,col,n=5,base=.2,tw=0,tipcol=None,rootr=.4):
    """faceted crystal / icicle, closed and welded, root p0 -> tip p1"""
    p0=A(p0,float); p1=A(p1,float); d=un(p1-p0); L=np.linalg.norm(p1-p0); a0=V(0,0,1) if abs(d[2])<.9 else V(1,0,0); X=un(np.cross(d,a0)); Y=np.cross(d,X)
    ring=lambda t,k:[tuple(p0+d*L*t+(X*cos(2*pi*i/n+tw)+Y*sin(2*pi*i/n+tw))*r*k*(1+.18*((i*7+int(tw*10))%3-1))) for i in range(n)]
    P=[tuple(p0)]+ring(.03,rootr)+ring(base,1)+[tuple(p1)]
    F=[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+i,1+(i+1)%n,1+n+(i+1)%n,1+n+i) for i in range(n)]+[(1+n+i,1+n+(i+1)%n,2*n+1) for i in range(n)]
    c0=lin(col); c1=lin(tipcol or col); C_=[c0]*(n+1)+[mix(c0,c1,.35)]*n+[c1]
    return fixn(mesh(P,F,lambda i:C_[i],mat,None,False))
def mats():
    def cp(src,name,bump=None,metal=None):
        m=G.mats[src].copy(); m.name=name; G.mats[name]=m
        for n in m.node_tree.nodes:
            if n.type=='BUMP' and bump is not None: n.inputs['Strength'].default_value=bump
            if n.type=='BSDF_PRINCIPLED' and metal is not None: n.inputs['Metallic'].default_value=metal
    cp('skin','fein_skin'); cp('hair','fein_braue',bump=.2); cp('skin','fein_lip'); cp('metal','silver',bump=.22); cp('hair','haar_fell',bump=.6); emb('fell','haar_fell',fur_image('frostan_fell'),'#f0f3f7',bump=.9,metal=0); cp('hair','bart_eis',bump=.3); cp('crystal','eis'); cp('cloth','wolle',bump=.16)
    for n in G.mats['wolle'].node_tree.nodes:      # soft felt noise instead of a weave (no moire)
        if n.type=='TEX_WAVE': n.inputs['Scale'].default_value=.25; n.inputs['Distortion'].default_value=0
# ---------- surfaces ----------
def hem_image(name,vb):
    """mask: silver vine with leaves and small rune diamonds inside the hem band (v<vb), black elsewhere"""
    from PIL import Image,ImageDraw,ImageFilter
    Wd,Ht=2048,2048; im=Image.new('L',(Wd,Ht),0); d=ImageDraw.Draw(im); hb=vb*Ht; yc=Ht-hb*.5; N=14; am=hb*.26
    for ph in (0,pi): d.line([(x,yc+am*sin(2*pi*N*x/Wd+ph)) for x in range(0,Wd+1,2)],fill=255,width=7)
    for i in range(2*N):
        x=(i+.5)*Wd/(2*N); q=hb*.10; d.polygon([(x-q,yc),(x,yc-q*1.3),(x+q,yc),(x,yc+q*1.3)],fill=255)
        x=i*Wd/(2*N)
        for sg in (-1,1): d.ellipse([x-5,yc+sg*hb*.38-5,x+5,yc+sg*hb*.38+5],fill=220)
    for y in (Ht-hb*.07,Ht-hb*.93): d.line([(0,y),(Wd,y)],fill=200,width=5)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),'f4')[::-1]/255; img=bpy.data.images.new(name,Wd,Ht); img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.repeat(a[:,:,None],4,2).ravel()); img.pack(); return img
def emb(name,base,img,gold,bump=1.2,metal=.5):
    """copy of a base material with metal thread (mask image over the UV map) stitched on top"""
    mt=G.mats[base].copy(); mt.name=name; t=mt.node_tree; N=t.nodes; L=t.links
    b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); bp=next(x for x in N if x.type=='BUMP')
    tex=N.new('ShaderNodeTexImage'); tex.image=img; tex.extension='REPEAT'
    uvn=N.new('ShaderNodeUVMap'); uvn.uv_map='UVMap'; L.new(uvn.outputs[0],tex.inputs[0])
    src=b.inputs['Base Color'].links[0].from_socket
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(tex.outputs[0],mx.inputs[0]); L.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*lin(gold),1); L.new(mx.outputs[2],b.inputs['Base Color'])
    q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(tex.outputs[0],q.inputs[0]); q.inputs[1].default_value=metal; L.new(q.outputs[0],b.inputs['Metallic'])
    h=bp.inputs['Height'].links[0].from_socket
    q2=N.new('ShaderNodeMath'); q2.operation='MULTIPLY_ADD'; L.new(tex.outputs[0],q2.inputs[0]); q2.inputs[1].default_value=bump; L.new(h,q2.inputs[2]); L.new(q2.outputs[0],bp.inputs['Height'])
    G.mats[name]=mt; return name
def make_T(c):
    wx=curve([(.84,.158),(.93,.170),(1.0,.165),(1.10,.152),(1.17,.150),(1.25,.170),(1.33,.194),(1.40,.198),(1.44,.176),(1.475,.085),(1.50,.058)])
    df=curve([(.84,.105),(.93,.11),(1.0,.105),(1.10,.10),(1.17,.10),(1.25,.112),(1.33,.120),(1.40,.104),(1.44,.08),(1.475,.055),(1.5,.048)])
    db=curve([(.84,.115),(.93,.125),(1.0,.11),(1.10,.095),(1.17,.095),(1.25,.105),(1.33,.112),(1.40,.105),(1.44,.09),(1.475,.058),(1.5,.05)])
    cy=curve([(.84,.01),(1.17,.0),(1.33,.012),(1.45,.02),(1.5,.02)]); c.wx=wx; c.cy=cy
    def f(th,z,off=0):
        s,c_=sin(th),cos(th); e=.85; x=(wx(z)+off)*sp(s,e); d=(df(z) if c_>0 else db(z))+off; return (x,cy(z)-d*sp(c_,e),z)
    return f
def make_K(c):
    zs=[.20,.4,.6,.8,.93,1.0,1.12,1.25,1.33,1.40,1.44,1.475,1.50]
    rx=curve(list(zip(zs,[.337,.309,.279,.253,.237,.221,.199,.200,.214,.218,.196,.10,.075])))
    rf=curve(list(zip(zs,[.24,.215,.19,.165,.148,.142,.136,.136,.142,.124,.10,.07,.062])))
    rb=curve(list(zip(zs,[.33,.285,.24,.20,.176,.160,.134,.128,.132,.124,.107,.074,.066]))); c.Krx=rx
    def f(th,z,off=0):
        s,c_=sin(th),cos(th); q=ss(1.10,.3,z); bk=ss(.3,-.5,c_); F=.055*sin(7*th+.6)+.035*sin(12*th+2+3*z)+.028*sin(4*th+5*z)+.035*bk*sin(9*th+1.3)
        k=1+q*(1.45*(F+1.8*F*abs(F))+.022)+.011*math.exp(-((z-1.15)/.04)**2)*sin(70*z+2.5*sin(3*th))*(.4+.6*bk)+.006*bk*sin(5*th+1)*ss(1.42,1.2,z)
        e=.9; x=(rx(z)*k+off)*sp(s,e); d=(rf(z) if c_>0 else rb(z))*k+off; return (x,c.cy(z)-d*sp(c_,e),z)
    return f
def w_coat(c):
    """coat body: torso/thigh weights; a little upper_arm only right at the armhole, never forearm"""
    t=w_torso(c); b=w_skirt(c); h=c.J['hip']
    def f(v):
        if v[2]<h: return b(v)
        d=t(v); sd='L' if v[0]>0 else 'R'; S=A(c.arm[sd][0]); k=.5*ss(.10,.04,float(np.linalg.norm(A(v)-S)))*ss(S[2]-.13,S[2]-.06,v[2])
        if k>0: d={q:w*(1-k) for q,w in d.items()}; d['upper_arm.'+sd]=k
        return d
    return f
# ---------- legs / boots ----------
def boot_M(c,s): return Matrix.Translation((s*c.fx,0,0))@Matrix.Rotation(s*.22,4,'Z')@Matrix.Diagonal((1.12,1.12,1,1))
def boot_ax(c,s,z):
    lx=-s*(c.fx-c.kx-.006)/1.12; y=float(np.interp(z,[.07,.16,.30,.46],[.03,.02,.012,.008])); return tuple(boot_M(c,s)@Vector((lx*max(0,(z-.07)/.39)**1.3,y,z)))
def legs(c,pant):
    T=c.T; fx=c.fx; kx=c.kx; W(w_legs(c))
    o=[sheet(lambda u,v:T(2*pi*u,.90+.18*v),40,8,'cloth',pant,True),ell((0,.008,.915),(.165,.112,.075),'cloth',pant,20),ell((0,.0,1.07),(.12,.08,.02),'cloth',pant,16)]
    rr=curve([(0,.095),(.22,.091),(.5,.068),(.56,.066),(.64,.054),(1,.040)])
    wr=lambda t:1+.08*sin(t*100)*math.exp(-((t-.5)/.085)**2)+.03*sin(t*38+1)*ss(.05,.25,t)
    for s in (1,-1):
        o.append(tube([(s*.088,.006,.96),(s*(.088+(kx-.088)*.5),-.004,.74),(s*kx,-.012,.51),boot_ax(c,s,.44),boot_ax(c,s,.30),boot_ax(c,s,.14)],lambda t:rr(t)*wr(t),'cloth',pant,14,44))
        o.append(ell((s*kx,-.03,.505),(.047,.04,.05),'cloth',pant,12)); o.append(ell((s*.05,.004,.875),(.06,.075,.07),'cloth',pant,12))
    b=fuse(o,.0095,'cloth',lambda v:mul(pant,.85+.25*ss(.4,1.0,v.z)),4,.27)
    def seat(co):       # pull in what is always hidden behind and beside the coat
        k=ss(.74,.86,co.z); return Vector((-co.x*.10*k*ss(.10,.16,abs(co.x))*ss(-.06,.0,co.y),-max(0,co.y-.02)*.5*k,0))
    sculpt(b,seat); cavity(b,'#353c4e',.004,6,amt=1.0)
def boot(c,s,bc,strap,met):
    L='L' if s>0 else 'R'; M0=G.M.copy(); G.M=boot_M(c,s)
    lx=-s*(c.fx-c.kx-.006)/1.12; cx=lambda z:lx*max(0,(z-.07)/.39)**1.3
    wt=lambda v:(lambda a:{'shin.'+L:1-a,'foot.'+L:a})(ss(.16,.08,v[2])); W(wt)
    rr=curve([(0,.044),(.12,.043),(.3,.047),(.62,.054),(1,.057)])
    def rs(t): z=.07+.39*t; return rr(t)*(1+.05*sin(z*140)*ss(.25,.14,z)*ss(.07,.11,z)+.022*sin(z*85+1)*ss(.2,.3,z))
    o=[ell((0,-.106,.036),(.040,.070,.027),'leather',bc,20),ell((0,-.04,.060),(.040,.08,.043),'leather',bc,20),ell((0,.03,.086),(.039,.046,.05),'leather',bc,20),
       tube([(cx(z),y,z) for z,y in ((.07,.03),(.16,.02),(.30,.012),(.46,.008))],rs,'leather',bc,18,34)]
    up_=fuse(o,.006,'leather',lambda v:mul(bc,.75+.5*ss(.0,.3,v.z)),3,.24); cavity(up_,'#0c0d10',.003,5,light=mul(bc,1.5),amt=.7)
    Mi=G.M.inverted(); N_=40; rad=[0]*N_; cy_=-.045
    for v in up_.data.vertices:
        q=Mi@v.co
        if q.z<.055: i=int(((math.atan2(q.x,-(q.y-cy_))%(2*pi))/(2*pi))*N_)%N_; rad[i]=max(rad[i],math.hypot(q.x,q.y-cy_))
    rad=[(rad[i-1]+2*rad[i]+rad[(i+1)%N_])/4+.0015 for i in range(N_)]
    ol=[(rad[i]*sin(2*pi*(i+.5)/N_),cy_-rad[i]*cos(2*pi*(i+.5)/N_)) for i in range(N_)]
    zt=lambda x,y:.025+.022*ss(-.07,.02,y); zb=lambda x,y:.027*ss(-.078,-.05,y)*ss(-.002,-.022,y)
    prism(ol,zb,zt,'leather','#121316',.97)
    tube([(x,y,zt(x,y)-.0035) for x,y in ol+ol[:1]],.0032,'leather','#33363f',6,60,loop=True,up=(0,0,1))
    for cen,R,ax,sy in (((0,.016,.128),.0495,(0,-.32,1),1.12),((cx(.245),.014,.245),.0525,(0,0,1),1.0),((cx(.345),.011,.345),.0565,(0,0,1),1.0)):
        X=hoop(cen,R,.022,'leather',strap,ax,1,sy,26,.005); p=Vector(cen)+X@Vector((s*R*.72,-R*sy*.75,0)); nn=A(X@Vector((s*.7,-.72,0)))
        buckle(p,A(X@Vector((.72,s*.7,0))),A(X@Vector((0,0,1))),nn,.011,.014,.0028,met,'silver')
        stud(Vector(cen)+X@Vector((-s*R*.75,-R*sy*.72,0))+Vector(A(X@Vector((-s*.7,-.72,0)))*.005),.0045,met,'silver')
    cf=lambda u,v:(cx(.42)+(.0585+.008*v+.003*sin(10*pi*u))*sin(2*pi*u),.008-(.0585+.008*v+.003*sin(10*pi*u))*cos(2*pi*u),.395+.07*v)
    sheet(cf,28,3,'leather',mul(strap,1.25),True,.008)
    tube(lambda t:A(cf(t,1))+V(.0*t,0,.001),.005,'leather',mul(strap,.7),6,28,loop=True,up=(0,0,1))
    G.M=M0
# ---------- torso ----------
def tunic(c,navy,skin):
    T=c.T; W(w_torso(c))
    o=[sheet(lambda u,v:T(2*pi*u,1.0+.475*v),44,16,'cloth',navy,True),ell((0,.006,1.01),(.15,.095,.02),'cloth',navy,16),ell((0,.02,1.468),(.08,.055,.016),'cloth',navy,16),
       tube([(0,.026,1.43),(0,.021,1.505)],.057,'cloth',navy,14,4)]
    for s in (1,-1): o.append(tube([(s*.035,.032,1.487),(s*.10,.024,1.464),(s*.168,.008,1.44)],lambda t:.025+.013*t,'cloth',navy,10,8))
    b=fuse(o,.0065,'wolle',lambda v:mul(navy,.95+.35*ss(1.0,1.45,v.z)),4,.22); c.bvb=BVHTree.FromObject(b,bpy.context.evaluated_depsgraph_get())
    tube([(0,.022,1.47),(0,.015,1.53),(0,.009,1.59)],.049,'skin',mul(skin,.8),12,6)
    torus((0,.021,1.506),.055,.007,'eis','#b3cfe4',n=24,tw=6)
    for x in np.linspace(-.06,.06,9): tube(lambda t,x=x:(lambda z:A(T(math.asin(x/c.wx(z)),z,.0025)))(1.16+.3*t),.0022,'wolle',mul(navy,1.25),4,14)
    W(w_skirt(c)); sheet(lambda u,v:T(2*pi*u,1.11-.18*v,.008+.012*v),48,6,'wolle',lambda u,v:mul(navy,.9-.15*v),True,.006)
def belts(c,lea,lea2,met):
    T=c.T; W(w_torso(c)); zA=lambda th:1.137+.005*sin(th+.3); zB=lambda th:1.090-.02*sin(th-.25); c.zB=zB
    for zf,h,off,col in ((zA,.036,.012,lea),(zB,.028,.019,lea2)):
        sheet(lambda u,v:T(2*pi*u,zf(2*pi*u)+h*(v-.5),off+.003*sin(pi*v)),64,3,'leather',col,True,.006)
        for q in (-.5,.5): tube(lambda t:A(T(2*pi*t,zf(2*pi*t)+h*q*.78,off+.002)),.0028,'leather',mul(col,.5),4,40,loop=True,up=(0,0,1))
    p,tx,tz,n=frame_on(T,.0,zA(0),.017); buckle(p,tx,tz,n,.021,.024,.0045,met,'silver')
    ell(tuple(p+n*.002),(.012,.012,.004),'silver',mul(met,.7),10,rot=basis(tx,tz,n))
    p,tx,tz,n=frame_on(T,.42,zB(.42),.0235); buckle(p,tx,tz,n,.015,.018,.0036,met,'silver')
    for th in (-.3,-.48,.3,.48,-2.2,2.2,pi): stud(T(th,zA(th),.0155),.0048,met,'silver')
    for th in (-.5,-.3,-.1,.1,.75): stud(T(th,zB(th),.0225),.004,met,'silver')
def tab_y(x,z): return -(.130+.010*ss(1.08,.8,z))+1.2*x*x+.004*sin(40*x+6*z)
def tabard(c,navy,met):
    for s in (1,-1):
        Ls='L' if s>0 else 'R'; W(lambda v,Ls=Ls:(lambda a:{'hips':1-a,'thigh.'+Ls:a})(ss(1.02,.85,v[2])*.92))
        def f(u,v,o=0): x=s*(.005+.086*u*(1-.10*v)); zb=.75+.13*u; z=1.072-(1.072-zb)*v; return (x,tab_y(x,z)-o,z)
        o=sheet2(f,8,14,'wolle',lambda u,v:mul(navy,1.15-.3*v),.006,out=(0,-1,0)); cavity(o,'#0e1428',.002,3)
        tube([f(1,t,.002) for t in np.linspace(.02,1,10)]+[f(u,1,.002) for u in np.linspace(.85,0,8)]+[f(0,t,.002) for t in np.linspace(.9,.1,6)],.0036,'silver',met,5,60,.7,up=(0,-1,0))
def vials(c,met):
    T=c.T; W(w_torso(c)); o=[]; gl=glow('#58c2ff',.9)
    for x in (-.05,0,.05):
        th=math.asin(x/c.wx(1.09)); pb=A(T(th,c.zB(th)-.012,.02)); yv=tab_y(x,1.0)-.026; top=V(x,yv,1.035)
        tube([pb,pb+V(0,-.012,-.02),top+V(0,0,.004)],.0035,'leather','#22242c',5,6)
        torus(tuple(top),.007,.0022,'silver',met,'Y',n=12,tw=5)
        tube([top-V(0,0,.006),top-V(0,0,.022)],lambda t:.0085+.002*sin(pi*t),'silver',met,8,3)
        o.append(spike(top-V(0,0,.014),top-V(0,0,.088),.0165,gl,'#58c2ff',6,base=.3,tw=x*40,rootr=.6))
        ell(tuple(top-V(.003,.0125,.04)),(.0035,.0015,.009),glow('#ffffff',1.0),'#ffffff',6)
        spike(top-V(0,0,.074),top-V(0,0,.103),.0065,'silver',mul(met,.7),6,base=.25,rootr=.9)
    join(o)
# ---------- coat ----------
HW=[(.22,.258),(.45,.222),(.7,.176),(.95,.134),(1.12,.112),(1.24,.098),(1.32,.088),(1.42,.070),(1.485,.056)]
SEAM='#8d99ae'; ICE='#9db6d8'
def coat(c,white,blue,lining,met):
    K=c.K; W(w_coat(c)); z0,z1=.22,1.485; e=.9
    hw=curve(HW); op=lambda z:math.asin(min(.97,(hw(z)/c.Krx(z))**(1/e))); gap=lambda z:.13*ss(.82,.22,z)**1.3
    c.cop=op; c.cth=lambda s,u,z:s*(op(z)+(pi-gap(z)-op(z))*u)
    vb=.065/(z1-z0); vs=[0,vb*.5,vb,vb+.004]+list(np.linspace(vb+.035,1,32)); zv=lambda v:z0+(z1-z0)*v
    emb('wolle_saum','wolle',hem_image('frostan_saum',vb),'#c3c9d3')
    for s in (1,-1):
        f=lambda u,v,s=s:K(c.cth(s,u,zv(v)),zv(v))
        def col(u,v):
            if v<=vb+1e-6: return mix(mul(blue,.8),blue,v/vb)
            q=mix(white,ICE,.55*ss(.09,0,u)+.6*ss(.30,vb,v)+.2*ss(.97,1,u)*ss(.4,.1,v)); z=zv(v); sm=0
            for th0,za,zb_ in ((pi-.8,1.38,z0+.075),(op(1.2)+.42,1.40,1.02)):
                if zb_<=z<=za: us_=(th0-op(z))/(pi-gap(z)-op(z)); sm=max(sm,math.exp(-((u-us_)/.016)**2))
            return mix(q,SEAM,.45*sm+.3*math.exp(-((u-.03)/.012)**2)*(z<1.25))
        o=sheet2(f,50,vs,'wolle_saum',col,lambda u,v:.010+.017*ss(.01,.06,v)*ss(.42,.20,v),False,col_in=lining,uv=lambda u,v:(u,v)); cavity(o,'#7d8ba6',.007,9,amt=1.0)
        zb=z0+.065
        tube(lambda t,s=s:A(K(c.cth(s,t,zb),zb,.0025)),.0036,'silver',met,6,50,up=(0,0,1))
        pth=seg([(s*1.25,.985),(s*1.66,.925)]); band_on(K,pth,.04,.0015,'wolle','#bcc4d2',.005,12,.003)
    band_on(K,seg([(pi-.42,1.105),(pi+.42,1.105)]),.045,.0015,'wolle','#c0c7d4',.005,16,.003)
    for q in (-1,1): stud(K(pi+q*.34,1.105,.009),.0085,met,'silver')
def sleeve(c,s,white,furc):
    L='L' if s>0 else 'R'; W(w_arm(c,L)); S_,E,Wr=[A(q) for q in c.arm[L]]; end=E+(Wr-E)*.40
    ru=curve([(0,.066),(.3,.064),(.75,.058),(1,.056)])
    o=[ell(S_+V(-s*.006,0,-.004),(.068,.068,.058),'cloth',white,14),tube([S_,E],lambda t:ru(t)*(1+.012*sin(t*9+2)),'cloth',white,12,30),ell(E,.057,'cloth',white,12),
       tube([E,end],lambda t:(.056-.003*t),'cloth',white,12,14)]
    b=fuse(o,.0062,'wolle',lambda v:mix(white,ICE,.4*ss(1.25,.95,v.z)),2,.42)
    u1=un(E-S_); L1=np.linalg.norm(E-S_); u2=un(end-E); e1=un(np.cross(u1,V(0,1,0))); e2=np.cross(u1,e1)
    def fold(co):       # diagonal folds at armpit and elbow
        p=A(co); t=float((p-S_)@u1)/L1
        if t<1.0: rd=(p-S_)-u1*((p-S_)@u1); a=math.atan2(rd@e1,rd@e2); am=.0042*math.exp(-((t-.93)/.2)**2)+.0035*math.exp(-((t-.18)/.13)**2)*ss(-.3,.6,cos(a-(1.2 if s>0 else -1.2))); ph=40*t+2*a
        else: rd=(p-E)-u2*((p-E)@u2); t2=float((p-E)@u2)/L1; a=math.atan2(rd@e1,rd@e2); am=.0042*math.exp(-(t2/.22)**2); ph=40+46*t2-2*a
        return Vector(un(rd)*am*(sin(ph)+.4*sin(2.3*ph+1)))
    sculpt(b,fold); cavity(b,'#7d8ba6',.004,6,amt=.75)
    # stiff pointed shoulder cap with fur edge
    W({'chest':.6,'upper_arm.'+L:.4})
    def cp(u,v):
        x=-.05+.092*v; wy=.058*(1-v**2.4)**.8+.004; y=(2*u-1)*wy; z=.058*math.sqrt(max(0,1-((x+.006)/.08)**2*.6-(y/.08)**2*.8))+.010+.012*ss(.6,1,v)**1.5
        return (S_[0]+s*x,S_[1]+y,S_[2]-.004+z)
    sheet2(cp,8,10,'wolle',lambda u,v:mix(white,ICE,.1+.25*v),.016,out=(s*.4,0,1))
    d=un(Wr-E); X=rot_to(d); W('forearm.'+L)
    for i,(t,R,r_) in enumerate(((.31,.058,.0115),(.38,.057,.011),(.445,.055,.0105))):
        torus(tuple(E+(Wr-E)*t),R-.006,r_+.004,'wolle',mix(white,ICE,.2+.22*i),rot=X,n=22,tw=8)
def bracer(c,s,lea,dark,met):
    L='L' if s>0 else 'R'; W('forearm.'+L); E,Wr=A(c.arm[L][1]),A(c.arm[L][2]); d=un(Wr-E); Ln=np.linalg.norm(Wr-E); X=rot_to(d)
    rf=curve([(0,.046),(.4,.045),(.7,.037),(1,.030)]); P=lambda t:E+d*Ln*t
    tube([P(.3),P(.6),P(1.0)],lambda t:rf(.3+.7*t)-.002,'leather',dark,12,8)
    def f(u,v):
        t=.46+.50*v; a=2*pi*u; R=rf(t)+.005+.005*ss(.2,0,v)+.002*ss(.85,1,v); return tuple(Vector(P(t))+X@Vector((R*sin(a),-R*cos(a),0)))
    sheet(f,24,10,'leather',lambda u,v:mul(lea,.85+.35*sin(pi*v)),True,.005)
    b0=V(-.2,-1,.5) if s<0 else V(.6,-.8,0); b=un(b0-d*(b0@d)); sd=np.cross(d,b)
    for t in (.56,.72,.88):
        R=rf(t)+.008; hoop(P(t),R,.017,'leather',dark,d,1,1,22,.004); buckle(P(t)+b*(R+.003),sd,d,b,.009,.0115,.0024,met,'silver')
    for t,k in ((.46,.011),(.965,.0075)): torus(tuple(P(t)),rf(t)+k,.0038,'leather',mul(dark,.8),rot=X,n=24,tw=6)
# ---------- fur ----------
FROOT,FTIP='#c3cedb','#e6ebf1'
def fur_image(name):
    """fine strands running along U (flow direction), for the painted fur"""
    rg=np.random.RandomState(3); Hh,Ww=1024,512; a=rg.rand(Hh,24); a=np.repeat(a,Ww//24+1,1)[:,:Ww]
    k=np.hanning(61); k/=k.sum(); a=np.apply_along_axis(lambda r_:np.convolve(np.r_[r_[-30:],r_,r_[:30]],k,'valid'),1,a)
    b=rg.rand(Hh//8,6); b=np.repeat(np.repeat(b,8,0),Ww//6+1,1)[:,:Ww]; a=.7*a+.3*b
    a=(a-a.min())/(a.max()-a.min()); a=np.clip((a-.25)*1.7,0,1).astype('f4')
    img=bpy.data.images.new(name,Ww,Hh); img.colorspace_settings.name='Non-Color'; img.pixels.foreach_set(np.repeat(a[:,:,None],4,2).ravel()); img.pack(); return img
def tuft(p,n,d,L,w,h=.006,curl=0,m=4,tw=0):
    """large tapered lock for the fur edges, root p (inside the fur body), surface normal n, flow d"""
    p=A(p); n=un(n); d=un(A(d)-n*(A(d)@n)); sd=np.cross(n,d); up=n*cos(tw)+sd*sin(tw)
    pts=[p,p+n*h+d*L*.34+sd*curl*L*.3,p+n*h*.45+d*L*.72+sd*curl*L*.2,p-n*h*.9+d*L]
    return tube(pts,lambda t:w*(.8+.2*min(1,t*3))*(1-t**1.6)**.75+.001,'fell',lambda t:mix(FROOT,FTIP,.35+.4*t),6,m,.34,up=tuple(up),uvs=.25)
def fur_collar(c,col):
    """one wide shawl collar: thick continuous softly lumpy fur body with painted strands, larger tufts only along the outer edge"""
    K=c.K; W(w_torso(c)); op=c.cop; r=random.Random(4); rxk=c.Krx; zo=1.405
    wl=lambda z:.012+.115*ss(1.265,1.40,z); zl=lambda th:zo-.012*ss(1.3,2.7,th); thI=op(1.484); thO=thI+wl(1.484)/rxk(zo)
    def I(v):
        if v<.5: z=1.262+(1.484-1.262)*(v/.5); return (op(z)-.004/rxk(z),z)
        return (thI+(pi-thI)*((v-.5)/.5),1.484)
    def O(v):
        if v<.5: zi=1.262+(1.484-1.262)*(v/.5); z=1.262+(zo-1.262)*(v/.5); return (op(zi)+wl(zi)/rxk(z),z)
        th=thO+(pi-thO)*((v-.5)/.5); return (th,zl(th))
    def off(u,v):
        uu=min(1,max(0,u)); k=ss(.42,.6,v); dome=sin(pi*uu)**.55; back=ss(.25,.7,uu)*sin(pi*min(1,uu*1.02))**.4
        return .004+(.026*(dome*(1-k)+back*k)*(.4+.6*ss(0,.14,v)))*(1+.24*sin(31*v+7*uu)*sin(9*uu+40*v)+.12*sin(57*v+3*uu))
    def P(s,u,v,o_=None):
        a,b=I(v),O(v); return A(K(s*(a[0]+(b[0]-a[0])*u),a[1]+(b[1]-a[1])*u,off(u,v) if o_ is None else o_))
    def tooth(v,sd):      # irregular pointed locks along the outer edge, part of the body mesh
        q=v*26+.37*sd; i=int(q); fr=q-i; hh=(sin(i*12.9898+sd*4.1)*43758.5453)%1; return (.18+.34*hh)*max(0,1-abs(fr-.5)*2)**.75*(.35+.65*ss(0,.1,v))
    for s in (1,-1):
        U=lambda u,v:-.03+(1.06+tooth(v,s)*ss(.55,1,u))*u
        sheet2(lambda u,v:tuple(P(s,U(u,v),v+.012*ss(.6,1,u)*(1 if v>.5 else -1)*0)),12,104,'fell',lambda u,v:mix(FROOT,FTIP,.25+.35*sin(pi*min(1,u*1.1))+.25*ss(.85,1,u)),lambda u,v:off(U(u,v),v)+.004,out=None,uv=lambda u,v:(u*.5,v*3))
def clasps(c,met):
    K=c.K; W(w_torso(c))
    for s in (1,-1):
        z=1.268; th=s*(c.cop(z)+.016/c.Krx(z)); p,tx,tz,n=frame_on(K,th,z,.024); X=basis(tx,tz,n); p=A(p)
        ell(tuple(p),(.014,.014,.007),'silver',met,12,rot=X); torus(tuple(p+n*.003),.014,.004,'silver',mul(met,.8),rot=X,n=16,tw=6)
        for a in (0,2*pi/3,4*pi/3):
            a2=a+(pi if s>0 else 0); d=tx*cos(a2)+tz*sin(a2); tube([p+d*.012,p+d*.024+n*.003,p+d*.036],lambda t:.0075*sin(pi*min(1,.25+t*.75))**.7+.0008,'silver',met,6,8,.5,up=tuple(n))
        d=-s*tx; tube([p+d*.01+n*.004,p+d*.03+n*.006,p+d*.045+n*.0],.0042,'silver',mul(met,.9),6,8); ell(tuple(p+d*.045),.0065,'silver',met,8)
        ell(tuple(p+n*.008),(.006,.006,.004),glow('#8fd8ff',.6),'#8fd8ff',8,rot=X)
# ---------- hood ----------
def w_hood(v):
    z=v[2]; k=ss(1.585,1.515,z); k2=ss(1.56,1.49,z); return {'head':1-k,'neck':k*(1-k2),'chest':k*k2}
def hood(c,white,furc):
    """rounded crown with a soft peak, widening like a tent into a mantle that drapes over the shoulders"""
    H=A(c.H); e=.9; W(w_hood); zc=-.03
    HS=.88; cyz=lambda zr:.012+.048*ss(.06,.163,zr)**1.3
    rx=curve([(zc,.096),(0.0352,.095),(0.0880,.084),(0.1232,.067),(0.1408,.053),(0.1514,.040),(0.1584,.026),(0.1628,.0)])
    rf=curve([(zc,.100),(0.0352,.106),(0.0880,.100),(0.1232,.078),(0.1408,.060),(0.1514,.044),(0.1584,.028),(0.1628,0)])
    rb=curve([(zc,.112),(0.0352,.112),(0.0880,.100),(0.1232,.080),(0.1408,.062),(0.1514,.046),(0.1584,.029),(0.1628,0)])
    F_=lambda th:.5+.5*(.62*sin(11*th+.5)+.38*sin(17*th+2.1))
    def crown(th,zr):
        s,c_=sin(th),cos(th); k=1+.010*sin(4*th+22*zr)*ss(.14,.04,zr)+.07*(F_(th)-.5)*ss(.3,-.4,c_)*ss(.125,zc,zr)**1.5; return A((rx(zr)*k*sp(s,e),cyz(zr)-(rf(zr) if c_>0 else rb(zr))*k*sp(c_,e),zr))
    def hem(th):
        s,c_=sin(th),cos(th); zr=-.132-.058*max(0,c_)**2-.075*max(0,-c_)**2-.035*math.exp(-(wrap(th-pi)/.4)**2)
        return A((.192*sp(s,e),.015-(.150 if c_>0 else .180)*sp(c_,e),zr))
    def tent(th,t):
        a=crown(th,zc); b=hem(th); q_=.35*t+.65*t**1.9; p=a+(b-a)*A((q_,q_,t)); fo=F_(th); k=1+.17*t**1.25*fo
        p[0]*=k; p[1]=(p[1]-.015)*k+.015; p[2]+=-.006*sin(pi*t)+.024*t*t*(fo-.5)+.006*sin(pi*t)*sin(9*th+1); return p
    hwo=lambda zr:.072*math.sqrt(max(0,1-(zr/.060)**2)) if zr>0 else .072
    def a(zr): return 0. if zr>=.060 else math.asin(min(.98,(hwo(zr)/max(rx(zr),1e-4))**(1/e)))
    zl=[.1628,.158,.151,.141,.123,.106,.088,.074,.066,.060,.057,.050,.040,.026,.010,-.01,zc]; tl=[.1,.2,.32,.44,.56,.68,.8,.9,1.0]; nv=len(zl)+len(tl)-1; at=a(zc)
    def S(th,j): return crown(th,zl[j]) if j<len(zl) else tent(th,tl[j-len(zl)])
    def g(u,v): j=int(round(v*nv)); q=a(zl[j]) if j<len(zl) else at; return tuple(H+S(q+(2*pi-2*q)*u,j))
    o=sheet(g,64,nv,'wolle',lambda u,v:mix(white,'#a7b3c9',.4*ss(.6,1,v)),False,0); weld(o)
    m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.009; m.offset=-1; bake(o); cavity(o,'#7d8ba6',.006,7,amt=1.0)
    c.hs=[H+V(0,.02,q) for q in (.05,.09,.125,.16)]
    # thin fur border round the face opening, running down the front edges of the mantle
    r=random.Random(9); D=[]      # dense rim samples (point, outward direction, surface normal)
    def side(sg):
        L_=[(tent(sg*at,1-q),tent(sg*(at+.12),1-q)) for q in np.linspace(0,1,40)]
        L_+=[(crown(sg*a(z),z),crown(sg*(a(z)+.15),z)) for z in np.linspace(zc,0,8)[1:]]
        for q in np.linspace(0,pi/2,18)[1:]: z=.060*sin(q); L_.append((crown(sg*a(z),z),crown(sg*(a(z)+.15*cos(q)+.001),z+.02*sin(q))))
        return [(H+p,un(q-p)) for p,q in L_]
    D=side(-1)+side(1)[::-1][1:]
    P_=np.array([p for p,_ in D]); dd=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; st=[]
    for s_ in np.arange(.004,dd[-1],.0128):
        i=int(np.searchsorted(dd,s_)); i=min(max(i,1),len(D)-1); st.append(D[i])
    N_=[]
    for i,(p,od) in enumerate(st):
        al=un(st[min(i+1,len(st)-1)][0]-st[max(i-1,0)][0]); n=np.cross(al,od); n=n if n@((p-H-V(0,.02,-.05))*[1,1,.6])>0 else -n; N_.append(un(n))
    PP=np.array([p for p,_ in st]); OD=np.array([od for _,od in st]); NN=np.array(N_); m_=len(st)-1
    def ip(Q,v): x=v*m_; i=min(m_-1,int(x)); return Q[i]+(Q[i+1]-Q[i])*(x-i)
    def tooth(v):
        q=v*m_*.62; i=int(q); fr=q-i; hh=(sin(i*12.9898)*43758.5453)%1; return (.010+.022*hh)*max(0,1-abs(fr-.5)*2)**.75
    def dome(u,v): return .003+.0125*sin(pi*min(1,u*1.25))**.5*(1+.2*sin(v*m_*1.3)*sin(v*m_*.41+1))
    def strip(u,v):
        od=un(ip(OD,v)); n=un(ip(NN,v)); return tuple(ip(PP,v)+od*(-.007+(.03+tooth(v)*ss(.5,1,u))*u)+n*(dome(u,v)-.012*u*u*ss(.6,1,u)))
    sheet2(strip,9,m_*3,'fell',lambda u,v:mix(FROOT,FTIP,.3+.4*sin(pi*min(1,u*1.15))+.2*ss(.85,1,u)),lambda u,v:dome(u,v)+.002,out=None,uv=lambda u,v:(u*.3,v*4))
    # crystal wings at the temples
    W('head')
    for s in (1,-1):
        p=H+crown(s*1.35,.066)-V(s*.004,0,0); o=[]
        for d,L,rr in (((.5,-.12,.85),.08,.014),((.8,-.05,.6),.058,.013),((.98,.0,.2),.038,.011),((.25,-.15,.97),.048,.011),((.75,.25,.65),.045,.011)):
            d=un(V(d[0]*s,d[1],d[2])); o.append(spike(p-d*.012,p+d*L,rr,'eis','#7fa9cf',5,base=.18,tw=L*50,tipcol='#e2f0f8'))
        join(o)
# ---------- beard / icicles ----------
def beard(c,base,tip,dark):
    H=A(c.H); W('head'); r=random.Random(5); pf=curve([(0,.6),(.22,1),(.7,.55),(1,.03)])
    ell(tuple(H+V(0,-.038,-.096)),(.060,.046,.030),'bart_eis',mix(dark,base,.4),14)
    zt=lambda ax:float(np.interp(ax,[0,.02,.03,.05,.078],[-.081,-.080,-.066,-.046,-.014]))
    def st(x,zr,L,w,sh=1,lean=0):
        zc=max(zr,-.092); y0=(on(c,x,zc,0)-H)[1]+max(0,-.092-zr)*.8; sx=math.copysign(1,x) if x else 0; j=r.uniform(-.004,.004)
        pts=[(x,y0+.005,zr+.008),(x+sx*lean*.3+j,y0-.009,zr-.010),(x*.95+sx*lean*.8-j,y0-.014,zr-.010-L*.5),(x*.9+sx*lean+j*.5,y0-.010,zr-.010-L)]
        a=mul(mix(base,dark,r.random()*.7),sh)
        tube([H+A(p) for p in pts],lambda t:w*pf(t),'bart_eis',lambda t:mix(a,tip,ss(.45,1,t)**1.5),5,8,.6,up=(x*6,-1,.01))
    for q,(n_,dz,L,w) in enumerate(((21,0,.026,.0062),(20,-.014,.032,.0066),(18,-.03,.038,.007),(15,-.047,.04,.0072),(11,-.064,.04,.0075))):
        for i in range(n_):
            a=-1+2*i/(n_-1); x=a*(.078-.007*q)+r.uniform(-.002,.002); st(x,zt(abs(x))+dz*(1-.45*abs(a)),L*(1-.2*abs(a))*(.8+.4*r.random()),w*(.9+.25*r.random()),.92+.2*r.random(),.004*abs(a))
    for x in (-.011,-.004,.004,.011): st(x,-.0775,.016,.0045,1.05)
    for s in (1,-1):       # moustache: several strands per side flowing into the beard
        for i in range(8):
            k=i/7; pts=[on(c,s*x,z,o_)-H for x,z,o_ in ((.0015+.003*k,-.0495-.004*k,.002),(.012+.006*k,-.0535-.006*k,.0055),(.025+.006*k,-.062-.007*k,.0055),(.034+.006*k,-.076-.008*k,.004),(.037+.006*k,-.090-.006*k,.004))]
            tube([H+p for p in pts],lambda t,k=k:(.0058-.0016*k)*pf(min(1,.12+t*.7)),'bart_eis',lambda t,k=k:mix(mul(base,.95+.12*k),tip,ss(.55,1,t)),5,10,.6,up=(s*.3,-1,.01))
def icicles(c):
    """a few slender icicles hanging from a small frosted collar band under the beard, longest in the middle"""
    W(lambda v:(lambda h:{'head':h,'neck':h*.5,'chest':1-1.5*h})(.4*ss(1.40,1.51,v[2]))); T=c.T; o=[]; g_=[]; gl=glow('#a9d6f2',.6); n=9
    R=lambda a:V(a*.058,-.066+4.2*(a*.058)**2,1.506+.022*a*a)
    tube([R(a)+V(0,.004,.004) for a in np.linspace(-1.25,1.25,9)],.0085,'wolle',lambda t:mix('#2b3a57','#6f86ad',.25+.3*sin(40*t)**2),8,24,.75,up=(0,-1,.2))
    for i in range(n):
        a=-1+2*i/(n-1); L=.05+.115*(1-abs(a)**1.3)+.012*((i*7)%3-1); root=R(a)-V(0,0,.004); zt_=root[2]-L
        yT=T(math.asin(max(-1,min(1,root[0]/c.wx(zt_)))),zt_,.014)[1]; tipp=V(root[0]*1.04,min(yT,root[1]-.003),zt_)
        if i in (3,4,5): g_.append(spike(root,tipp,.0058,gl,'#a9d6f2',5,base=.12,tw=i))
        else: o.append(spike(root,tipp,.0056,'eis','#aebfce',5,base=.12,tw=i,tipcol='#e6eef4'))
    join(o); join(g_)
# ---------- staff ----------
def facets(P,F,cols,mat,ins=.16):
    """closed welded mesh whose faces each carry their own flat colour (inset copy of every face)"""
    V_=[tuple(p) for p in P]; C_=[np.zeros(3) for _ in P]; cnt=[0]*len(P); F2=[]
    for f,cl in zip(F,cols):
        cen=np.mean([P[i] for i in f],axis=0); k0=len(V_); cl=A(lin(cl))
        for i in f: V_.append(tuple(A(P[i])+(cen-A(P[i]))*ins)); C_.append(cl); C_[i]=C_[i]+cl; cnt[i]+=1
        m=len(f); F2.append(tuple(k0+q for q in range(m)))
        for q in range(m): F2.append((f[q],f[(q+1)%m],k0+(q+1)%m,k0+q))
    for i in range(len(P)): C_[i]=C_[i]/max(1,cnt[i])
    return fixn(mesh(V_,F2,lambda i:tuple(C_[i]),mat,None,False))
def blade(cx,cy,met):
    """ice blade: irregular facets in differing blue values, chipped edges, bright core and a few cracks"""
    r=random.Random(21); lev=[(1.50,.010,.010),(1.535,.019,.014),(1.575,.031,.019),(1.62,.048,.023),(1.665,.056,.024),(1.72,.050,.022),(1.79,.039,.018),(1.86,.028,.013),(1.93,.017,.009),(1.985,.008,.005)]
    sh=[(1,0),(.6,.78),(0,1),(-.6,.78),(-1,0),(-.6,-.78),(0,-1),(.6,-.78)]; pal=['#2f5478','#4a7499','#7aa0c0','#a9c6dc','#d3e4ef','#f0f6fa']
    P=[(cx,cy,1.47)]; C_=[lin(pal[1])]
    for z,w,t in lev:
        for i,(a,b) in enumerate(sh):
            edge=i in (0,4); k=1+r.uniform(-.07,.07); k*= .8 if (edge and r.random()<.3) else 1
            P.append((cx+a*w*k,cy+b*t*(1+r.uniform(-.1,.1)),z+r.uniform(-.008,.008)*(z>1.51)))
            C_.append(lin(pal[min(5,max(0,int(r.random()*3.2)+(0 if edge else 2 if i in (2,6) else 1)))]))
    P.append((cx,cy,2.03)); C_.append(lin(pal[5])); n=8; m=len(lev)
    F=[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+j*n+i,1+j*n+(i+1)%n,1+(j+1)*n+(i+1)%n,1+(j+1)*n+i) for j in range(m-1) for i in range(n)]+[(1+(m-1)*n+i,1+(m-1)*n+(i+1)%n,1+m*n) for i in range(n)]
    pal2=['#2a527f','#3f6c99','#5f8db6','#86aecd','#b4d1e5','#e6f1f8']; fc=[]; Lv=un(V(.45,-.7,.55))
    for f in F:
        q=[A(P[i]) for i in f]; nm=un(np.cross(q[1]-q[0],q[2]-q[0])); cen=np.mean(q,axis=0); nm=nm if nm@(cen-V(cx,cy,cen[2]))>0 else -nm
        fc.append(pal2[min(5,max(0,int(round(2.4+2.6*(nm@Lv)+r.uniform(-1.1,1.1)))))])
    facets(P,F,fc,'eis')
    wz=curve([(z,w) for z,w,t in lev]); tz=curve([(z,t) for z,w,t in lev])
    core=[(z,wz(z)*.2,tz(z)*1.0+.0012) for z in (1.58,1.66,1.76,1.86,1.94)]; Pc=[(cx,cy,1.545)]
    for z,w,t in core: Pc+=[(cx+w,cy,z),(cx,cy+t,z),(cx-w,cy,z),(cx,cy-t,z)]
    Pc.append((cx,cy,1.985)); m=len(core); n=4
    Fc=[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+j*n+i,1+j*n+(i+1)%n,1+(j+1)*n+(i+1)%n,1+(j+1)*n+i) for j in range(m-1) for i in range(n)]+[(1+(m-1)*n+i,1+(m-1)*n+(i+1)%n,1+m*n) for i in range(n)]
    fixn(mesh(Pc,Fc,'#cdeaff',glow('#cdeaff',.6),None,False))
    for sg in (1,-1):       # subtle inner cracks
        o=[]
        for x0,z0,x1,z1 in ((.4,1.62,.1,1.72),(-.35,1.70,-.05,1.80),(.25,1.80,.0,1.88)):
            f=lambda t:V(cx+(x0+(x1-x0)*t)*wz(z0+(z1-z0)*t)+.004*sin(9*t),cy+sg*(tz(z0+(z1-z0)*t)*(1-.36*abs(x0+(x1-x0)*t))+.0003),z0+(z1-z0)*t)
            o.append(tube(f,lambda t:.0009*sin(pi*t)**.6+.0002,'eis','#d2e4f1',3,6))
        join(o)
def staff(c,g,gz,rs,met):
    W('hand.R'); gx,gy=g; P=lambda x,y,z:(gx+x,gy+y,z); Pr=lambda r,a,z:(gx+r*cos(a),gy+r*sin(a),z); rock_='#23262e'; r_=random.Random(8)
    tube([P(0,0,.09),P(0,0,1.51)],lambda t:(rs-.0028)*(1+.06*sin(t*61)+.04*sin(t*23+1)),'stone',rock_,9,96,twist=46,ridge=.19)
    for z in (gz-.105,gz+.105,.36,1.38): torus(P(0,0,z),rs-.001,.0036,'silver',mul(met,.55),n=14,tw=5)
    o=[]        # ice: crusts wrapping one side of the dark shaft, crystals of varied size growing diagonally upward
    crust=[(.09,.26),(.33,.22),(.55,.20),(.76,.21),(gz+.115,.19),(gz+.29,.16)]
    for j,(za,ln) in enumerate(crust):
        a0=r_.random()*6.28; tw=r_.uniform(-1.2,1.2); R0=rs-.001+.002*r_.random(); pk=r_.uniform(.3,.7)
        f=lambda t,za=za,ln=ln,a0=a0,tw=tw:V(gx+.0055*cos(a0+tw*t),gy+.0055*sin(a0+tw*t),za+ln*t)
        o.append(tube(f,lambda t,R0=R0,j=j,pk=pk:R0*(sin(pi*(t**(math.log(.5)/math.log(pk))))**1.3)*(1+.12*sin(t*23+j)+.07*sin(t*51+2*j))+.0006,'eis',lambda t,j=j:mix('#8fb0cc','#e2edf5',.5+.5*sin(t*17+j)),7,16))
        for k in range(5+int(r_.random()*3)):
            t=r_.uniform(.15,.85); a=a0+tw*t+r_.uniform(-.9,.9); L=.025+.055*r_.random()**2.2; el=r_.uniform(.7,1.3)*(1 if r_.random()<.88 else -.5); zz=za+ln*t
            o.append(spike(Pr(.004,a,zz),Pr(.004+L*cos(el),a,zz+L*sin(el)),.0045+.06*L+.0015*r_.random(),'eis',('#9dbfdc','#7fa9cf','#c5dcec')[k%3],5,tw=j+k,tipcol='#eef6fb'))
    for i in range(6):
        a=i*pi/3+.3; k=1 if i%2 else .62; o.append(spike(Pr(.004,a,1.485),Pr(.048*k,a,1.50+.07*k),.012*k+.003,'eis','#7fa9cf',5,tw=i,tipcol='#e4f0f8'))
    o.append(spike(P(0,0,.17),P(0,0,.0),.017,'eis','#8fb4d6',6,base=.4,tipcol='#e4f0f8')); join(o)
    blade(gx,gy,met)
    for i,(x,y,z) in enumerate(((.075,-.02,1.72),(-.07,-.03,1.86),(.05,-.04,1.95),(-.085,.0,1.63),(.09,.01,1.58),(-.04,-.05,1.99))): gem(P(x,y,z),.004+.002*(i%2),.007+.003*(i%2),glow('#c8f4ff',1.0),'#c8f4ff',4)
    c.top=(gx,gy,1.76)
# =================== assemble ===================
def frostan():
    mats(); c=C(); c.name='Frostan'; c.w=1.0; c.R=.115; c.fx=.175; c.kx=.148; c.J=dict(hip=.95,spine=1.08,chest=1.24,neck=1.47,head=1.63,knee=.50)
    skin='#dfccc2'; hskin='#d3c9c8'; met='#8e939c'; white='#c5ced9'; navy='#2b3a57'; lea='#2e2a2a'; dark='#1f1c1c'
    g=(-.42,-.25); gz=1.10; rs=.0145; E=A((-.285,.04,1.175)); f=un(V(g[0]-E[0],g[1]-E[1],0)); p=V(-f[1],f[0],0); k=1.0
    Wr=A((g[0],g[1],gz))-p*(rs+.0135*k)-f*.078*k
    c.arm={'R':[(-.205,.0,1.42),tuple(float(q) for q in E),tuple(float(q) for q in Wr)],'L':[(.205,.0,1.42),(.295,.035,1.16),(.34,-.025,.92)]}
    c.H=Vector((0,0,c.J['head'])); c.T=make_T(c); c.K=make_K(c); c.bz=c.J['head']-.2; c.hz=c.J['head']-.3
    only=os.environ.get('FRO','').split(',') if os.environ.get('FRO') else None; do=lambda n:only is None or n in only
    if do('legs'):
        legs(c,'#6d7689')
        for s in (1,-1): boot(c,s,'#2e2a2a','#1d1a1a',met)
    if do('body'): tunic(c,navy,skin); belts(c,lea,'#262222',met); tabard(c,'#2f4163',met); vials(c,met)
    if do('coat'):
        coat(c,white,'#3f5f94','#26344f',met)
        for s in (1,-1): sleeve(c,s,white,None); bracer(c,s,lea,dark,met)
    else: coat_stub(c)
    if do('fur'): fur_collar(c,None); clasps(c,met)
    if do('hands'): hand_R(c,(g[0],g[1],gz),rs,f,p,hskin,None,k); hand_L(c,hskin,None,k)
    if do('head'):
        head(c,skin)
        for s in (1,-1): eye(c,s,skin)
        brows_(c,'#3a3e48'); mouth(c); wrinkles(c); beard(c,'#abc4d8','#cfdfea','#93adc5'); icicles(c)
    if do('hood'): hood(c,white,None)
    else: c.hs=[A(c.H)]*4
    if do('staff'): staff(c,g,gz,rs,met)
    else: c.top=(g[0],g[1],1.76)
    for _,o in G.parts:      # close poles and seams of the primitives
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=2e-5); bm.to_mesh(o.data); bm.free()
    return c
def coat_stub(c):
    e=.9; hw=curve(HW); c.cop=lambda z:math.asin(min(.97,(hw(z)/c.Krx(z))**(1/e)))
