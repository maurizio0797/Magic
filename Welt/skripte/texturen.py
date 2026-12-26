"""Malt die Oberflaechen der Welt (kachelbar, 512x512) und legt sie untereinander in zwei Bilder.
farbe.webp: Farbe | relief.webp: Normale x, Normale y, Rauheit | leucht.webp: Leuchten"""
import numpy as np, sys, os
from PIL import Image, ImageFilter
N=512
LAGEN=['putz','holz','ziegel','sandstein','dachziegel','schiefer','pflaster','fenster','tuer','metall','gras','weg','fels','rinde','blattwerk','reisig','kirchenfenster','stoff']
def rng(s): return np.random.RandomState(s)
def hx(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def noise(seed,beta=1.6,lo=1,hi=200,sx=1,sy=1):
    f=np.fft.fftfreq(N)*N; fx,fy=np.meshgrid(f*sx,f*sy); r=np.hypot(fx,fy); a=np.where((r>=lo)&(r<=hi),1/np.maximum(r,1)**beta,0)
    q=np.real(np.fft.ifft2(np.fft.fft2(rng(seed).randn(N,N))*a)); q-=q.mean(); return q/q.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
def ramp(t,*cols):
    c=[hx(q) for q in cols]; t=np.clip(t,0,1)*(len(c)-1); i=np.minimum(t.astype(int),len(c)-2); f=(t-i)[...,None]; c=np.array(c); return c[i]*(1-f)+c[i+1]*f
Y,X=np.mgrid[0:N,0:N].astype(float)
def tiles(rows,cols,shift=.5,jit=0,seed=1,wob=0):
    """Reihen aus Steinen: Nummer, Abstand zum Rand (in Pixel), Lage im Stein"""
    wy=noise(seed+50,2,2,14)*wob; wx=noise(seed+51,2,2,14)*wob; h=N/rows; y=(Y+wy)%N; r=(y//h).astype(int)%rows; w=N/cols; o=(r%2)*shift*w+rng(seed).uniform(-jit,jit,rows)[r]*w
    x=(X+wx+o)%N; c=(x//w).astype(int)%cols; u=(x%w)/w; v=(y%h)/h; d=np.minimum(np.minimum(u,1-u)*w,np.minimum(v,1-v)*h); return r*cols+c,d,u,v
def voronoi(n,seed,relax=3,sq=1):
    p=rng(seed).uniform(0,N,(n,2))
    for k in range(relax+1):
        d1=np.full((N,N),1e9); d2=d1.copy(); idx=np.zeros((N,N),int)
        for i,(px,py) in enumerate(p):
            dx=np.abs(X-px); dx=np.minimum(dx,N-dx); dy=np.abs(Y-py); dy=np.minimum(dy,N-dy); d=np.sqrt(dx*dx+(dy*sq)**2); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); d1=np.where(m,d,d1); idx=np.where(m,i,idx)
        if k<relax:
            for i in range(n):
                m=idx==i
                if m.any(): dx=(X[m]-p[i,0]+N/2)%N-N/2; dy=(Y[m]-p[i,1]+N/2)%N-N/2; p[i]=(p[i]+[dx.mean(),dy.mean()])%N
    return idx,d2-d1,d1
def per(idx,seed,a=0,b=1): return rng(seed).uniform(a,b,idx.max()+1)[idx]
def dab(c,k=5):
    """verwischt feine Koernung zu Pinseltupfern"""
    im=Image.fromarray((np.clip(np.pad(c,((16,16),(16,16),(0,0)),'wrap'),0,1)*255).astype('u1')); return np.asarray(im.filter(ImageFilter.MedianFilter(k)),float)[16:-16,16:-16]/255
R={}
def lage(f): R[f.__name__]=f; return f
G=lambda s,**k: noise(s,**k)
@lage
def putz():
    h=G(1,beta=1.2,lo=3)*.5+G(2,beta=2,lo=1,hi=20)*.4; t=ss(-2,2,G(3,beta=2,hi=14)); c=ramp(t,'#d9cfbf','#ece5d8','#f4efe6'); st=ss(1.2,2.4,G(4,beta=1.7,lo=2,sx=1,sy=.35)); c=mix(c,hx('#a89a86'),st*.35)
    cr=ss(.05,0,np.abs(G(5,beta=2.2,lo=2,hi=60)))*ss(.6,1.4,G(6,beta=2,hi=8)); c=mix(c,hx('#7d7062'),cr*.6); return c,h*.6-cr*1.5,.92+0*h,0*h
@lage
def holz():
    g=G(11,beta=1.1,lo=4,sx=.06,sy=1); w=np.sin(X/N*2*np.pi*9+G(12,beta=2,hi=10)*1.6); t=ss(-2,2,g+w*.6); c=ramp(t,'#6b5644','#927860','#b39a7e'); cr=ss(1.5,2.3,G(13,beta=.9,lo=6,sx=.05,sy=1)); c=mix(c,hx('#33261c'),cr*.8); return c,g*.8+w*.5-cr*2,.85+0*g,0*g
@lage
def ziegel():
    i,d,u,v=tiles(16,8,.5,.04,3,2.2); e=d+G(22,beta=1,lo=8)*.7; m=ss(1.0,3.2,e); t=per(i,4); c=ramp(t,'#7c3b2b','#9c4a33','#b25b3d','#a85540','#8a4a3c'); c*=(1+.10*G(23,beta=1.3,lo=4))[...,None]; dk=per(i,5)>.93; c=np.where(dk[...,None],c*.62+.05,c)
    c=mix(c,hx('#e0a07a'),ss(5,2.4,d)*(v<.3)*.28); c=mix(hx('#b9a893')*(1+.06*G(24))[...,None],c,m); return c,m*2.4+per(i,6,-.5,.5)*m+G(25,beta=1)*.22,.9-.1*m,0*m
@lage
def sandstein():
    i,d,u,v=tiles(7,4,.5,.12,31,3); m=ss(.6,3.5,d+G(32,beta=1,lo=8)*.8); t=per(i,33); c=ramp(t,'#a8967a','#c2ae8a','#cdbb98','#b7a07c','#bfae93'); b=G(34,beta=1.5,lo=2,sx=1,sy=.35); c*=(1+.07*b+.05*G(35,beta=1.1,lo=5))[...,None]
    c=mix(c,hx('#efdfbb'),ss(9,3,d)*(v<.25)*.35); c=mix(c,hx('#6f6552'),ss(.8,2.2,G(36,beta=1.8,lo=2))*.35); c=mix(hx('#83765f')+0*c,c,m); return c,m*2.0+per(i,37,-.6,.6)*m+G(38,beta=1.1)*.35,.9+0*m,0*m
def schuppen(rows,cols,seed,cols_,rund):
    H=np.full((N,N),-9.); ID=np.zeros((N,N),int); E=np.zeros((N,N)); hh=N/rows; w=N/cols; r_=rng(seed)
    jx=r_.uniform(-.05,.05,(rows,cols)); jy=r_.uniform(-.07,.07,(rows,cols))
    for k in range(rows*2):
        r=k%rows; o=(r%2)*.5*w
        for s in (0,-N,N):
            yy=Y-r*hh+s; x=(X+o)%N; c=(x//w).astype(int)%cols; u=(x%w)/w-.5+jx[r,c]; v=yy/hh+jy[r,c]
            tip=1.35-(rund*(np.abs(u)*2)**2.4); inside=(v>=0)&(v<tip)&(np.abs(u)<.485); h=v*1.1+r_.uniform(0,.0)+.35*np.cos(u*3)*(1 if rund else .4); m=inside&(h>H) if False else inside&((v<1.0)|(H<-5)|True)
            # untere Kante einer Reihe liegt ueber der naechsten
            new=np.where(inside,h,-9); m=new>H; H=np.where(m,new,H); ID=np.where(m,r*cols+c,ID); E=np.where(m,tip-v,E)
    return H,ID,E
@lage
def dachziegel():
    H,i,E=schuppen(8,8,41,None,.55); t=per(i,42); c=ramp(t,'#8f3f2b','#a94e33','#bd6240','#9a4836','#7f3d30'); c*=(1+.08*G(43,beta=1.3,lo=3))[...,None]; c=mix(c,hx('#f0a878'),ss(.16,.03,E)*.4); c=mix(c,hx('#3a1c18'),ss(.0,-.6,H)*.8); mo=ss(.5,1.8,G(44,beta=1.3,lo=2,hi=40)+.5*t); c=mix(c,hx('#7d7a44'),mo*.38); return c,H*3.2+G(45,beta=1)*.2,.82+0*H,0*H
@lage
def schiefer():
    H,i,E=schuppen(10,8,51,None,.28); t=per(i,52); c=ramp(t,'#3f4a5c','#566278','#6b7890','#4c5568','#5d6a86'); c*=(1+.08*G(53,beta=1.2,lo=3))[...,None]; c=mix(c,hx('#b3c3d6'),ss(.12,.02,E)*.4); c=mix(c,hx('#1a1e2a'),ss(.0,-.6,H)*.8); return c,H*2.4+G(55,beta=1)*.25,.58+.1*t,0*H
@lage
def pflaster():
    i,e,d=voronoi(95,61,4); m=ss(1.5,7,e); t=per(i,62); c=ramp(t,'#7d7a80','#97918f','#aaa299','#8a8488','#9c9ca6'); c*=(1+.07*G(63,beta=1.2,lo=3))[...,None]; c=mix(c,hx('#d9d0c2'),ss(20,6,d)*.22); mo=ss(.2,1.4,G(64,beta=2,hi=16)); fu=mix(hx('#4f463e')+0*c,hx('#5c6a38'),mo); c=mix(fu,c,m); return c,np.sqrt(np.clip(e/14,0,1))*4+G(65,beta=1)*.2,.88-.2*m*ss(20,4,d),0*m
@lage
def fenster():
    u=X/N; v=1-Y/N; rx=((u*4+v*6)%1); ry=((u*4-v*6)%1); le=np.minimum(np.minimum(rx,1-rx),np.minimum(ry,1-ry)); blei=ss(.045,.02,le); pid=(np.floor(u*4+v*6)*7+np.floor(u*4-v*6)*13).astype(int); pid-=pid.min(); t=per(pid,72)
    fr=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v)); sp=ss(.035,.02,np.abs(u-.5))+ss(.03,.018,np.abs(v-.62)); ra=np.clip(ss(.075,.06,fr)+sp,0,1)
    glow=np.clip(.45+.55*np.exp(-(((u-.5)/.42)**2+((v-.42)/.40)**2))+.22*(t-.5)+.05*G(73,beta=1.5),0,1); c=ramp(glow,'#8a4a1c','#e59a3c','#ffd98a'); c=mix(c,hx('#2b2420'),blei*.85); hz=ramp(ss(-2,2,G(74,beta=1.2,sx=1,sy=.1)),'#4c392b','#6d5440'); c=mix(c,hz,ra); return c,ra*3+blei*.8+t*.3,.25+.6*ra,glow*(1-ra)*(1-blei*.9)
@lage
def tuer():
    p=(X/N*5); f=np.minimum(p%1,1-p%1); i=(p.astype(int)); g=G(81,beta=1.1,lo=4,sx=.06,sy=1); c=ramp(ss(-2,2,g)+.0,'#8a7a6a','#b5a48f','#cfc0aa')*(per(i,82,.82,1.05))[...,None]; ri=ss(.05,.015,f); c=mix(c,hx('#2a2019'),ri); bd=(np.abs(Y/N-.2)<.045)|(np.abs(Y/N-.8)<.045); c=np.where(bd[...,None],hx('#3b3836')*(1+.1*g)[...,None],c); ni=bd&(np.hypot((p%1-.5)*N/5,np.where(Y<N/2,Y/N-.2,Y/N-.8)*N)<7); c=np.where(ni[...,None],hx('#8a8580'),c); return c,g*.5-ri*3+bd*2.5+ni*2,.75-.2*bd,0*g
@lage
def metall():
    g=G(91,beta=1.6,lo=2); s=G(92,beta=.8,lo=10,sx=1,sy=.2); c=ramp(ss(-2,2,g+.4*s),'#8d8478','#c9bfae','#efe7d6'); return c,g*.4+s*.2,.42+.12*ss(-1,1,g),0*g
@lage
def gras():
    g=G(101,beta=1.0,lo=5,sx=.45,sy=1); b=G(102,beta=2,hi=12); c=ramp(ss(-2.2,2.2,g+b*.5),'#38501f','#527030','#6d8a3c','#8aa04c'); return dab(c,3),g*.9,.95+0*g,0*g
@lage
def weg():
    g=G(111,beta=1.4,lo=2); c=ramp(ss(-2,2,g),'#6e5a42','#8b7352','#a68d68'); i,e,d=voronoi(130,112,1); st=(per(i,113)>.72)*ss(1.5,5,e)*ss(16,9,d); c=mix(c,ramp(per(i,114),'#8d867b','#b6aa98'),st); return dab(c,3),g*.6+st*2.2,.95+0*g,0*g
@lage
def fels():
    a=G(121,beta=1.7,lo=1); r=-np.abs(G(122,beta=1.7,lo=2,hi=70)); h=a*.7+r*1.3; i,e,d=voronoi(26,123,1,1.6); k=ss(0,6,e); h=h+k*1.6+per(i,124,-1,1); c=ramp(ss(-3,3,h),'#4d4b52','#77736f','#9c958a','#b9b0a0'); c=mix(hx('#34323a')+0*c,c,ss(0,4,e)*.7+.3); mo=ss(.6,1.7,G(125,beta=2,hi=18)); c=mix(c,hx('#66763a'),mo*.6); return dab(c,3),h*1.5,.92+0*h,0*h
@lage
def rinde():
    r=np.abs(G(131,beta=1.4,lo=3,sx=.18,sy=1)); h=ss(0,1.4,r); c=ramp(h,'#33261f','#5d483a','#86705a','#a08b72'); mo=ss(.7,1.8,G(132,beta=2,hi=12)); c=mix(c,hx('#6c7a3e'),mo*.5); return c,h*4,.95+0*h,0*h
@lage
def blattwerk():
    c=np.zeros((N,N,3))+hx('#2f4a22'); H=np.zeros((N,N))-1; q=rng(141)
    for k in range(420):
        px,py,a,l=q.uniform(0,N),q.uniform(0,N),q.uniform(0,6.28),q.uniform(20,40); dx=(X-px+N/2)%N-N/2; dy=(Y-py+N/2)%N-N/2; u=dx*np.cos(a)+dy*np.sin(a); v=-dx*np.sin(a)+dy*np.cos(a); m=np.abs(v)<l*.32*np.sqrt(np.clip(1-(u/l)**2,0,1)); co=ramp(np.array([k/420*.75+q.uniform(0,.25)]),'#35521f','#5c8032','#86a84a','#a9c263')[0]; sh=.85+.25*(v>0)-.3*np.exp(-(v/1.6)**2); c=np.where(m[...,None],co*sh[...,None],c); H=np.where(m,k/420*2+.4*np.cos(v/l*4),H)
    return c,H*1.6,.8+0*H,0*H
@lage
def reisig():
    c=np.zeros((N,N,3))+hx('#241c18'); H=np.zeros((N,N))-1; q=rng(151)
    for k in range(700):
        px,py,a,l,w=q.uniform(0,N),q.uniform(0,N),q.choice([-1,1])*q.uniform(.0,.5),q.uniform(50,150),q.uniform(1.2,3.2); dx=(X-px+N/2)%N-N/2; dy=(Y-py+N/2)%N-N/2; u=dx*np.cos(a)+dy*np.sin(a); v=-dx*np.sin(a)+dy*np.cos(a)+6*np.sin(u/22+k); m=(np.abs(v)<w)&(np.abs(u)<l); co=ramp(np.array([k/700*.7+q.uniform(0,.3)]),'#3d3028','#6d5846','#9a836a','#c9bda8')[0]; c=np.where(m[...,None],co*(1-.3*(v/w)[...,None]),c); H=np.where(m,k/700*3,H)
    return c,H*1.5,.95+0*H,0*H
@lage
def kirchenfenster():
    u=X/N; v=1-Y/N; i,e,d=voronoi(70,161,1); t=per(i,162); c=ramp(t,'#2f6fd0','#43b6c9','#e9b040','#d8493f','#7d4fc4','#4fae6a','#f0d79a'); br=.65+.35*np.exp(-((u-.5)/.4)**2); le=ss(3.2,1.2,e); sp=np.clip(ss(.022,.012,np.abs(u-1/3))+ss(.022,.012,np.abs(u-2/3)),0,1); le=np.clip(le+sp,0,1); return mix(c,hx('#17141a'),le),le*2.5,.3+0*u,br*(1-le)*.9
@lage
def stoff():
    g=np.sin(X/N*2*np.pi*64)*np.sin(Y/N*2*np.pi*64); s=(X/N*4%1)<.5; c=np.where(s[...,None],hx('#f2e8d4'),hx('#c8c0b4')); c=c*(1+.05*G(171,beta=1.5)+.05*g)[...,None]; return c,g*.5+G(172,beta=2,hi=10)*.4,.95+0*g,0*g
def blatt():
    """Laubbueschel mit Durchsicht fuer Baeume (512, RGBA)"""
    c=np.zeros((N,N,3))+.35; A=np.zeros((N,N)); q=rng(201); n=74
    for k in range(n):
        a0=q.uniform(0,6.28); r=np.sqrt(q.uniform(0,1))*175*(1-k/n*.25); px,py=N/2+r*np.cos(a0),N/2+r*np.sin(a0); a=a0+q.normal(0,.6); l=q.uniform(30,48); dx=X-px; dy=Y-py; u=dx*np.cos(a)+dy*np.sin(a); v=-dx*np.sin(a)+dy*np.cos(a); m=np.abs(v)<l*.36*np.clip(1-(u/l)**2,0,1)**.7*(1+.25*u/l*-1); br=.55+.45*k/n+q.uniform(-.1,.1); sh=br*(1+.12*np.sign(v)-.22*np.exp(-(v/1.5)**2)+.10*u/l); c=np.where(m[...,None],np.clip(sh,0,1)[...,None]*np.array([1,1,.94]),c); A=np.where(m,1,A)
    return np.dstack([c,A])
def main(out):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: res=list(ex.map(one,LAGEN))
    F=np.concatenate([r[0] for r in res]); B=np.concatenate([r[1] for r in res]); E=np.concatenate([r[2] for r in res])
    for a,n,q in ((F,'farbe',90),(B,'relief',90)): Image.fromarray(a).save(f'{out}/{n}.webp',quality=q,method=6)
    Image.fromarray(E).resize((256,256*len(LAGEN)),Image.LANCZOS).save(f'{out}/leucht.webp',quality=88)
    b=blatt(); Image.fromarray((b*255).astype('u1'),'RGBA').save(f'{out}/laub.webp',quality=90,method=6)
def one(n):
    c,h,r,e=R[n](); h=h*1.0; dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5; l=np.sqrt(dx*dx+dy*dy+1)
    u8=lambda a:(np.clip(a,0,1)*255+.5).astype('u1'); return u8(c),u8(np.dstack([-dx/l*.5+.5,dy/l*.5+.5,r])),u8(e)
if __name__=='__main__': main(sys.argv[1])
