"""Buergerhaeuser im Muensterlaender Stil: Fachwerk, Backstein mit Treppengiebel, Sandstein, Putz. Vorderseite zeigt nach +z."""
from bau import *
def haus(name,seed,art,w,d,stock,dachl='dachziegel',dachc='#ffffff',wand='#fff4e0',balk='#5b3d2b',laden=None,H=None,giebel='einfach',laden_eg=True,schild=None,blumen='#e2607a',schief=.55):
    b=Bau(name,seed); r=b.r; hs=[3.3]+[2.8]*(stock-1); yt=sum(hs); H=H or w*.62; ste='ziegel' if art=='ziegel' else 'sandstein' if art=='sand' else 'putz'
    b.kiste((0,-.15,0),(w+.18,1.2,d+.18),'sandstein','#cfc8bb',None,'vhlro',.03)
    y=0; jut=0; masse=[]
    for i,h in enumerate(hs):
        j=.24*i if art=='fach' else 0; W,D=w+2*j*.5,d+2*j; lg,c=(ste,wand) if not(art=='fach' and i==0 and seed%2) else ('sandstein','#efe6d6')
        for a,b0 in ((0,D/2),(pi,D/2),(pi/2,W/2),(-pi/2,W/2)):
            ww=W if a in (0,pi) else D
            with b.an((0,y,0),ry(a)): b.quad((-ww/2,0,b0),(ww/2,0,b0),(ww/2,h,b0),(-ww/2,h,b0),lg,c,int(ww/1.2),3,o=(0,0,0))
        if art=='fach':
            if i:
                b.kiste((0,y-.02,0),(W+.10,.24,D+.10),'holz',balk,None,'vhlru',.015,0)
                for k in range(int(W/.75)): b.kiste((-W/2+.4+k*.75,y-.2,D/2-.05),(.18,.2,.34),'holz',balk,None,'vlru',.02)
            if i or not seed%2:
                for a,b0,ww in ((0,D/2,W),(pi,D/2,W),(pi/2,W/2,D),(-pi/2,W/2,D)):
                    with b.an((0,y,0),ry(a)):
                        n=max(3,round(ww/1.45)); z=b0+.035
                        for k in range(n+1): x=-ww/2+.1+(ww-.2)*k/n; b.balken((x+r.uniform(-.03,.03),.05,z),(x+r.uniform(-.03,.03),h-.02,z),.2+r.uniform(-.02,.03),.12,'holz',balk)
                        b.balken((-ww/2,h*.36,z-.01),(ww/2,h*.36+r.uniform(-.03,.03),z-.01),.16,.11,'holz',balk); b.balken((-ww/2,h-.1,z),(ww/2,h-.1,z),.2,.12,'holz',balk)
                        for k in ((0,1),(n-1,-1)):
                            x=-ww/2+.1+(ww-.2)*(k[0]+(k[1]<0))/n; b.balken((x+k[1]*(ww/n)*.92,.1,z-.015),(x,h*.9,z-.015),.16,.1,'holz',balk)
                        if a in (0,pi) and i:
                            for k in range(1,n-1):
                                if r.random()<.45: x=-ww/2+.1+(ww-.2)*k/n; q=(ww-.2)/n; b.balken((x+.08,.08,z-.02),(x+q-.08,h*.34,z-.02),.12,.09,'holz',balk); b.balken((x+q-.08,.08,z-.02),(x+.08,h*.34,z-.02),.12,.09,'holz',balk)
        elif i: b.kiste((0,y,0),(w+.16,.16,d+.16),'sandstein','#efe6d2',None,'vhlrou',.012)
        masse.append((y,h,W,D)); y+=h
    W,D=masse[-1][2:]; f=b.dach(W,D,y,H,dachl,dachc,.5,-.12 if giebel!='einfach' else .5,.92 if art=='fach' else 1.0,.2 if art=='fach' else .1)
    # Giebel
    gp=[(W/2*(1-t),y+H*t**(.92 if art=='fach' else 1)-.14*(t>0)) for t in np.linspace(0,1,6)]
    for a in (0,pi):
        front=a==0
        if giebel!='einfach' and front:
            if giebel=='treppe':
                n=5 if w<8 else 6; p=[]; 
                for k in range(n): x=(W/2+.12)*(1-k/n); p+=[(x,y+H*k/n+.25 if k else y),(x,y+H*(k+1)/n+.25)]
                p.append((0,p[-1][1]))
            else:   # geschweift
                p=[(W/2+.1,y),(W/2+.1,y+.5)]+[(W/2*(1-t)*(1-.0)+.25*sin(t*2*pi*1.0)*(W/8),y+.5+H*1.02*t) for t in np.linspace(.08,.9,9)]+[(.55,y+H*.98+.3),(.55,y+H+.7),(0,y+H+1.05)]
            with b.an((0,0,D/2+.14)): b.block(p,.42,ste,wand,('sandstein','#fff6e4'))
            with b.an((0,0,D/2+.14)):
                for (x0,y0),(x1,y1) in zip(p,p[1:]):
                    if abs(y1-y0)<1e-3 and x0>x1:
                        for s in ((1,-1) if x1>0 else (0,)): b.kiste((s*(x0+x1)/2,y1+.05,-.2),((x0-x1)+.16 if s else 2*x0+.16,.14,.56),'sandstein','#fff6e4',None,'vhlrou',.015)
            b.kiste((0,y+H+(.5 if giebel=='treppe' else 1.3),D/2-.06),(.3,.5,.3),'sandstein','#fff6e4',ry(.78),'vhlro',.02); b.busch((0,y+H+(.95 if giebel=='treppe' else 1.75),D/2-.06),.24,'#e8b75a','metall',7)
        else:
            with b.an((0,0,0),ry(a)):
                with b.an((0,0,D/2)): b.block(gp,.1,ste,wand)
                if art=='fach':
                    z=D/2+.035; hw=lambda q:W/2*(1-max(0,(q-y)/H)**(1/.92))
                    for q in (y+.08,y+H*.36,y+H*.66): b.balken((-hw(q)+.05,q,z),(hw(q)-.05,q,z),.18,.12,'holz',balk)
                    for x in (-W*.3,-W*.1,W*.1,W*.3): t=1-abs(x)/(W/2); b.balken((x,y,z),(x,y+H*t**.92-.1,z),.17,.11,'holz',balk)
                    for s in (-1,1): b.balken((s*W*.44,y+.1,z-.01),(s*W*.12,y+H*.36,z-.01),.15,.1,'holz',balk)
    # Fenster und Tueren
    vz=.10 if art=='fach' else 0
    for i,(y0,h,W_,D_) in enumerate(masse):
        n=max(2,int(W_/2.15)); fz=D_/2+vz; xs=[(-.5+(k+.5)/n)*W_*.96 for k in range(n)]
        if i==0:
            tx=r.randrange(n)
            for k,x in enumerate(xs):
                if k==tx: b.tuer((x,.42,fz),1.15,2.35,r.choice(['#7d3b2e','#3f5b4c','#35507a','#8a5a34']),'#f2e8d6',stufen=2); b.laterne((x+.95*(1 if k<n-1 else -1),2.35,fz))
                else: b.fenster((x,1.05,fz),1.45 if laden_eg else 1.05,1.55,balk if art=='fach' else '#f0e6d4',an=True,kasten=None,lage='holz' if art=='fach' else 'sandstein')
        else:
            for k,x in enumerate(xs): b.fenster((x,y0+.85,fz),.98,1.42,balk if art=='fach' else '#f0e6d4',laden=laden,kasten=blumen if r.random()<.45 else None,lage='holz' if art=='fach' else 'sandstein')
        for a,b0,ww in ((pi/2,W_/2+vz,D_),(-pi/2,W_/2+vz,D_),(pi,D_/2+vz,W_)):
            m=max(1,int(ww/3.4))
            for k in range(m):
                if r.random()<.75:
                    with b.an((0,0,0),ry(a)): b.fenster(((-.5+(k+.5)/m)*ww,y0+1.0,b0),.9,1.25,balk if art=='fach' else '#f0e6d4',laden=laden if i else None,lage='holz' if art=='fach' else 'sandstein')
    zg=D/2+(.14 if giebel!='einfach' else vz)
    if w>7: 
        for s in (-1,1): b.fenster((s*w*.13,y+H*.12,zg),.85,1.2,balk if art=='fach' else '#f0e6d4',laden=laden,lage='holz' if art=='fach' else 'sandstein')
    else: b.fenster((0,y+H*.12,zg),.95,1.25,balk if art=='fach' else '#f0e6d4',laden=laden,kasten=blumen,lage='holz' if art=='fach' else 'sandstein')
    b.fenster((0,y+H*.50,zg),.6,.8,balk if art=='fach' else '#f0e6d4',an=seed%3!=0,lage='holz' if art=='fach' else 'sandstein')
    # Gaube
    if r.random()<.7:
        s=r.choice([-1,1]); zz=r.uniform(-.15,.2)*D; t=.30; x=(W/2)*(1-t); yy=y+H*t
        with b.an((s*(x-.4),yy-.15,zz),ry(s*pi/2)): 
            b.block([(.7,0),(.7,1.1),(0,1.75)],1.6,ste if art!='sand' else 'putz',wand); b.fenster((0,.2,0),.8,.85,balk,an=True)
            for q in (-1,1): b.quad(*((lambda a:a if q>0 else [a[1],a[0],a[3],a[2]])([(q*.95,.92,.25),(q*.95,.92,-1.9),(0,1.95,-1.9),(0,1.95,.25)])),dachl,dachc,2,2)
    b.schornstein(r.choice([-1,1])*W*.2,-D*.22,y+H*.35,y+H+.9)
    if schild:
        with b.an((-w/2+.5 if tx else w/2-.5,3.0,masse[0][3]/2)):
            b.balken((0,.35,0),(0,.35,1.15),.07,.07,'metall','#4a4038',(0,1,0),0); b.kiste((0,-.12,.68),(.07,.72,.72),'holz','#8a6242',None,'vhlrou',.02)
            for s in (-1,1): SCHILD[schild](b,s)
    b.box_=[[0,0,w/2+.15,d/2+.15,y+H]]; return b.fertig(schief)
