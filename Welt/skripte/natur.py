"""Baeume und Buesche. Stamm nutzt den gemeinsamen Stoff, Laub sind Karten mit weichen Normalen."""
from bau import *
def baum(name,seed,h,kronen,staemme,farben,karte=1.5,dichte=1.0,haenge=False,glut=0):
    """kronen: [(x,y,z,radius)], farben: (dunkel, hell)"""
    b=Bau(name,seed); r=b.r
    for pts,r0,r1 in staemme: b.rohr(pts,(lambda r0,r1:lambda t:r0*(1-t)**1.0+r1*t+r0*.7*max(0,.10-t)*8)(r0,r1),8,'rinde','#ffffff',max(6,len(pts)*2))
    for i in range(5):
        if staemme: a=2*pi*i/5+r.random(); r0=staemme[0][1]; x0,_,z0=staemme[0][0][0]; b.rohr([(x0+r0*.4*sin(a),r0*1.3,z0+r0*.4*cos(a)),(x0+r0*1.7*sin(a),r0*.35,z0+r0*1.7*cos(a)),(x0+r0*3.0*sin(a),-.15,z0+r0*3.0*cos(a))],lambda t:r0*.34*(1-t)+.02,5,'rinde','#ffffff',4)
    if not staemme: b.rohr([(0,-.1,0),(0,.3,0),(.05,.7,0)],.06,5,'rinde')
    b.box_=[[0,0,max(.3,staemme[0][1]*1.1),max(.3,staemme[0][1]*1.1),h]] if staemme else []; b.fertig(0)
    P=[];N=[];U=[];C=[];F=[]; d0,d1=hx(farben[0])**1.9,hx(farben[1])**1.9; ymin=min(k[1]-k[3] for k in kronen); ymax=max(k[1]+k[3] for k in kronen)
    for cx,cy,cz,R in kronen:
        n=int(26*R*R*dichte*.42)+10
        for i in range(n):
            v=np.array([r.gauss(0,1) for _ in range(3)]); v/=np.linalg.norm(v); 
            if v[1]<-.55 and not haenge: v[1]*=-.5
            q=R*r.uniform(.62,1.0); c=np.array([cx,cy,cz])+v*q*[1,.82,1]; s=karte*r.uniform(.75,1.25)*(.6+.4*min(1,R/2)); nn=v*.8+np.array([r.gauss(0,.35) for _ in range(3)]); nn/=np.linalg.norm(nn); up=np.array([0,1,0]) if not haenge else np.array([0,-1,0]); x=np.cross(up,nn); x/=np.linalg.norm(x)+1e-6; y=np.cross(nn,x); a=r.uniform(-.7,.7) if not haenge else r.uniform(-.2,.2); X=x*cos(a)+y*sin(a); Y=-x*sin(a)+y*cos(a); k=len(P)
            lz=2.1 if haenge else 1
            innen=max(0,(q/R-.62)/.38); hh=(c[1]-ymin)/(ymax-ymin)
            # andere Kronen verdunkeln
            tief=min([1]+[max(0,np.linalg.norm((c-np.array(K[:3]))/[1,.82,1])/K[3]) for K in kronen if K[:3]!=(cx,cy,cz)]); 
            for u,w in ((-1,-1),(1,-1),(1,1),(-1,1)):
                p=c+X*u*s*.5+Y*w*s*.5*lz; P.append(p); m=v+(p-c)*.35/s; m[1]+=.25; N.append(m/np.linalg.norm(m)); U.append((.5+.5*u,.5+.5*w)); hell=(.30+.42*hh+.28*innen)*(.55+.45*min(1,tief**1.5))*r.uniform(.9,1.1); C.append(np.r_[np.clip((d0+(d1-d0)*np.clip(hell*1.1,0,1))*(.55+.5*hell),0,1),glut*r.random()**3])
            F+=[(k,k+1,k+2),(k,k+2,k+3)]
    l=Bau(name+'_laub',1); C=np.array(C); l.fert=(np.array(P,'f4'),np.array(N,'f4'),np.array(U,'f4'),(np.sqrt(C[:,:3])*255).astype('u1'),(C[:,3]*255).astype('u1'),np.array(F,'u4')); return [b,l]
