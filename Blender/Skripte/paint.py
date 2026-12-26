"""Hand-painted layer: skin, wear, dirt and sewn patches.
Everything is placed by 3D position, so it fits the PC and the phone model alike."""
import numpy as np
from lib import lin
A=np.array
def hx(h): h=h.lstrip('#'); return A([int(h[i:i+2],16)/255 for i in (0,2,4)])
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def vnoise(p,seed=0):
    i=np.floor(p).astype(np.int64); f=p-i; f=f*f*(3-2*f); out=0
    def h(x,y,z):
        n=(x*374761393+y*668265263+z*2147483647+seed*974711)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): out=out+h(i[:,0]+a,i[:,1]+b,i[:,2]+c)*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return out
def fbm(p,s,o=3,seed=0): return sum(vnoise(p*s*2**k,seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def seg(x,z,pts):
    """distance to a hand-drawn line and position along it (0..1)"""
    d=np.full(x.shape,9.); u=np.zeros(x.shape); n=len(pts)-1
    for i,((ax,az),(bx,bz)) in enumerate(zip(pts,pts[1:])):
        L=(bx-ax)**2+(bz-az)**2+1e-9; t=np.clip(((x-ax)*(bx-ax)+(z-az)*(bz-az))/L,0,1); q=np.hypot(x-ax-t*(bx-ax),z-az-t*(bz-az)); m=q<d; d[m]=q[m]; u[m]=(i+t[m])/n
    return d,u
# face lines in head units (x,z), width, depth. Left and right are drawn differently on purpose.
LINES={
 'Aldemar':[([(-.40,.47),(-.18,.44),(.05,.455),(.30,.43),(.46,.46)],.016,.8),([(-.30,.395),(-.10,.37),(.16,.385),(.33,.365)],.014,.6),
  ([(-.055,.14),(-.07,.25),(-.05,.34)],.014,.9),([(.045,.17),(.06,.29)],.012,.7),
  ([(.56,.02),(.66,.07),(.74,.09)],.013,.8),([(.56,-.03),(.68,-.04),(.76,-.03)],.013,.8),([(.55,-.08),(.65,-.14)],.012,.6),
  ([(-.56,.03),(-.68,.09)],.013,.8),([(-.56,-.02),(-.67,-.03),(-.75,-.06)],.013,.9),([(-.55,-.07),(-.63,-.13),(-.68,-.18)],.012,.6),
  ([(.17,-.15),(.30,-.215),(.44,-.20),(.53,-.13)],.018,.9),([(-.17,-.15),(-.31,-.225),(-.47,-.19)],.018,.9),([(.24,-.24),(.38,-.27)],.014,.5),
  ([(.15,-.17),(.25,-.31),(.33,-.44)],.02,.9),([(-.15,-.18),(-.27,-.33),(-.34,-.44)],.02,.9)],
 'Ignara':[([(.21,-.215),(.36,-.245),(.50,-.20)],.012,.35),([(-.22,-.21),(-.36,-.24),(-.48,-.20)],.012,.3),([(.255,-.40),(.285,-.47),(.275,-.52)],.014,.55),([(-.20,-.47),(-.215,-.53)],.012,.25)],
 'Moosbart':[([(-.35,.46),(-.10,.43),(.12,.45),(.36,.42)],.016,.7),([(.57,.03),(.68,.09)],.014,.8),([(.57,-.03),(.70,-.05)],.014,.8),([(-.57,.0),(-.69,.03)],.014,.8),([(-.56,-.06),(-.68,-.12)],.014,.8),
  ([(.17,-.16),(.32,-.225),(.48,-.17)],.018,.7),([(-.18,-.15),(-.34,-.22),(-.49,-.18)],.018,.8),([(-.07,.10),(.0,.075),(.07,.105)],.013,.6)]}
def paint(c,T,P,mid,names):
    col=T['BaseColor']; orm=T['ORM']; H=np.zeros(mid.shape); n=c.name; R=c.R
    def pick(*ns): return np.isin(mid,[i+1 for i,m in enumerate(names) if m in ns])
    def to(m,k,h):
        k=k[:,None]; col[m]=col[m]*(1-k)+hx(h)*k
    def tint(m,k,rgb): col[m]=col[m]*(1+k[:,None]*(A(rgb)-1))
    # ------------ face
    m=pick('face','lid'); p=P[m]; q=(p-A(c.H))/R; x,y,z=q.T; fr=ss(-.15,-.45,y); g=lambda cx,cz,rx,rz: np.exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)*fr
    old=n=='Aldemar'; blot=fbm(p,38,3,1)-.5; fine=fbm(p,240,2,5)-.5
    tint(m,np.clip(.5+blot*2.2,0,1),(1.03,.95,.93)); tint(m,np.clip(.5-blot*2,0,1),(.99,1.0,.955)); col[m]*=(1+fine*.10)[:,None]
    to(m,np.clip((g(.02,-.21,.11,.09)*.40+g(.45,-.28,.2,.12)*.18+g(-.42,-.25,.18,.12)*.24)*(1+1.6*blot),0,.6)*(1.25 if n=='Moosbart' else .8 if n=='Ignara' else 1),'#b9503f')
    to(m,ss(.70,.95,np.abs(x))*.30,'#b9503f')                                       # ears
    for cx,ez,rx,rz,_ in c.eyes: to(m,np.clip(g(cx-np.sign(cx)*.05,ez-rz*1.35,rx,.055),0,1)*(.34 if old else .16),'#7d5566'); to(m,g(cx,ez+rz*1.0,rx*1.1,.05)*.16,'#8a4f45')
    for s in (1,-1): to(m,np.exp(-((x-s*.05*(1.2 if n!='Ignara' else 1))/.028)**2-((z+.272)/.018)**2)*ss(-.85,-.92,y)*.75,'#5a2a24')      # nostrils
    to(m,ss(-.45,-.95,z)*fr*(.0 if n=='Ignara' else .15),'#7a5f58')
    H[m]+=(blot*.0006+fine*.0005)
    for pts,w,d in LINES[n]:
        w_=w; dd,u=seg(x+.010*(vnoise(p*160,3)-.5),z+.010*(vnoise(p*160,4)-.5),pts); k=np.exp(-(dd/w_)**2)*np.sin(np.pi*np.clip(.12+.8*u,0,1))*fr; H[m]-=k*d*.0022; to(m,k*d*.38,'#8d4a3c')
    rr=np.random.RandomState({'Aldemar':11,'Ignara':7,'Moosbart':5}[n])
    if n=='Aldemar': spots=[(rr.choice([-1,1])*rr.uniform(.45,.78),rr.uniform(-.25,.42),rr.uniform(.010,.026),rr.uniform(.15,.35)) for _ in range(16)]
    else:       # freckles: dense on nose and cheeks, more on one side, never evenly spread
        spots=[]
        for _ in range(115 if n=='Ignara' else 60):
            a=rr.normal(.04,.36); b=-.15-.13*min(1,abs(a)/.4)+rr.normal(0,.085); near=[1 for q_ in spots if np.hypot(a-q_[0],b-q_[1])<.036]
            if not near and not (abs(a)<.10 and b<-.20): spots.append((a,b,rr.uniform(.006,.0135),rr.uniform(.15,.50)))
        spots+=[(.19,-.70,.016,.85)] if n=='Ignara' else [(-.52,.18,.02,.6)]
    for a,b,r_,k in spots: to(m,np.exp(-(((x-a)/r_)**2+((z-b)/(r_*rr.uniform(.8,1.1)))**2)**1.5)*k*fr,'#8a4a2c')
    if n=='Ignara':
        dd,u=seg(x,z,[(-.43,.36),(-.40,.27),(-.41,.20)]); k=np.exp(-(dd/.011)**2)*fr; to(m,k*.7,'#f3c9b6'); H[m]-=k*.0010          # old scar through the brow
        k=np.clip(g(-.50,-.40,.13,.055)*1.5*fbm(p*A([1,1,2.2]),70,3,9)+.0,0,1); to(m,ss(.2,.9,k)*.35,'#4a3532')                    # soot on the cheek
    if n=='Moosbart': k=g(.52,.12,.12,.10)*fbm(p,60,3,9); to(m,ss(.28,.7,k)*.45,'#5b4128'); k=g(.03,-.19,.06,.05); to(m,k*.18,'#f6cdb8')
    orm[m,1]=np.clip(orm[m,1]+.10*blot-.12*(g(0,-.2,.1,.1)+g(0,.38,.3,.09))+.03,.3,1)
    # ------------ hands
    m=pick('skin'); p=P[m]; b=fbm(p,55,3,2)-.5; tint(m,np.clip(.5+b*2.4,0,1),(1.03,.92,.90)); H[m]+=b*.0009+(fbm(p,260,2,8)-.5)*.0006
    if n=='Aldemar': w=A(c.arm['L'][2]); k=ss(.60,.72,fbm(p,48,2,21))*(np.linalg.norm(p-w,axis=1)<.24)*(p[:,2]<w[2]-.07); to(m,k*.5,'#2c3a70')    # ink on the writing hand
    if n=='Moosbart': to(m,ss(.55,.8,fbm(p,40,3,22))*.45,'#6a4a2e')
    # ------------ cloth: fading, wear, dirt from the road
    zlow={'Aldemar':.33,'Ignara':.38,'Moosbart':.17}[n]; mud='#6b563f' if n!='Ignara' else '#1b1416'
    m=pick('cloth') if n!='Moosbart' else pick('cloth','wood'); p=P[m]; big=fbm(p,6,3,31)-.5; mdm=fbm(p,26,3,32)-.5; fine=fbm(p*A([1,1,.25]),190,2,33)-.5
    if n=='Moosbart': st=np.hypot(p[:,0]-c.grip[0],p[:,1]-c.grip[1])<.055; keep=~st
    else: keep=np.ones(len(p),bool)
    col[m]*=(1+(big*.42+mdm*.22+fine*.16)*keep)[:,None]; tint(m,np.clip(big*1.6,0,.6)*keep,(1.10,1.04,.95))
    e=np.zeros(len(p))
    for s in 'LR': e=np.maximum(e,np.exp(-(np.linalg.norm(p-A(c.arm[s][1]),axis=1)/.085)**2))
    to(m,np.clip(e*(.25+mdm*1.2),0,.35)*keep,'#8f8a86')
    d=ss(zlow+.24,zlow-.02,p[:,2]+mdm*.34+big*.1)*(p[:,2]<.75)*keep; to(m,d*.62,mud); orm[m,1]=np.clip(orm[m,1]+.1*d,0,1)
    k=ss(.665,.70,fbm(p,75,2,35))*ss(zlow+.40,zlow+.05,p[:,2])*keep; to(m,k*.55,mud)
    H[m]+=(mdm*.0022+fine*.0010)*keep
    # ------------ leather: scuffs, creases, dusty boots
    m=pick('leather'); p=P[m]; a=fbm(p,22,3,41)-.5; f=fbm(p*A([1,1,3]),120,3,42)-.5; col[m]*=(1+a*.45+f*.25)[:,None]
    boot=ss(.30,.10,p[:,2]); sc=ss(.54,.66,fbm(p*A([.6,1,2.4]),75,3,43))*(.25+.75*boot); to(m,sc*.42,'#b08d68' if n!='Ignara' else '#8a6a5c'); orm[m,1]=np.clip(orm[m,1]+.22*sc-.08*a,.2,1)
    to(m,ss(.13,.0,p[:,2]+a*.12)*.6,'#77654f'); H[m]+=f*.0016-sc*.0008
    if n=='Ignara':      # bodice: crisp red panel with a seam and saddle stitches
        t=(p[:,2]>1.085)&(p[:,2]<1.43)&(np.abs(p[:,0])<.17)&(np.hypot(p[:,0],p[:,1])<.20); e=np.abs(p[:,0])-(.066+.12*np.clip(p[:,2]-1.1,0,1))+.003*np.sin(60*p[:,2]); e=np.where(p[:,1]<0,e,.1)
        g_=ss(1.0,1.27,p[:,2])[:,None]; base=np.where((e<0)[:,None],hx('#54121d')*(1-g_)+hx('#9c1a2c')*g_,hx('#2a2127')); w=(1+a*.5+f*.25)[:,None]; col[m]=np.where(t[:,None],base*w,col[m])
        to(m,np.exp(-(e/.0035)**2)*t*.7,'#14090c'); H[m]-=np.exp(-(e/.004)**2)*t*.0018
        to(m,ss(.0022,.0010,np.abs(e+.010))*((p[:,2]*62+.13*np.sin(p[:,2]*90))%1<.58)*t*.9,'#c99a5c')
    # ------------ metal: tarnish and scratches
    m=pick('metal'); p=P[m]; t=ss(.45,.72,fbm(p,48,3,51)); to(m,t*.45,'#4a3a26'); orm[m,1]=np.clip(orm[m,1]+.32*t,0,1); k=ss(.70,.76,fbm(p*A([1,.3,4]),130,2,52)); col[m]=np.clip(col[m]*(1+.35*k[:,None]),0,1); H[m]-=(t*.4+k*.5)*.0008
    # ------------ staff: dark and polished where the hand holds it
    m=pick('wood'); p=P[m]
    if len(p) and c.grip and n!='Ignara':
        near=np.hypot(p[:,0]-c.grip[0],p[:,1]-c.grip[1])<.06; k=np.exp(-((p[:,2]-c.grip[2])/.15)**2)*near; col[m]*=(1-.32*k)[:,None]; orm[m,1]=np.clip(orm[m,1]-.33*k,.2,1); f=fbm(p*A([1,1,.12]),170,3,61)-.5; col[m]*=(1+f*.5*near)[:,None]; H[m]+=f*.0022*near*(1-.7*k)
    m=pick('hair'); p=P[m]; f=fbm(p*A([1,1,.07]),150,3,71)-.5; a=fbm(p,9,2,72)-.5; col[m]*=(1+f*.62+a*.25)[:,None]; H[m]+=f*.0045
    if n=='Aldemar': k=np.exp(-((p-A(c.H))[:,0]/(.42*R))**2)*np.exp(-(((p-A(c.H))[:,2]+.50*R)/(.17*R))**2)*ss(-.80,-.95,(p-A(c.H))[:,1]/R); to(m,k*.30,'#b8935a')   # pipe smoke
    # ------------ sewn patches
    m=pick('cloth','leather','wood'); p=P[m]; rr=np.random.RandomState(3)
    for ce,no,w,h,turn,cl,th in c.patches:
        ce,no=A(ce),A(no)/np.linalg.norm(no); d=p-ce; near=(np.linalg.norm(d,axis=1)<(w+h)*1.3)&(np.abs(d@no)<.075)
        sx=np.cross([0,0,1],no); sx/=np.linalg.norm(sx); sz=np.cross(no,sx); u0,v0=d@sx,d@sz; u=u0*np.cos(turn)+v0*np.sin(turn); v=-u0*np.sin(turn)+v0*np.cos(turn)
        wob=.004*np.sin(70*v+1)+.003*np.sin(110*u); e=np.maximum(np.abs(u)-w-wob+.12*v,np.abs(v)-h-wob-.08*u)     # crooked edge
        k=ss(.0015,-.0015,e)*near; to(m,k*.92,cl); nf=fbm(p,130,2,81)-.5; col[m]*=(1+k*(nf*.45))[:,None]; H[m]+=k*.0022; orm[m,1]=np.where(k>.5,.9,orm[m,1]); orm[m,2]*=1-k
        to(m,np.exp(-(e/.004)**2)*near*.35,'#1a1210')
        # stitches, each a little off
        N=4 if n!='Moosbart' else 5; st=np.zeros(len(p))
        for side in range(4):
            for i in range(N):
                t=-1+2*(i+.5)/N+rr.uniform(-.06,.06); L=rr.uniform(.009,.014); an=rr.uniform(-.4,.4)
                if rr.rand()<.05: continue
                cu,cv=((t*w,h*(1 if side==0 else -1)) if side<2 else (w*(1 if side==2 else -1),t*h)); cu-=.12*cv*(side>1); du,dv=((np.sin(an),np.cos(an)) if side<2 else (np.cos(an),np.sin(an)))
                a_,b_=u-cu,v-cv; al=np.clip(a_*du+b_*dv,-L,L); st=np.maximum(st,ss(.0034,.0018,np.hypot(a_-al*du,b_-al*dv)))
        st=st*near; to(m,st*.95,th); H[m]+=st*.0018
    # ------------ height to normal
    dx=np.roll(P,-1,1)-np.roll(P,1,1); dy=np.roll(P,-1,0)-np.roll(P,1,0); lx=np.linalg.norm(dx,axis=2); ly=np.linalg.norm(dy,axis=2)
    ok=(lx>1e-6)&(ly>1e-6)&(lx<.02)&(ly<.02); 
    for ax in (0,1):
        for s in (1,-1): ok&=np.roll(mid,s,ax)==mid
    hx_=np.where(ok,(np.roll(H,-1,1)-np.roll(H,1,1))/np.maximum(lx,1e-6),0); hy=np.where(ok,(np.roll(H,-1,0)-np.roll(H,1,0))/np.maximum(ly,1e-6),0)
    N_=T['Normal']*2-1; N_[:,:,0]-=np.clip(hx_,-.8,.8); N_[:,:,1]+=np.clip(hy,-.8,.8); N_/=np.linalg.norm(N_,axis=2,keepdims=True)+1e-9; T['Normal']=N_*.5+.5
    np.clip(col,0,1,out=col); T['BaseColor']=col; T['ORM']=orm