def _zeichen(teile):
    def f(b,s):
        for (dy,dz),(h,t),c,a in teile: b.kiste((s*.05,-.12+dy,.68+dz),(.04,h,t),'metall',c,rx(a),'vhlrou')
    return f
SCHILD={'kelch':_zeichen([((.06,0),(.22,.3),'#e8b75a',0),((-.12,0),(.16,.06),'#e8b75a',0),((-.21,0),(.05,.24),'#e8b75a',0)]),'stern':_zeichen([((0,0),(.42,.1),'#ffd873',.5*k) for k in range(0,6,2)]),'schluessel':_zeichen([((.12,0),(.18,.18),'#d8c9a8',.78),((-.08,0),(.36,.06),'#d8c9a8',0),((-.2,.07),(.06,.12),'#d8c9a8',0)]),'brezel':_zeichen([((.05,-.1),(.2,.08),'#d99a4e',.5),((.05,.1),(.2,.08),'#d99a4e',-.5),((-.08,0),(.08,.34),'#d99a4e',0)])}
LISTE=[
 dict(name='haus1',seed=2,art='fach',w=7.6,d=9.5,stock=2,wand='#fff0d6',balk='#4e3426',laden=None,schild='kelch',H=5.6),
 dict(name='haus2',seed=3,art='ziegel',w=8.2,d=11,stock=2,giebel='treppe',laden='#4f7f6d',H=6.2),
 dict(name='haus3',seed=5,art='sand',w=8.8,d=11,stock=2,giebel='schweif',dachl='schiefer',laden='#8d4540',H=6.4,schild='schluessel'),
 dict(name='haus4',seed=6,art='fach',w=6.4,d=9,stock=3,wand='#f4d9b8',balk='#6a4430',H=5.2,blumen='#f0c04a'),
 dict(name='haus5',seed=7,art='putz',w=7.4,d=10,stock=2,wand='#e9b9a0',giebel='schweif',laden='#5a6f8f',H=5.6),
 dict(name='haus6',seed=8,art='ziegel',w=7,d=10,stock=3,giebel='treppe',dachl='schiefer',laden='#c9b37a',H=5.2,schild='stern'),
 dict(name='haus7',seed=9,art='fach',w=9,d=10,stock=2,wand='#dfe6cf',balk='#543a2a',H=6.6,dachl='schiefer',schild='brezel',blumen='#b679d6'),
 dict(name='haus8',seed=12,art='putz',w=6.6,d=9,stock=2,wand='#c4d3dc',laden='#a8503c',H=5.0),
 dict(name='haus9',seed=14,art='ziegel',w=9.4,d=8.4,stock=1,laden='#54704a',H=5.6,wand='#fff0e4'),
 dict(name='haus10',seed=16,art='fach',w=8.4,d=8,stock=1,wand='#fbe7c0',balk='#59402f',H=5.8,blumen='#ef7f5a')]