def tanne(name,seed,h,farben):
    b=Bau(name,seed); r=b.r; b.rohr([(0,-.2,0),(.1,h*.5,0),(0,h*.97,.05)],lambda t:.28*(1-t)+.03,7,'rinde','#d8c8c0',6); b.box_=[[0,0,.35,.35,h]]; b.fertig(0); P=[];N=[];U=[];C=[];F=[]; d0,d1=hx(farben[0])**1.9,hx(farben[1])**1.9; L_=13
    for j in range(L_):
        t=j/(L_-1); y=h*(.14+.84*t); R=h*.27*(1-t)**.85+.18; n=max(4,int(13*(1-t)+4))
        for i in range(n):
            a=2*pi*(i+r.random()*.6)/n+j; o=np.array([sin(a),0,cos(a)]); s=np.array([cos(a),0,-sin(a)]); y0=y+r.uniform(-.15,.15); w=R*.52+.12; k=len(P)
            for u,v in ((-1,0),(1,0),(1,1),(-1,1)):
                p=np.array([0,y0,0])+o*R*v*1.05+s*u*w*(.55+.5*v)+[0,-R*.42*v**1.6+.12*h*.1,0]; P.append(p); m=o*.75+np.array([0,.65,0])+s*u*.2; N.append(m/np.linalg.norm(m)); U.append((.5+.45*u,.95-.9*v)); q=.35+.65*v*(.5+.5*t); C.append(np.r_[np.clip((d0+(d1-d0)*q)*(.5+.55*v),0,1),0])
            F+=[(k,k+1,k+2),(k,k+2,k+3)]
    l=Bau(name+'_laub',1); C=np.array(C); l.fert=(np.array(P,'f4'),np.array(N,'f4'),np.array(U,'f4'),(np.sqrt(C[:,:3])*255).astype('u1'),(C[:,3]*255).astype('u1'),np.array(F,'u4')); return [b,l]
def alle():
    o=[]
    o+=baum('linde',71,9,[(0,6.6,0,2.7),(1.7,5.7,.7,1.9),(-1.6,6.0,-.6,2.0),(.3,5.6,-1.8,1.7),(-.4,5.4,1.7,1.7),(.2,8.6,.1,1.8)],[([(0,-.2,0),(.15,1.8,.05),(-.05,3.6,0),(.1,6,0)],.36,.12),([(0,3,0),(1.0,4.4,.4),(1.7,5.6,.7)],.15,.05),([(0,3.2,0),(-1,4.6,-.4),(-1.6,6,-.6)],.15,.05)],('#1f4030','#9fc25a'))
    o+=baum('eiche',72,11,[(0,7.6,0,3.2),(2.8,6.4,.9,2.4),(-2.7,6.7,-1.0,2.5),(.5,6.3,-2.8,2.2),(-.7,6.2,2.7,2.2),(.4,10,.2,2.2)],[([(0,-.3,0),(-.2,1.8,.1),(.2,3.6,0),(0,7,0)],.62,.16),([(.1,2.8,0),(1.6,4.6,.5),(2.8,6.2,.9)],.26,.06),([(.1,3,0),(-1.5,4.7,-.6),(-2.7,6.4,-1)],.26,.06),([(.1,3.4,0),(.4,5,-1.4),(.5,6.2,-2.6)],.2,.05)],('#1c3a34','#74a052'),1.7)
    o+=baum('kirsche',73,7,[(0,5,0,2.1),(1.5,4.4,.5,1.6),(-1.4,4.6,-.5,1.7),(.2,4.3,-1.5,1.4),(-.3,4.2,1.4,1.4)],[([(0,-.2,0),(.25,1.2,0),(-.1,2.6,.1),(0,4.8,0)],.27,.08),([(0,2,0),(.9,3.2,.3),(1.5,4.3,.5)],.11,.04),([(0,2.2,0),(-.8,3.4,-.3),(-1.4,4.5,-.5)],.11,.04)],('#8d3f86','#ffc4dc'),1.2,1.15,glut=.10)
    o+=baum('zauberbaum',74,20,[(0,14,0,5.2),(5,12,1.5,3.8),(-4.8,12.4,-1.8,4.0),(1,12,-5,3.6),(-1.2,11.6,5,3.6),(.4,18,.2,3.6)],[([(0,-.6,0),(-.7,3.2,.3),(.6,7,0),(0,13,0)],1.5,.35),([(0,4.6,0),(2.8,8.4,.8),(5,11.6,1.5)],.6,.12),([(0,5.2,0),(-2.6,8.8,-1),(-4.8,12,-1.8)],.6,.12),([(0,6,0),(.8,9,-2.6),(1,11.6,-4.8)],.45,.1),([(0,6,0),(-.9,8.8,2.6),(-1.2,11.2,4.8)],.45,.1)],('#1d4a6e','#8ff0dc'),1.9,.95,True,glut=.5)
    o+=tanne('tanne',75,12,('#16342f','#4d8061')); o+=tanne('tanne2',76,8.5,('#1b3a3c','#5f9a7c'))
    o+=baum('busch',77,1.6,[(0,.7,0,1.0),(.8,.55,.3,.75),(-.7,.5,-.2,.7)],[],('#20402c','#8cb45a'),.8,1.6)
    o+=baum('bluetenbusch',78,1.6,[(0,.7,0,1.0),(.7,.55,-.4,.75)],[],('#4a2f74','#d9a0f4'),.7,1.7,glut=.12)
    return o
