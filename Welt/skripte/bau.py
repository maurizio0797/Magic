"""Werkzeugkasten zum Bauen: Waende, Balken, Daecher, Fenster. x = rechts, y = hoch, z = vorne (Meter)."""
import sys
import numpy as np, math, random, json, struct
from texturen import LAGEN
pi=math.pi; sin=math.sin; cos=math.cos
L={n:i for i,n in enumerate(LAGEN)}
SK={'putz':3.2,'holz':1.6,'ziegel':1.7,'sandstein':2.8,'dachziegel':2.4,'schiefer':2.6,'pflaster':3,'metall':1.2,'gras':3,'weg':4,'fels':4,'rinde':2,'blattwerk':1.6,'reisig':2.2,'stoff':2.2,'tuer':1.3}
def hx(h):
    if not isinstance(h,str): return np.array(h[:3],float)
    h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def ry(a): c,s=cos(a),sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rx(a): c,s=cos(a),sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a): c,s=cos(a),sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
class Bau:
    def __init__(b,name,seed=1):
        b.name=name; b.r=random.Random(seed); b.P=[];b.N=[];b.U=[];b.C=[];b.F=[];b.n=0; b.st=[(np.eye(3),np.zeros(3))]; b.licht=[]; b.box_=[]; b.extra={}
    # ---- Lage
    def an(b,p=(0,0,0),R=None):
        M,t=b.st[-1]; b.st.append((M@(np.eye(3) if R is None else R),t+M@np.array(p,float))); return b
    def __enter__(b): return b
    def __exit__(b,*a): b.st.pop()
    def welt(b,p): M,t=b.st[-1]; return M@np.array(p,float)+t
    def lampe(b,p,farbe='#ffb35c',k=1,r=6): b.licht.append([*[round(float(q),2) for q in b.welt(p)],farbe,k,r])
    # ---- Grundformen
    def roh(b,P,N,U,F,lage,col):
        M,t=b.st[-1]; P=np.asarray(P,float)@M.T+t; N=np.asarray(N,float)@M.T; n=len(P)
        C=np.tile(hx(col),(n,1)) if isinstance(col,str) or np.ndim(col)==1 else np.asarray(col,float)
        b.P.append(P);b.N.append(N);b.U.append(np.asarray(U,float));b.C.append(np.c_[C,np.full(n,L[lage]/255.)]);b.F.append(np.asarray(F,int)+b.n);b.n+=n
    def quad(b,a,c,d,e,lage,col='#ffffff',nu=1,nv=1,uv=None,o=None):
        """a unten links, c unten rechts, d oben rechts, e oben links (von vorne gesehen)"""
        a,c,d,e=[np.array(q,float) for q in (a,c,d,e)]; u=np.linspace(0,1,nu+1); v=np.linspace(0,1,nv+1); U_,V_=np.meshgrid(u,v); U_=U_.ravel()[:,None];V_=V_.ravel()[:,None]
        P=(a*(1-U_)+c*U_)*(1-V_)+(e*(1-U_)+d*U_)*V_; n=np.cross(c-a,e-a); 
        if np.linalg.norm(n)<1e-9: n=np.cross(d-a,e-a) if np.linalg.norm(np.cross(d-a,e-a))>1e-9 else np.cross(c-a,d-a)
        n/=np.linalg.norm(n)+1e-12; k=SK.get(lage,1)
        if uv is None: x=(c-a)/(np.linalg.norm(c-a)+1e-9); y=np.cross(n,x); oo=np.zeros(3) if o is None else np.array(o,float); UV=np.c_[(P-oo)@x,(P-oo)@y]/k
        else: (u0,v0),(u1,v1)=uv; UV=np.c_[u0+(u1-u0)*U_,v0+(v1-v0)*V_]
        w=nu+1; F=[]
        for j in range(nv):
            for i in range(nu): q=j*w+i; F+=[(q,q+1,q+w+1),(q,q+w+1,q+w)]
        b.roh(P,np.tile(n,(len(P),1)),UV,F,lage,col)
    def kiste(b,c,s,lage,col='#ffffff',R=None,seiten='vhlrou',jit=0,laengs=None):
        """Quader: Mitte c, Groesse s. seiten: vorne hinten links rechts oben unten. laengs=Achse der Maserung"""
        x,y,z=np.array(s,float)/2; r=b.r
        K={(i,j,k):np.array([i*x,j*y,k*z])+np.array([r.uniform(-jit,jit) for _ in range(3)]) for i in (-1,1) for j in (-1,1) for k in (-1,1)}; o=(r.random()*3,r.random()*3,r.random()*3)
        S={'v':((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),'h':((1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)),'l':((-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)),'r':((1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)),'o':((-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)),'u':((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1))}
        with b.an(c,R):
            for q in seiten:
                e=[K[t] for t in S[q]]; 
                if laengs is not None:   # Maserung laeuft entlang der langen Achse
                    d=abs(e[1]-e[0]); 
                    if np.argmax(d)==laengs: e=e[1:]+e[:1]
                b.quad(*e,lage,col,o=o)
    def balken(b,p,q,w,t,lage='holz',col='#6b4a34',n=(0,0,1),jit=.012):
        """Balken von p nach q, Breite w, Tiefe t, n zeigt nach aussen"""
        p,q=np.array(p,float),np.array(q,float); y=q-p; l=np.linalg.norm(y); y/=l; n=np.array(n,float); x=np.cross(y,n); x=np.cross(y,[1.,0,0]) if np.linalg.norm(x)<1e-6 else x; x/=np.linalg.norm(x); z=np.cross(x,y); b.kiste((p+q)/2,(w,l,t),lage,col,np.array([x,y,z]).T,'vlrou',jit,1)
    def netz(b,f,nu,nv,lage,col='#ffffff',zu=False,flip=False,uv=None):
        """glatte Flaeche f(u,v)"""
        u=np.linspace(0,1,nu+1); v=np.linspace(0,1,nv+1); P=np.array([[f(a,c) for a in u] for c in v],float); 
        du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0)
        if zu: du[:,0]=du[:,-1]=(P[:,1]-P[:,-2])/2
        n=np.cross(du,dv); l=np.linalg.norm(n,axis=2,keepdims=True)
        for j in (0,nv):
            if l[j].max()<1e-7: n[j]=n[1 if j==0 else nv-1].mean(0); 
        n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-12; n=-n if flip else n
        lu=np.linalg.norm(np.diff(P,axis=1),axis=2).max(0); lv=np.linalg.norm(np.diff(P,axis=0),axis=2).max(1); k=SK.get(lage,1)
        su=np.r_[0,np.cumsum(lu)]/k; sv=np.r_[0,np.cumsum(lv)]/k
        if zu: su=su/su[-1]*max(1,round(su[-1]))
        if uv: su,sv=u*uv[0],v*uv[1]
        UV=np.stack(np.meshgrid(su,sv),-1); C=np.array([[hx(col(a,c)) for a in u] for c in v]).reshape(-1,3) if callable(col) else col; w=nu+1; F=[]
        for j in range(nv):
            for i in range(nu):
                q=j*w+i; A,B,D,E=q,q+1,q+w+1,q+w
                for t in ((A,B,D),(A,D,E)):
                    a_,b_,c_=[P.reshape(-1,3)[m] for m in t]
                    if np.linalg.norm(np.cross(b_-a_,c_-a_))>1e-10: F.append(t[::-1] if flip else t)
        b.roh(P.reshape(-1,3),n.reshape(-1,3),UV.reshape(-1,2),F,lage,C)
    def dreh(b,prof,n,lage,col='#ffffff',c=(0,0,0),kanten=False,w0=0,w1=2*pi):
        """Drehkoerper aus [(radius,hoehe)]; kanten=True ergibt ein Vieleck mit flachen Seiten"""
        c=np.array(c,float)
        if kanten:
            for i in range(n):
                a,e=w0+(w1-w0)*i/n,w0+(w1-w0)*(i+1)/n
                for (r0,y0),(r1,y1) in zip(prof,prof[1:]):
                    q=lambda r,y,t:c+[r*sin(t),y,r*cos(t)]
                    b.quad(q(r0,y0,a),q(r0,y0,e),q(r1,y1,e),q(r1,y1,a),lage,col,1,max(1,int(abs(y1-y0)/3)))
        else:
            d=[0]+list(np.cumsum([math.hypot(p[0]-q[0],p[1]-q[1])+1e-6 for p,q in zip(prof,prof[1:])])); d=np.array(d)/d[-1]; R_=np.interp; 
            b.netz(lambda u,v:c+[R_(v,d,[p[0] for p in prof])*sin(w0+(w1-w0)*u),R_(v,d,[p[1] for p in prof]),R_(v,d,[p[0] for p in prof])*cos(w0+(w1-w0)*u)],n,max(len(prof)*2-2,2),lage,col,abs(w1-w0-2*pi)<1e-6)
    def rohr(b,pts,r,n,lage,col='#ffffff',m=None):
        pts=np.array(pts,float); m=m or (len(pts)-1)*3; from_=np.linspace(0,1,len(pts)); 
        if len(pts)>2:
            from scipy.interpolate import CubicSpline; g=CubicSpline(from_,pts)
        else: g=lambda t:pts[0]*(1-t)+pts[1]*t
        rf=r if callable(r) else (lambda t:r)
        def f(u,v):
            p=g(v); T=g(min(1,v+.01))-g(max(0,v-.01)); T/=np.linalg.norm(T); X=np.cross(T,[.03,.02,1.]) if abs(T[2])<.9 else np.cross(T,[0,1,0]); X/=np.linalg.norm(X); Y=np.cross(T,X); a=2*pi*u; return p+rf(v)*(X*cos(a)+Y*sin(a))
        b.netz(f,n,m,lage,col,True)
    def scheibe(b,pts,lage,col='#ffffff',uv=None):
        """flaches Vieleck (gegen den Uhrzeiger von aussen)"""
        P=np.array(pts,float); c=P.mean(0); n=np.zeros(3)
        for p,q in zip(P,np.roll(P,-1,0)): n+=np.cross(p-c,q-c)
        n/=np.linalg.norm(n); x=P[1]-P[0]; x/=np.linalg.norm(x); y=np.cross(n,x); Q=np.r_[P,[c]]; U=np.c_[Q@x,Q@y]/SK.get(lage,1) if uv is None else np.array(uv); m=len(P); b.roh(Q,np.tile(n,(m+1,1)),U,[(i,(i+1)%m,m) for i in range(m)],lage,col)
    def block(b,prof,d,lage,col='#ffffff',kappe=None):
        """Giebelscheibe: prof=[(halbe Breite, Hoehe)] von unten nach oben, Dicke d, Vorderseite z=0"""
        for (w0,y0),(w1,y1) in zip(prof,prof[1:]):
            if y1-y0>1e-4:
                nv=max(1,int((y1-y0)/1.2)); b.quad((-w0,y0,0),(w0,y0,0),(w1,y1,0),(-w1,y1,0),lage,col,max(1,int(w0*2/1.3)),nv,o=(0,0,0)); b.quad((w0,y0,-d),(-w0,y0,-d),(-w1,y1,-d),(w1,y1,-d),lage,col,2,1,o=(0,0,0))
            for s in (1,-1):
                q=[(s*w0,y0,0),(s*w0,y0,-d),(s*w1,y1,-d),(s*w1,y1,0)]; 
                if abs(w0-w1)+abs(y0-y1)>1e-4: b.quad(*(q if s>0 else [q[1],q[0],q[3],q[2]]),kappe[0] if kappe and y1-y0<1e-4 else lage,kappe[1] if kappe and y1-y0<1e-4 else col)
    # ---- Bauteile
    def fenster(b,p,w,h,rahmen='#5a4030',R=None,laden=None,an=None,kasten=None,bogen=False,glas='fenster',lage='holz',sims=True,tief=.09):
        r=b.r; an=(r.random()<.72) if an is None else an; g=(1,.93+.07*r.random(),.85+.1*r.random()) if an else (.20,.26,.36)
        with b.an(p,R):
            if bogen:
                n=8 if bogen=='rund' else 6; pts=[(-w/2,0),(w/2,0)]; y0=h-w/2 if bogen=='rund' else h-w*.8
                if bogen=='rund': pts+=[(w/2*cos(t),y0+w/2*sin(t)) for t in np.linspace(0,pi,n+1)]
                else:
                    a=[(w/2-w*(1-cos(t)),y0+w*.92*sin(t)) for t in np.linspace(0,pi/3,n//2+1)]; pts+=a+[(-x,y) for x,y in a[::-1]][1:]
                b.scheibe([(x,y,.02) for x,y in pts],glas,g,[(x/w+.5 if glas=='fenster' else x/2.2+.5,y/h if glas=='fenster' else y/4.4) for x,y in pts]+[(np.mean([x for x,_ in pts])/w+.5 if glas=='fenster' else .5,np.mean([y for _,y in pts])/(h if glas=='fenster' else 4.4))])
                for (x0,y0_),(x1,y1) in zip(pts[1:],pts[2:]+pts[:1]): 
                    m=np.array([(x0+x1)/2,(y0_+y1)/2-h*.4]); m/=np.linalg.norm(m)+1e-9; o=tief*.5; b.balken((x0+m[0]*o,y0_+m[1]*o,.04),(x1+m[0]*o,y1+m[1]*o,.04),tief*1.7,tief*2,lage,rahmen,(0,0,1),0)
            else:
                b.quad((-w/2,0,.02),(w/2,0,.02),(w/2,h,.02),(-w/2,h,.02),glas,g,uv=((0,0),(1,1)))
                for x in (-1,1): b.kiste((x*(w/2+.03),h/2,.04),(.10,h+.1,tief*1.3),lage,rahmen,None,'vlr',.008,1)
                b.kiste((0,h+.05,.05),(w+.24,.13,tief*1.6),lage,rahmen,None,'vlrou',.01,0)
            if sims: b.kiste((0,-.06,.10),(w+.3,.11,.24),'sandstein' if lage!='holz' else 'holz',rahmen if lage=='holz' else '#ffffff',None,'vlrou',.01,0)
            if laden:
                for x in (-1,1):
                    if r.random()<.07: continue
                    a=r.uniform(-.05,.32); b.kiste((x*(w/2+.09+w*.23*cos(a)),h/2,.06+w*.23*sin(a)),(w*.46,h,.05),'tuer',laden,ry(-x*a),'vlrou',.012)
            if kasten:
                b.kiste((0,.03,.24),(w*.95,.2,.22),'holz','#7a5236',None,'vlru',.01,0)
                for i in range(int(w*7)): q=np.array([(-.45+.9*(i+.5)/int(w*7))*w+r.uniform(-.03,.03),.17+r.uniform(-.03,.07),.24+r.uniform(-.07,.09)]); b.busch(q,r.uniform(.09,.14),'#6f9a4a' if i%3==0 else kasten)
            if an and r.random()<.5: b.lampe((0,.2,.9),'#ffa94d',.35,3.2)
        return an
    def busch(b,c,r,col,lage='putz',n=5):
        rr=b.r; c=np.array(c,float); ph=rr.random()*6
        b.netz(lambda u,v:c+r*(1+.16*sin(3*2*pi*u+ph)*sin(pi*v))*np.array([sin(pi*v)*sin(2*pi*u),-cos(pi*v)*.85,sin(pi*v)*cos(2*pi*u)]),n,3,lage,col,True)
    def tuer(b,p,w,h,col='#6b3f2a',rahmen='#8d8069',R=None,lage='sandstein',bogen=True,stufen=1):
        with b.an(p,R):
            if bogen:
                t=np.linspace(0,pi,9); y0=h-w/2; pts=[(-w/2,0),(w/2,0)]+[(w/2*cos(a),y0+w/2*sin(a)) for a in t]; b.scheibe([(x,y,.02) for x,y in pts],'tuer',col,[(x/1.3+.5,y/2.6) for x,y in pts]+[(.5,.45)])
                for a0,a1 in zip(t,t[1:]): m=(a0+a1)/2; b.kiste((cos(m)*(w/2+.11),y0+sin(m)*(w/2+.11),.05),(.24,(w/2+.15)*pi/8*1.02,.24),lage,rahmen,rz(m),'vlrou',.012)
                for s in (-1,1): b.kiste((s*(w/2+.11),y0/2,.05),(.22,y0,.24),lage,rahmen,None,'vlr',.01)
            else:
                b.quad((-w/2,0,.02),(w/2,0,.02),(w/2,h,.02),(-w/2,h,.02),'tuer',col,uv=((0,0),(w/1.3,h/2.6)))
                for s in (-1,1): b.kiste((s*(w/2+.08),h/2,.05),(.18,h,.2),lage,rahmen,None,'vlr',.01,1)
                b.kiste((0,h+.1,.06),(w+.4,.2,.26),lage,rahmen,None,'vlrou',.01,0)
            b.kiste((w*.32,h*.45,.07),(.05,.16,.06),'metall','#d8a64a',None,'vlrou')
            for i in range(stufen): b.kiste((0,-.08-.16*i,.3+.25*i),(w+.5+.3*i,.17,.6+.5*i),'sandstein','#e6dfd2',None,'vlro',.015)
    def laterne(b,p,R=None,col='#ffb35c'):
        with b.an(p,R):
            b.balken((0,.25,0),(0,.42,.42),.05,.05,'metall','#4a4038',(1,0,0),0); b.balken((0,.42,.42),(0,.2,.42),.03,.03,'metall','#4a4038',(1,0,0),0)
            b.dreh([(.0,-.16),(.09,-.14),(.12,.12),(.0,.13)],6,'fenster','#ffffff',(0,0,.42)); b.dreh([(.17,.11),(.05,.24),(.0,.27)],6,'metall','#4a4038',(0,0,.42)); b.lampe((0,-.6,.7),col,.8,6)
    def dach(b,w,d,y0,H,lage,col,ueber=.45,vor=.4,knick=.9,sag=.18,nu=10,nv=7,first=True):
        """Satteldach, First entlang z, mit geschwungener Traufe und leicht durchhaengendem First"""
        r=b.r; ph=r.random()*6; ph2=r.random()*6
        def pr(t): return (w/2+ueber)*(1-t), y0-.55*ueber*(1-t)+(H+.55*ueber)*(t**knick if t>0 else 0)
        def f(s,zt,t,o=0):
            x,y=pr(t); z=(zt-.5)*(d+2*vor); y-=sag*t*sin(pi*zt)+.05*sin(zt*9+ph+t*3)*(1-t*.5); return np.array([s*(x+.03*sin(zt*7+ph2)),y+o,z])
        for s in (1,-1):
            b.netz(lambda u,v,s=s:f(s,1-u if s>0 else u,v),nu,nv,lage,lambda u,v:np.clip(hx(col)*(.80+.24*v+.10*sin(u*6+ph)*sin(v*5+ph2)),0,1)); b.netz(lambda u,v,s=s:f(s,u if s>0 else 1-u,v,-.16)+[0,0,0],nu,2,'holz','#5d4636')
            b.netz(lambda u,v,s=s:f(s,1-u if s>0 else u,0,-.16*(1-v)),nu,1,'holz','#6b5140')
            for e in (0,1): b.netz(lambda u,v,s=s,e=e:f(s,e,u if (s>0)==(e==1) else 1-u,-.24+.27*v)+[0,0,.03*(1 if e else -1)],6,1,'holz','#7a5c46',flip=True)
        if first:
            n=int((d+2*vor)/.42)
            for i in range(n): q=f(1,(i+.5)/n,1); b.kiste((0,q[1]+.02,q[2]),(.26,.18,.46),'dachziegel' if lage=='dachziegel' else 'schiefer',np.clip(hx(col)*r.uniform(.8,1.1),0,1),rx(r.uniform(-.05,.05)),'vhlro',.015)
        return f
    def schornstein(b,x,z,y0,y1,w=.7):
        b.kiste((x,(y0+y1)/2,z),(w,y1-y0,w*.8),'ziegel','#d8ccc4',None,'vhlr',.03); b.kiste((x,y1+.06,z),(w+.18,.16,w*.8+.18),'sandstein','#ffffff',None,'vhlrou',.02)
        for s in (-1,1): b.dreh([(.10,0),(.12,.35),(.09,.35),(.06,.2)],7,'dachziegel','#d08a6a',(x+s*.16,y1+.12,z))
        b.extra.setdefault('rauch',[]).append([round(float(q),2) for q in b.welt((x,y1+.6,z))])
    # ---- Abschluss
    def fertig(b,schief=0,ao=True,boden=True,weite=3.2,strahlen=20):
        P=np.concatenate(b.P);N=np.concatenate(b.N);U=np.concatenate(b.U);C=np.concatenate(b.C);F=np.concatenate(b.F)
        if schief:
            r=random.Random(b.name); a,c,e=[r.uniform(-1,1) for _ in range(3)]; y=P[:,1]; H=y.max(); t=np.clip(y/H,0,1); P=P.copy(); P[:,0]+=schief*(a*t**1.4*.5+.18*np.sin(t*4+c*3)); P[:,2]+=schief*(c*t**1.5*.3+.10*np.sin(t*5+a*3)); P[:,1]+=schief*.10*np.sin(P[:,0]*.8+e*4)*np.minimum(1,t*3)
            for l in b.licht:
                t_=l[1]/H; l[0]=round(l[0]+schief*(a*max(t_,0)**1.4*.5),2)
        fest=~np.isin(np.round(C[:,3]*255),[L['fenster'],L['kirchenfenster']])
        if ao: C[:,:3]*=np.where(fest,schatten(P,N,F,weite,strahlen,boden),1)[:,None]
        if boden: y=P[:,1]; k=np.clip(1-y/1.1,0,1)**2*fest; C[:,:3]*=(1-.28*k)[:,None]
        b.fert=(P.astype('f4'),N.astype('f4'),U.astype('f4'),(np.sqrt(np.clip(C[:,:3],0,1))*255+.5).astype('u1'),(C[:,3]*255+.5).astype('u1'),F.astype('u4')); return b
def schatten(P,N,F,weite,m,boden):
    import bpy  # bringt mathutils mit
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    V=[tuple(p) for p in P]; T=[tuple(int(i) for i in f) for f in F]
    if boden: s=np.abs(P).max()*3; k=len(V); V+=[(-s,-.02,-s),(s,-.02,-s),(s,-.02,s),(-s,-.02,s)]; T+=[(k,k+2,k+1),(k,k+3,k+2)]
    t=BVHTree.FromPolygons(V,T); r=np.random.RandomState(1); g=(np.arange(m)+.5)/m; ph=2*pi*.618034*np.arange(m); st=np.sqrt(g); D=np.c_[st*np.cos(ph),st*np.sin(ph),np.sqrt(1-g)]; out=np.ones(len(P)); key={}
    for i in range(len(P)):
        n=N[i]; k=(round(P[i,0],2),round(P[i,1],2),round(P[i,2],2),round(n[0],1),round(n[1],1),round(n[2],1))
        if k in key: out[i]=key[k]; continue
        a=np.array([1,0,0]) if abs(n[0])<.8 else np.array([0,1,0]); x=np.cross(n,a); x/=np.linalg.norm(x)+1e-9; y=np.cross(n,x); o=Vector(P[i]+n*.04); h=0
        for d in D:
            q=t.ray_cast(o,Vector(x*d[0]+y*d[1]+n*d[2]),weite)[3]
            if q is not None: h+=1-q/weite*.7
        out[i]=key[k]=max(.22,1-.95*h/m)
    return out
def speichern(baue,datei):
    """alles in eine GLB-Datei, je Bauwerk ein Netz. Farbe: Wurzel gespeichert, Alpha = Nummer der Oberflaeche"""
    js=dict(asset=dict(version='2.0',generator='Magic Welt'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],buffers=[]); bin_=bytearray()
    def acc(a,typ,ct,norm=False,ziel=34962,mm=False):
        while len(bin_)%4: bin_.append(0)
        o=len(bin_); bin_.extend(a.tobytes()); js['bufferViews'].append(dict(buffer=0,byteOffset=o,byteLength=a.nbytes,target=ziel)); d=dict(bufferView=len(js['bufferViews'])-1,componentType=ct,count=len(a) if a.ndim>1 else len(a),type=typ)
        if norm: d['normalized']=True
        if mm: d['min']=[float(q) for q in a.min(0)]; d['max']=[float(q) for q in a.max(0)]
        js['accessors'].append(d); return len(js['accessors'])-1
    for b in baue:
        P,N,U,C,A,F=b.fert; col=np.c_[C,A].astype('u1'); at=dict(POSITION=acc(P,'VEC3',5126,mm=True),NORMAL=acc(np.c_[np.round(N*127),np.zeros(len(N))].astype('i1'),'VEC3',5120,True) if False else acc(N,'VEC3',5126),TEXCOORD_0=acc(U,'VEC2',5126),COLOR_0=acc(col,'VEC4',5121,True)); idx=acc(F.ravel().astype('u2') if len(P)<65535 else F.ravel(),'SCALAR',5123 if len(P)<65535 else 5125,ziel=34963)
        js['meshes'].append(dict(name=b.name,primitives=[dict(attributes=at,indices=idx)])); js['nodes'].append(dict(name=b.name,mesh=len(js['meshes'])-1)); js['scenes'][0]['nodes'].append(len(js['nodes'])-1)
    while len(bin_)%4: bin_.append(0)
    js['buffers']=[dict(byteLength=len(bin_))]; j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    open(datei,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bin_))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bin_),0x4E4942)+bin_)
