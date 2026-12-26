"""Die Wahrzeichen von Rheine, frei nachgebaut und ein wenig verzaubert."""
from bau import *
SAND='#fff4e2'
def strebe(b,x,z,a,h,t=1.0,w=.8,col=SAND):
    with b.an((x,0,z),ry(a)):
        b.kiste((0,h*.36,t*.75),(w,h*.72,t*1.5),'sandstein',col,None,'vlr',.02); b.quad((-w/2,h*.72,t*1.5),(w/2,h*.72,t*1.5),(w/2,h*.80,t*.7),(-w/2,h*.80,t*.7),'schiefer'); b.kiste((0,h*.84,t*.35),(w*.9,h*.26,t*.7),'sandstein',col,None,'vlr',.02); b.quad((-w/2,h*.965,t*.72),(w/2,h*.965,t*.72),(w/2,h*1.05,0),(-w/2,h*1.05,0),'schiefer')
        for s in (-1,1): b.quad(*((lambda q:q if s>0 else q[::-1])([(s*w/2,h*.72,t*1.5),(s*w/2,h*.72,t*.7),(s*w/2,h*.80,t*.7),(s*w/2,h*.721,t*1.5)])),'sandstein',col)
def mauer(b,w,h,b0,lage,col,y=0,nv=None):
    b.quad((-w/2,y,b0),(w/2,y,b0),(w/2,y+h,b0),(-w/2,y+h,b0),lage,col,max(1,int(w/1.6)),nv or max(1,int(h/1.6)),o=(0,0,0))
def helm(b,c,r,y0,y1,n,lage='schiefer',col='#ffffff',knick=True,dreh=0):
    pr=[(r*1.14,y0-.25),(r*.80,y0+(y1-y0)*.12),(r*.46,y0+(y1-y0)*.42),(r*.20,y0+(y1-y0)*.75),(.03,y1)] if knick else [(r*1.1,y0-.2),(.03,y1)]
    with b.an(c,ry(dreh)):
        for i in range(n):
            a,e=2*pi*i/n,2*pi*(i+1)/n
            for (r0,h0),(r1,h1) in zip(pr,pr[1:]): q=lambda r,y,t:(r*sin(t),y,r*cos(t)); b.quad(q(r0,h0,a),q(r0,h0,e),q(r1,h1,e),q(r1,h1,a),lage,col,3,max(2,int((h1-h0)/2)))
            for (r0,h0),(r1,h1) in zip(pr,pr[1:]): b.balken((r0*sin(a),h0,r0*cos(a)),(r1*sin(a),h1,r1*cos(a)),.16,.14,'schiefer','#c8d4ec',(sin(a),.2,cos(a)),0)
def knauf(b,c,s=1,hahn=True):
    x,y,z=c; b.dreh([(.0,-.1),(.08*s,0),(.06*s,.5*s),(.30*s,.8*s),(.0,1.15*s)],8,'metall','#ffd070',c); b.balken((x,y+1.1*s,z),(x,y+2.6*s,z),.07*s,.07*s,'metall','#ffd070',jit=0); b.balken((x-.45*s,y+2.0*s,z),(x+.45*s,y+2.0*s,z),.07*s,.07*s,'metall','#ffd070',jit=0)
    if hahn: b.kiste((x+.25*s,y+2.85*s,z),(.7*s,.34*s,.05),'metall','#ffd070'); b.kiste((x-.2*s,y+3.05*s,z),(.2*s,.6*s,.05),'metall','#ffd070',rz(.5))
def uhr(b,p,r,R=None):
    with b.an(p,R):
        n=20; b.scheibe([(r*cos(2*pi*i/n),r*sin(2*pi*i/n),.05) for i in range(n)],'metall','#26304f'); 
        for i in range(n): a,e=2*pi*i/n,2*pi*(i+1)/n; b.balken((r*cos(a),r*sin(a),.08),(r*cos(e),r*sin(e),.08),.16,.14,'metall','#ffcf70',jit=0)
        for i in range(12): a=2*pi*i/12; b.balken((r*.72*cos(a),r*.72*sin(a),.1),(r*.88*cos(a),r*.88*sin(a),.1),.08,.05,'metall','#ffdf90',jit=0)
        b.balken((0,0,.12),(r*.45,r*.2,.12),.10,.05,'metall','#ffdf90',jit=0); b.balken((0,0,.12),(-r*.15,r*.72,.12),.08,.05,'metall','#ffdf90',jit=0)
def quader(b,w,d,h,lage,col,y=0,seiten=4):
    for a,b0,ww in ((0,d/2,w),(pi,d/2,w),(pi/2,w/2,d),(-pi/2,w/2,d))[:seiten]:
        with b.an((0,0,0),ry(a)): mauer(b,ww,h,b0,lage,col,y)
def dionysius():
    """Stadtkirche St. Dionysius: spaetgotische Halle, das noerdliche Seitenschiff niedriger. Turm im Westen (-x), Chor im Osten."""
    b=Bau('dionysius',21); LW,B,H=30,17,12.5
    for s,h in ((1,H),(-1,H-2.6)):          # Seitenwaende, Norden (-z) niedriger
        with b.an((3,0,0),ry(0 if s>0 else pi)):
            mauer(b,LW,h,B/2,'sandstein',SAND)
            for i in range(5):
                x=-LW/2+LW*(i+.5)/5
                if s>0 and i==1: b.tuer((x,.35,B/2),2.0,4.0,'#6b3b2c','#fff0d8',stufen=3); b.fenster((x,6.0,B/2),1.9,4.6,'#fff0d8',bogen='spitz',glas='kirchenfenster',lage='sandstein',an=True)
                else: b.fenster((x,2.6,B/2),2.3,h-4.0,'#fff0d8',bogen='spitz',glas='kirchenfenster',lage='sandstein',an=True)
            for i in range(6): strebe(b,-LW/2+LW*i/5*.985+.2,B/2,0,h-.6)
            b.kiste((0,h,B/2),(LW+.6,.5,.7),'sandstein','#fff8ea',None,'vhlrou',.02); b.kiste((0,.5,B/2+.08),(LW+.2,1.1,.4),'sandstein','#e8dcc8',None,'vlro',.02)
    with b.an((3,0,0),ry(pi/2)): b.dach(B,LW+.4,H,11.5,'schiefer','#ffffff',.7,.3,1.02,.25,20,9)
    with b.an((3-LW/2-.02,0,0),ry(-pi/2)): mauer(b,B,H,0,'sandstein',SAND); b.block([(B/2,H),(B*.25,H+5.7),(0,H+11.2)],.5,'sandstein',SAND)
    with b.an((3+LW/2-.0,0,0),ry(pi/2)): mauer(b,B,H,0,'sandstein',SAND); b.block([(B/2,H),(B*.25,H+5.7),(0,H+11.2)],.5,'sandstein',SAND)
    with b.an((3+LW/2,0,0)):                # Chor, fuenf Seiten
        r=6.0; w=[-pi/2+pi*i/5 for i in range(6)]; pt=[(r*cos(a)*1.25,r*sin(a)) for a in w]
        for (x0,z0),(x1,z1) in zip(pt,pt[1:]):
            m=((x0+x1)/2,(z0+z1)/2); l=math.hypot(x1-x0,z1-z0); a=math.atan2(z0-z1,x0-x1) ; a=math.atan2((x1+x0)/2/1.5,(z0+z1)/2)
            nrm=np.array([-(z0-z1),0,(x0-x1)]); nrm/=np.linalg.norm(nrm); nrm=nrm if nrm[0]*m[0]+nrm[2]*m[1]>0 else -nrm; a=math.atan2(nrm[0],nrm[2])
            with b.an((m[0],0,m[1]),ry(a)): mauer(b,l+.05,H-.8,0,'sandstein',SAND); b.fenster((0,2.4,0),1.8,H-4.4,'#fff0d8',bogen='spitz',glas='kirchenfenster',lage='sandstein',an=True); b.kiste((0,H-.8,0),(l+.5,.45,.6),'sandstein','#fff8ea',None,'vlrou')
            b.scheibe([(x0*1.09,H-.75,z0*1.09),(0,H+8.2,0),(x1*1.09,H-.75,z1*1.09)][::-1] if np.cross([x0,0,z0],[x1,0,z1])[1]>0 else [(x0*1.09,H-.75,z0*1.09),(0,H+8.2,0),(x1*1.09,H-.75,z1*1.09)],'schiefer')
        for x,z in pt[1:-1]: strebe(b,x,z,math.atan2(x,z),H-1.2,.8,.7)
    with b.an((-16.5,0,0)):                 # Turm
        T,TH=9.0,31; y=0
        for i,(h,e) in enumerate(((11,0),(10,.25),(10,.5))):
            quader(b,T-e*2,T-e*2,h,'sandstein',SAND,y); b.kiste((0,y+h,0),(T-e*2+.5,.45,T-e*2+.5),'sandstein','#fff8ea',None,'vhlrou',.02)
            for a in range(4):
                with b.an((0,0,0),ry(a*pi/2)):
                    z=T/2-e
                    for s in (-1,1): b.kiste((s*(z-.45),y+h/2,z+.12),(1.1,h,.5),'sandstein','#f4e8d2',None,'vlr',.02)
                    if i==0 and a==3: b.tuer((0,.3,z),2.4,4.8,'#5a3428','#fff0d8',stufen=3); b.fenster((0,6.6,z),2.2,3.6,'#fff0d8',bogen='spitz',glas='kirchenfenster',lage='sandstein',an=True)
                    elif i==1: b.fenster((0,y+2,z),1.0,3.0,'#fff0d8',bogen='spitz',lage='sandstein',an=True)
                    elif i==2:
                        for s in (-1,1): b.fenster((s*1.45,y+1.0,z),1.5,4.6,'#fff0d8',bogen='spitz',lage='sandstein',an=True)
                        uhr(b,(0,y+7.7,z+.05),1.35)
            y+=h
        for a in range(4):                  # vier kleine Ecktuerme
            x,z=(T/2-.9)*(1 if a in(0,1) else -1),(T/2-.9)*(1 if a in(0,3) else -1); b.dreh([(.75,TH-.1),(.75,TH+2.2)],8,'sandstein',SAND,(x,0,z),True); helm(b,(x,0,z),.85,TH+2.2,TH+6.2,8,knick=False); knauf(b,(x,TH+6.1,z),.4,False)
        helm(b,(0,0,0),T*.66,TH+.1,TH+25,8,dreh=pi/8); knauf(b,(0,TH+24.8,0),1.0)
        b.extra['spitze']=[-16.5,TH+27,0]
    for x in (-4,8): b.lampe((x,2,B/2+2.5),'#ffc27a',.8,9)
    b.lampe((-23,2,0),'#ffc27a',.9,9)
    b.box_=[[3,0,LW/2+.8,B/2+1.6,H+8],[-16.5,0,5.2,5.2,50],[3+LW/2+3.6,0,4.2,5.6,H]]; return b.fertig(0,weite=5)
def basilika():
    """St.-Antonius-Basilika: neuromanisch, Rundbogen, hoher Turm. Front nach Westen (-x)."""
    b=Bau('basilika',22); L_,B,H=34,12,15; C='#f3e2c6'; F=lambda b,p,w,h,**k:b.fenster(p,w,h,'#fff2da',bogen='rund',glas='kirchenfenster',lage='sandstein',an=True,**k)
    for s in (0,pi):
        with b.an((4,0,0),ry(s)):
            mauer(b,L_,H,B/2,'sandstein',C); mauer(b,L_,7.2,B/2+4.5,'sandstein',C)
            for i in range(8): x=-L_/2+L_*(i+.5)/8; F(b,(x,10.6,B/2),1.25,2.9); F(b,(x,2.4,B/2+4.5),1.25,3.0); b.kiste((x+L_/16,3.6,B/2+4.6),(.7,7.2,.5),'sandstein','#fff0d8',None,'vlr',.02)
            for i in range(34): x=-L_/2+L_*(i+.5)/34; b.kiste((x,H-.75,B/2+.12),(.42,.5,.3),'sandstein','#fff0d8',None,'vlru')
            b.kiste((0,H-.2,B/2),(L_+.4,.45,.8),'sandstein','#fff8ea',None,'vlrou'); b.kiste((0,7.2,B/2+4.6),(L_+.4,.35,.6),'sandstein','#fff8ea',None,'vlrou'); b.quad((-L_/2,7.2,B/2+5.0),(L_/2,7.2,B/2+5.0),(L_/2,9.9,B/2),(-L_/2,9.9,B/2),'schiefer','#ffffff',20,4)
        for s2 in (-1,1):
            with b.an((4+s2*(L_/2),0,0),ry(s2*pi/2)): mauer(b,B+9,7.2,0,'sandstein',C)
    with b.an((4,0,0),ry(pi/2)): b.dach(B,L_+.3,H,6.5,'schiefer','#ffffff',.6,.2,1,.15,18,6)
    for s in (-1,1):
        with b.an((4+s*L_/2,0,0),ry(s*pi/2)): mauer(b,B,H,0,'sandstein',C); b.block([(B/2,H),(0,H+6.3)],.4,'sandstein',C)
    with b.an((12,0,0)):                    # Querschiff
        for s in (0,pi):
            with b.an((0,0,0),ry(s)):
                with b.an((0,0,15)): mauer(b,9,H,0,'sandstein',C); b.block([(4.5,H),(0,H+5)],.4,'sandstein',C); [F(b,(x,4,0),1.4,6.5) for x in (-2.4,0,2.4)]; F(b,(0,H+.6,0),1.3,2)
                for q in (-1,1):
                    with b.an((q*4.5,0,10.5),ry(q*pi/2)): mauer(b,9,H,0,'sandstein',C); F(b,(0,8,0),1.3,4)
        b.dach(9,30.4,H,5,'schiefer','#ffffff',.5,.2,1,.1,16,5)
    with b.an((4+L_/2,0,0)):                # Apsis
        b.dreh([(5.2,0),(5.2,5.5),(5.2,11)],12,'sandstein',C,(0,0,0),True,0,pi); b.dreh([(5.9,10.9),(3.0,13.6),(.05,14.8)],12,'schiefer','#ffffff',(0,0,0),False,0,pi)
        for i in range(5): a=pi*(i*2+1.5)/12 +pi/24*0; a=pi*(2*i+2.5)/12-pi/24*0; a=pi/12*(2*i+1.5); b.fenster((5.03*sin(a),4,5.03*cos(a)),1.2,4,'#fff2da',ry(a),bogen='rund',glas='kirchenfenster',lage='sandstein',an=True)
    with b.an((-17.5,0,0)):                 # grosser Turm
        T=10.5; y=0
        for i,h in enumerate((14,11,11,9)):
            e=i*.28; quader(b,T-2*e,T-2*e,h,'sandstein',C,y); b.kiste((0,y+h,0),(T-2*e+.7,.5,T-2*e+.7),'sandstein','#fff8ea',None,'vhlrou')
            for a in range(4):
                with b.an((0,0,0),ry(a*pi/2)):
                    z=T/2-e
                    for s in (-1,1): b.kiste((s*(z-.5),y+h/2,z+.1),(1.2,h,.4),'sandstein','#fff0d8',None,'vlr')
                    if i==0:
                        if a==3: b.tuer((0,.35,z),3.0,5.4,'#5a3428','#fff0d8',stufen=4); n=16; b.scheibe([(1.9*cos(2*pi*k/n),9.6+1.9*sin(2*pi*k/n),z+.06) for k in range(n)],'kirchenfenster',(1,1,1)); [b.balken((2.0*cos(2*pi*k/n),9.6+2.0*sin(2*pi*k/n),z+.12),(2.0*cos(2*pi*(k+1)/n),9.6+2.0*sin(2*pi*(k+1)/n),z+.12),.3,.3,'sandstein','#fff2da',jit=0) for k in range(n)]; [b.balken((0,9.6,z+.1),(1.9*cos(2*pi*k/8),9.6+1.9*sin(2*pi*k/8),z+.1),.12,.14,'sandstein','#fff2da',jit=0) for k in range(8)]
                    elif i==1: [b.fenster((x,y+2.5,z),1.0,4.5,'#fff2da',bogen='rund',lage='sandstein',an=True) for x in (-2,0,2)]
                    elif i==2: [b.fenster((x,y+1.6,z),1.3,6.4,'#fff2da',bogen='rund',lage='sandstein',an=True) for x in (-1.7,1.7)]
                    else: uhr(b,(0,y+4.4,z+.05),1.8)
                    if i==3: b.block([(z,y+h),(0,y+h+5.2)],.5,'sandstein',C) if False else None
            y+=h
        for a in range(4):
            with b.an((0,0,0),ry(a*pi/2)):
                with b.an((0,0,T/2-.84)): b.block([(3.9,y),(0,y+5.4)],.6,'sandstein',C); b.fenster((0,y+.7,0),1.0,2.4,'#fff2da',bogen='rund',lage='sandstein',an=True)
        for a in range(4): x,z=4.0*(1 if a in(0,1) else -1),4.0*(1 if a in(0,3) else -1); b.dreh([(.85,y-.2),(.85,y+3.4)],8,'sandstein',C,(x,0,z),True); helm(b,(x,0,z),1.0,y+3.4,y+8,8,knick=False); knauf(b,(x,y+7.9,z),.45,False)
        helm(b,(0,0,0),5.6,y,y+30,8,dreh=pi/8); knauf(b,(0,y+29.8,0),1.3); b.extra['spitze']=[-17.5,y+33,0]
        for s in (-1,1):                    # zwei runde Treppentuerme
            b.dreh([(2.0,0),(2.0,9),(2.0,18)],10,'sandstein',C,(1.5,0,s*7.2),True); helm(b,(1.5,0,s*7.2),2.3,18,25,10); knauf(b,(1.5,24.9,s*7.2),.6,False)
            for q in (5,10,14.5): b.fenster((1.5-1.55,q,s*7.2+s*1.12),.55,1.5,'#fff2da',ry(math.atan2(-1.55,s*1.12)),bogen='rund',lage='sandstein',an=True)
    for z in (-9,9,0): b.lampe((-24.5,2,z),'#ffc27a',.9,9)
    b.box_=[[4,0,L_/2+.4,B/2+4.9,H+4],[12,0,4.8,15.4,H+4],[-17.5,0,5.6,9.4,70],[4+L_/2+2.4,0,2.9,5,11]]; return b.fertig(0,weite=5,strahlen=16)
def fluegel(b,w,d,h,H,lage,col,dachl,dachc,fen,rahmen='#f4ead8',laden=None,kreuz=False,quad=True):
    quader(b,w,d,h,lage,col); 
    with b.an((0,0,0),ry(pi/2)): b.dach(d,w,h,H,dachl,dachc,.55,.35,.97,.12,int(w/1.4),6)
    for s in (-1,1):
        with b.an((s*w/2,0,0),ry(s*pi/2)): b.block([(d/2,h),(d/4,h+H*.5),(0,h+H-.1)],.15,lage,col); b.fenster((0,h+H*.18,0),.9,1.3,rahmen,lage='sandstein')
    if quad:
        for sx in (-1,1):
            for sz in (-1,1):
                for k in range(int(h/.62)): l=.75 if k%2 else .5; b.kiste((sx*(w/2-l/2+.05),.32+k*.62,sz*(d/2+.0)),(l,.56,.14),'sandstein','#fff4e2',None,'vhlr',.012); b.kiste((sx*(w/2),.32+k*.62,sz*(d/2-(1.25-l)/2+.05)),(.14,.56,1.25-l),'sandstein','#fff4e2',None,'vhlr',.012)
    b.kiste((0,.25,0),(w+.3,.6,d+.3),'sandstein','#d8cdbb',None,'vhlro',.02)
    for s in (0,pi):
        with b.an((0,0,0),ry(s)):
            n=int(w/2.7)
            for i in range(n):
                x=-w/2+w*(i+.5)/n
                for j in range(fen): b.fenster((x,1.2+j*3.1,d/2),1.1,1.7,rahmen,lage='sandstein',laden=laden)
def falkenhof():
    """Falkenhof: alter Herrenhof mit drei Fluegeln, offen nach Osten (+x), Treppenturm im Hof."""
    b=Bau('falkenhof',23); K='#fff1d8'
    with b.an((-10,0,0),ry(pi/2)): fluegel(b,30,9,7,6.6,'putz',K,'dachziegel','#ffffff',2,laden='#7e3a35')
    for s in (-1,1):
        with b.an((4,0,s*11.2)): fluegel(b,20,7.6,6.4 if s>0 else 5.6,5.4,'putz',K if s>0 else '#f3dcc0','dachziegel','#f4d8c8',2 if s>0 else 1,laden='#7e3a35')
    b.dreh([(2.2,0),(2.2,6),(2.2,12.2)],8,'sandstein',SAND,(-5.0,0,-6.0),True); helm(b,(-5,0,-6),2.5,12.2,19.5,8,'dachziegel'); knauf(b,(-5,19.3,-6),.7)
    for y,a in ((3,.9),(6,1.6),(9.4,.9),(9.4,2.4)): b.fenster((-5+2.05*sin(a),y,-6+2.05*cos(a)),.7,1.3,'#f4ead8',ry(pi/8+round((a-pi/8)/(pi/4))*pi/4),lage='sandstein',an=True)
    with b.an((-5.45,0,1),ry(pi/2)): b.tuer((0,.4,0),1.8,3.2,'#5d3a2c','#fff0d8',stufen=3); b.laterne((1.6,2.7,0)); b.laterne((-1.6,2.7,0))
    for s in (-1,1):                        # Hofmauer mit Tor
        b.kiste((14.2,1.3,s*5.2),(.7,2.6,4.6),'sandstein',SAND,None,'vhlro',.03); b.kiste((14.2,2.1,s*2.5),(1.2,4.2,1.2),'sandstein','#fff8ea',None,'vhlro',.03); b.dreh([(.75,0),(.9,.25),(.1,1.0)],4,'schiefer','#ffffff',(14.2,4.2,s*2.5)); b.busch((14.2,5.5,s*2.5),.4,'#ffd070','metall',8)
        b.laterne((14.85,2.6,s*2.5),ry(pi/2))
    for q in ((-10,-9.0),(-10,8)): b.schornstein(q[0]+1.6,q[1],10,14.6,.9)
    b.dreh([(1.5,0),(1.5,.9),(1.25,.95),(1.2,.5)],12,'sandstein',SAND,(4,0,1)); b.balken((2.6,.8,1),(2.6,3.1,1),.16,.16); b.balken((5.4,.8,1),(5.4,3.1,1),.16,.16); b.balken((2.4,3.0,1),(5.6,3.0,1),.16,.16); b.lampe((4,1.2,1),'#6fd8ff',1,6)
    b.box_=[[-10,0,4.7,15.2,13],[4,-11.2,10.2,4,12],[4,11.2,10.2,4,12],[-5,-6,2.3,2.3,20],[14.2,-5.2,.5,2.6,3],[14.2,5.2,.5,2.6,3],[4,1,1.5,1.5,1]]; return b.fertig(.25,weite=4,strahlen=16)
def bentlage():
    """Kloster Bentlage: lange Fluegel aus Backstein mit Sandstein, Treppengiebel."""
    b=Bau('bentlage',24); Z='#ffe6d8'
    with b.an((0,0,-13)): fluegel(b,44,9.5,8,7,'ziegel',Z,'dachziegel','#e8c8bc',2)
    with b.an((-17.2,0,5),ry(pi/2)): fluegel(b,27,9.5,8,7,'ziegel',Z,'dachziegel','#ffffff',2)
    with b.an((17.5,0,1),ry(pi/2)): fluegel(b,18,8.6,7,6,'ziegel','#f4d2c0','dachziegel','#e8c8bc',2)
    for x,z,w,h,H in ((-17.2,18.55,9.5,8,7),(17.5,10.05,8.6,7,6)):
        with b.an((x,0,z)):
            p=[]; n=6
            for k in range(n): q=(w/2+.15)*(1-k/n); p+=[(q,h+H*k/n if k else h-.6),(q,h+H*(k+1)/n+.3)]
            p.append((0,p[-1][1])); b.block(p,.45,'ziegel',Z,('sandstein','#fff6e4'))
            for y in (2.9,6.2): b.kiste((0,y,.03),(w,.22,.14),'sandstein','#fff6e4',None,'vlrou')
            for xx in (-2.6,0,2.6): b.fenster((xx,4.0,.02),1.1,1.7,'#f4ead8',lage='sandstein',an=True)
            b.fenster((0,h+.7,.02),1.2,1.9,'#f4ead8',lage='sandstein',an=True); b.fenster((0,h+3.9,.02),.7,1.1,'#f4ead8',lage='sandstein',an=True)
    with b.an((-3,0,-8.2)): b.tuer((0,.35,0),2,3.6,'#4d5f4a','#fff0d8',stufen=3); b.laterne((1.8,2.8,0)); b.laterne((-1.8,2.8,0)); b.uhr=None
    b.dreh([(1.3,0),(1.3,3)],8,'schiefer','#c8d4ec',(-3,14.5,-13),True); helm(b,(-3,0,-13),1.6,17.5,23,8); knauf(b,(-3,22.8,-13),.6)
    for q in ((-12,-13),(9,-13),(-17,3)): b.schornstein(q[0]+1.2,q[1],11,16.4,1)
    b.box_=[[0,-13,22.4,5.1,15],[-17.2,5,5.1,13.8,15],[17.5,1,4.7,9.3,13]]; return b.fertig(.2,weite=4,strahlen=16)
def gradierwerk():
    """Gradierwerk der Saline Gottesgabe: Holzgeruest voller Schwarzdorn, Salzwasser rieselt herab."""
    b=Bau('gradierwerk',25); W=46; H=8.5; r=b.r; hc='#7a5e48'
    for s in (1,-1):
        with b.an((0,0,0),ry(0 if s>0 else pi)):
            b.netz(lambda u,v:np.array([(u-.5)*W,.9+v*(H-1),2.2-.9*v+.13*sin(u*70+v*9)+.12*sin(v*20+u*31)]),60,8,'reisig',lambda u,v:mul_('#ffffff',.75+.25*v))
            for i in range(17): x=(-.5+i/16)*W; b.balken((x,0,2.75),(x,H,1.45),.26,.26,'holz',hc); b.balken((x,.2,4.3),(x,H*.6,2.05),.2,.2,'holz',hc) if i%2==0 else None
            for y in (1.0,3.4,5.9,8.2): z=2.6-.15*y+.12; b.balken((-W/2,y,z),(W/2,y,z),.2,.16,'holz',hc,(0,1,0))
            for i in range(0,16,2): x=(-.5+i/16)*W; b.balken((x,1,2.72),(x+W/16,3.4,2.4),.15,.1,'holz',hc)
            b.kiste((0,H+1.0,1.75),(W+.6,.1,.1),'holz',hc)
            for i in range(24): b.kiste(((-.5+(i+.5)/24)*W,H+.6,1.75),(.1,.9,.1),'holz',hc,None,'vhlr')
            b.kiste((0,.42,3.3),(W+.8,.14,1.3),'holz','#6a5444',None,'vlrou'); b.kiste((0,.55,3.95),(W+.8,.55,.12),'holz','#6a5444',None,'vhlro')
    b.kiste((0,H+.12,0),(W+.8,.16,3.9),'holz','#8a6c52',None,'vhlrou'); b.kiste((0,H+.45,0),(W-2,.4,.7),'holz','#6a5444',None,'vhlro')
    for s in (-1,1):
        with b.an((s*(W/2+.0),0,0),ry(s*pi/2)): b.quad((-2.3,.8,0),(2.3,.8,0),(1.3,H,0),(-1.3,H,0),'reisig','#d8c8b8',3,6); b.balken((-2.6,0,.1),(1.2,H,.1),.22,.2,'holz',hc); b.balken((2.6,0,.1),(-1.2,H,.1),.22,.2,'holz',hc)
    with b.an((W/2+3.6,0,0)):               # Treppenhaus
        for x in (-2,2):
            for z in (-2,2): b.balken((x,0,z),(x,H+3,z),.3,.3,'holz',hc)
        for y in (3.2,6.3,H+.1): b.kiste((0,y,0),(4.6,.18,4.6),'holz','#8a6c52',None,'vhlrou')
        helm(b,(0,0,0),3.4,H+3,H+6.4,4,'dachziegel',knick=False,dreh=pi/4); b.laterne((0,H+1.7,2.1))
    for x in (-18,-9,0,9,18): b.lampe((x,1.6,4.4),'#7fe0d8',.8,6); b.lampe((x,1.6,-4.4),'#7fe0d8',.8,6)
    b.box_=[[0,0,W/2+.6,4.1,H],[W/2+3.6,0,2.4,2.4,H+5]]; return b.fertig(0,weite=3)
def mul_(c,k): return np.clip(hx(c)*k,0,1)
def muehle():
    """Emsmuehle: hohes Backsteinhaus am Wehr. Das Rad (eigenes Netz) sitzt bei x=-w/2."""
    b=Bau('muehle',26); w,d,h=11,13,10.5
    quader(b,w,d,h,'ziegel','#ffeadd'); quader(b,w+.5,d+.5,3.2,'sandstein','#e6d8c0',-2.2)
    b.dach(w,d,h,7,'dachziegel','#ffffff',.6,.4,.96,.2,12,7)
    for a in (0,pi):
        with b.an((0,0,0),ry(a)):
            with b.an((0,0,d/2)): b.block([(w/2,h),(w/4,h+3.5),(0,h+6.9)],.2,'holz','#a5744f')
            for j in range(3):
                for x in (-3.2,0,3.2):
                    if j==0 and x==0: b.tuer((0,1.0,d/2),1.9,2.9,'#7a4a30','#f2e8d6',stufen=1); continue
                    b.fenster((x,1.6+j*3.1,d/2),1.15,1.7,'#f4ead8',lage='sandstein')
            b.fenster((0,h+1.4,d/2),1.2,1.7,'#5a4030',an=True); b.balken((0,h+5.6,d/2-.5),(0,h+5.6,d/2+2),.25,.25); b.balken((0,h+5.6,d/2+1.7),(0,h+3.4,d/2+1.7),.05,.05,'metall','#5a5048')
    for s in (-1,1):
        with b.an((0,0,0),ry(s*pi/2)): 
            for j in range(3):
                for x in (-4,0,4): b.fenster((x,1.6+j*3.1,w/2),1.1,1.6,'#f4ead8',lage='sandstein')
    b.schornstein(2.4,-2,h+2.5,h+9,1.1); b.laterne((1.7,3.4,d/2)); b.box_=[[0,0,w/2+.2,d/2+.2,h+7]]; return b.fertig(.35,weite=4,strahlen=16)
def rad():
    b=Bau('muehlrad',27); R=3.6
    for z in (-.9,.9):
        for i in range(16): a,e=2*pi*i/16,2*pi*(i+1)/16; b.balken((R*cos(a),R*sin(a),z),(R*cos(e),R*sin(e),z),.42,.14,'holz','#6e503c')
        for i in range(8): a=2*pi*i/8; b.balken((0,0,z),(R*cos(a),R*sin(a),z),.2,.12,'holz','#7a5a44')
    for i in range(16): a=2*pi*i/16; b.kiste((R*.98*cos(a),R*.98*sin(a),0),(.9,.08,1.9),'holz','#7a6248',rz(a))
    b.dreh([(.0,-1.6),(.35,-1.6),(.35,1.6),(.0,1.6)],8,'holz','#5a4232') ; P=b.P[-1].copy(); N=b.N[-1].copy(); b.P[-1]=np.c_[P[:,0],P[:,2],-P[:,1]]; b.N[-1]=np.c_[N[:,0],N[:,2],-N[:,1]]
    return b.fertig(0,boden=False)
BR=dict(l=52,w=6.4,steig=2.6)
def deck(x): return BR['steig']*(1-(x/(BR['l']/2))**2)
def bruecke():
    """Nepomukbruecke: Steinbruecke mit vier Boegen, Laternen und dem heiligen Nepomuk. Laeuft entlang x."""
    b=Bau('bruecke',28); l,w=BR['l'],BR['w']; n=4; br=l*.84/n
    def bogen(x):
        t=(x+l*.42)/br
        if t<0 or t>n: return -5.5
        q=(t%1-.5)*2; q/=.80; return -5.5 if abs(q)>1 else -2.6+3.6*math.sqrt(1-q*q)+.25*deck(x)
    X=np.linspace(-l/2,l/2,121)
    for s in (0,1):
        for x0,x1 in zip(X,X[1:]):
            y0,y1=bogen(x0),bogen(x1); q=[(x0,y0,w/2),(x1,y1,w/2),(x1,deck(x1)+.9,w/2),(x0,deck(x0)+.9,w/2)]
            if s: q=[(-x,y,-z) for x,y,z in q]
            b.quad(*q,'sandstein',SAND,1,4,o=(0,0,0))
    for x0,x1 in zip(X,X[1:]):
        y0,y1=bogen(x0),bogen(x1); b.quad((x0,y0,-w/2),(x1,y1,-w/2),(x1,y1,w/2),(x0,y0,w/2),'sandstein','#c8bca8',1,4)
        
    m=40; X2=np.linspace(-l/2,l/2,m+1)
    for x0,x1 in zip(X2,X2[1:]):
        b.quad((x0,deck(x0),w/2-.45),(x1,deck(x1),w/2-.45),(x1,deck(x1),-w/2+.45),(x0,deck(x0),-w/2+.45),'pflaster','#ffffff',1,4,o=(0,0,0))
        for s in (-1,1):
            b.quad(*((lambda q:q if s<0 else [q[1],q[0],q[3],q[2]])([(x0,deck(x0),s*(w/2-.45)),(x1,deck(x1),s*(w/2-.45)),(x1,deck(x1)+.9,s*(w/2-.45)),(x0,deck(x0)+.9,s*(w/2-.45))])),'sandstein','#e8dcc4')
            c=((x0+x1)/2,(deck(x0)+deck(x1))/2+.97,s*(w/2-.22)); b.kiste(c,((x1-x0)*1.02,.18,.66),'sandstein','#fff6e4',rz(math.atan2(deck(x1)-deck(x0),x1-x0)),'vhlrou',.012)
    for i in range(n+1):
        x=-l*.42+br*i
        for s in (-1,1): b.dreh([(1.35,-5.5),(1.35,-1.0),(.1,.4)],6,'sandstein','#e8dcc4',(x,0,s*w/2),True); 
        if i in (0,1,3,4):
            for s in (-1,1): b.kiste((x,deck(x)+1.25,s*(w/2-.22)),(.8,.75,.8),'sandstein','#fff6e4',None,'vhlro',.02); laternenpfahl(b,(x,deck(x)+1.6,s*(w/2-.22)),1.7)
    x=0; z=-(w/2-.1)                        # Nepomuk
    b.kiste((x,deck(x)+1.3,z),(1.5,1.4,1.3),'sandstein','#fff6e4',None,'vhlro',.02); y=deck(x)+2.0
    b.dreh([(.48,0),(.40,.5),(.30,1.2),(.36,1.55),(.12,1.75),(.10,1.8)],10,'sandstein','#e4dac6',(x,y,z)); b.busch((x,y+1.98,z),.2,'#efe4d0','sandstein',9); b.kiste((x,y+2.2,z),(.36,.14,.36),'sandstein','#d8ccb4',ry(.4),'vhlro'); b.balken((x-.45,y+.7,z+.3),(x+.25,y+1.75,z+.3),.07,.07,'metall','#ffd070'); b.balken((x-.12,y+1.35,z+.3),(x+.24,y+1.2,z+.3),.07,.07,'metall','#ffd070')
    for i in range(5): a=2*pi*i/5; b.busch((x+.48*cos(a),y+2.35+.1*sin(a*2),z+.48*sin(a)),.07,'#fff0a0','metall',5)
    b.lampe((x,y,z+1),'#ffe08a',1,5); return b.fertig(0,weite=3,boden=False)
def laternenpfahl(b,p,h=3.4,col='#ffb35c'):
    with b.an(p):
        b.dreh([(.17,0),(.13,.25),(.065,.4),(.05,h-.5),(.09,h-.42)],7,'metall','#4d4540'); b.dreh([(.10,h-.42),(.19,h-.36),(.25,h+.14),(.0,h+.15)],6,'fenster','#ffffff'); b.dreh([(.32,h+.13),(.12,h+.38),(.03,h+.44),(.05,h+.56),(.0,h+.6)],6,'metall','#4d4540')
        for i in range(6): a=2*pi*(i+.0)/6; b.balken((.20*sin(a),h-.4,.20*cos(a)),(.27*sin(a),h+.14,.27*cos(a)),.03,.03,'metall','#4d4540',(sin(a),0,cos(a)),0)
        b.lampe((0,.5,0),col,1,8)
def laterne_():
    b=Bau('laterne',31); laternenpfahl(b,(0,0,0),3.3); b.box_=[[0,0,.2,.2,3.5]]; return b.fertig(.12)
def brunnen():
    """Marktbrunnen mit schwebendem Stern (der Stern kommt im Spiel dazu)"""
    b=Bau('brunnen',32); 
    for r_,y in ((3.6,.18),(3.2,.36)): b.dreh([(r_,0),(r_,y),(0.1,y)],8,'sandstein','#e6dac4',(0,0,0),True)
    b.dreh([(2.6,.3),(2.75,1.15),(2.95,1.2),(2.95,1.36),(2.45,1.36),(2.4,.75)],8,'sandstein',SAND,(0,0,0),True); b.dreh([(.55,.3),(.42,.9),(.34,2.0),(.5,2.15),(1.15,2.45),(1.2,2.6),(.95,2.6),(.3,2.45),(.2,3.0),(.32,3.2),(.05,3.35)],10,'sandstein',SAND)
    for i in range(4): a=pi/4+i*pi/2; b.busch((.42*sin(a),1.55,.42*cos(a)),.2,'#d8b070','metall',7); b.dreh([(.06,0),(.09,.18)],6,'metall','#d8b070',(.62*sin(a),1.48,.62*cos(a)))
    b.lampe((0,1.6,0),'#7fdcff',1.3,9); b.box_=[[0,0,2.8,2.8,1.5]]; return b.fertig(0)
def portal():
    """Steinkreis mit Tor: von hier geht es spaeter in die naechste Stadt"""
    b=Bau('portal',33); r=b.r; R=4.2; n=17
    for i in range(n):
        a=-.32+(pi+.64)*i/(n-1); c=(R*cos(a),2.9+R*sin(a),0); b.kiste(c,(1.15+r.uniform(-.12,.12),.98,1.3+r.uniform(-.15,.15)),'fels','#e8e4f0',rz(a),'vhlrou',.07)
        if i%2: 
            for z in (-.72,.72): b.kiste((c[0],c[1],z),(.38,.09,.06),'kirchenfenster',(1,1,1),rz(a+.7)); b.kiste((c[0],c[1],z),(.09,.34,.06),'kirchenfenster',(1,1,1),rz(a-.3))
    for y,rr in ((.2,6.2),(.42,5.2)): b.dreh([(rr,0),(rr,y),(.1,y)],10,'fels','#d8d4e0',(0,0,0),True)
    for i in range(7):
        a=.3+2*pi*i/7; 
        if abs(math.sin(a))<.25: continue
        h=r.uniform(2.2,3.8); b.kiste((9.2*cos(a),h/2-.1,9.2*sin(a)),(1.2,h,.8),'fels','#d8d4e0',ry(-a)@rz(r.uniform(-.08,.08)),'vhlro',.14)
    b.lampe((0,2,2),'#a98bff',1.6,11); b.lampe((0,2,-2),'#a98bff',1.6,11); b.box_=[[4.6,0,.8,.8,6],[-4.6,0,.8,.8,6]]; return b.fertig(0,weite=3)
def insel(nr,R,seed,was):
    """schwebende Insel, Oberkante bei y=0"""
    b=Bau(f'insel{nr}',seed); r=b.r; ph=[r.uniform(0,6.28) for _ in range(6)]
    rand=lambda a:R*(1+.13*sin(3*a+ph[0])+.08*sin(5*a+ph[1])+.05*sin(9*a+ph[2]))
    b.netz(lambda u,v:np.array([rand(2*pi*u)*v**.9*sin(2*pi*u),(.8*(1-v)**1.0+.35*sin(v*5+ph[3])*(1-v)-.25*v**6)*R*.12,rand(2*pi*u)*v**.9*cos(2*pi*u)])[[0,1,2]],36,8,'gras','#ffffff',True,False)
    def un(u,v): a=2*pi*u; k=(1-v)**.62; zack=1+.22*sin(7*a+v*7+ph[4])*v+.12*sin(13*a+v*11); return np.array([rand(a)*k*zack*sin(a),-.03*R-R*1.35*v**1.25*(1+.12*sin(4*a+ph[5])),rand(a)*k*zack*cos(a)])
    b.netz(un,36,12,'fels',lambda u,v:mul_('#efe6ff',1-.35*v),True,True)
    for i in range(int(R*1.2)): a=r.uniform(0,6.28); l=r.uniform(.12,.4)*R; q=np.array([rand(a)*.97*sin(a),-.02*R,rand(a)*.97*cos(a)]); b.rohr([q,q+[.03*R*sin(a),-l*.5,.03*R*cos(a)],q+[0,-l,0]],lambda t:.09*(1-t)+.02,4,'blattwerk','#ffffff',4)
    for i in range(5): a=r.uniform(0,6.28); h=r.uniform(.12,.3)*R; q=np.array([.4*R*sin(a),-R*.72,.4*R*cos(a)]); b.dreh([(.0,-h),(h*.28,-h*.3),(h*.2,.4*h),(0,.6*h)],5,'kirchenfenster',(1,1,1),q)
    if was=='turm':
        b.dreh([(2.6,-.5),(2.3,4),(2.4,8.4)],10,'sandstein',SAND,(0,.6,0),True); b.dreh([(2.8,8.3),(2.9,8.9),(2.3,8.9)],10,'sandstein','#fff8ea',(0,.6,0),True); helm(b,(0,.6,0),3.2,8.9,17,10,'dachziegel','#d8b8ff'); knauf(b,(0,17.4,0),.9)
        for y,a in ((1,.314),(3.4,1.57),(5.8,.314),(5.8,2.83),(3.4,4.08),(6,5.34)): b.fenster((2.3*sin(a),.6+y,2.3*cos(a)),.9,1.5,'#fff0d8',ry(a),bogen='rund',lage='sandstein',an=True)
    b.lampe((0,2,0),'#ffb35c',.0,1); return b.fertig(0,boden=False,weite=4)
def wehr(l=36):
    b=Bau('wehr',34); r=b.r
    for i in range(30): x=(-.5+(i+.5)/30)*l; b.kiste((x,-.15+r.uniform(-.06,.05),0),(l/30*1.02,1.5,1.7),'fels','#d8d8e0',None,'vhlro',.08); b.kiste((x+r.uniform(-.2,.2),-1.3+r.uniform(-.2,.1),1.6+r.uniform(-.3,.3)),(1.1,1.0,1.1),'fels','#b8bac8',ry(r.random()),'vhlro',.14)
    for i in range(10): x=(-.5+(i+.5)/10)*l; b.balken((x,-1.5,-.95),(x,1.15+r.uniform(-.1,.1),-.95),.28,.28,'holz','#6a5444')
    return b.fertig(0,boden=False)
# ---- Kleinteile
def stand(nr,seed,c1):
    b=Bau(f'stand{nr}',seed); r=b.r
    for x in (-1.5,1.5):
        for z in (-1,1): b.balken((x,0,z),(x,2.5 if z<0 else 2.15,z),.1,.1)
    b.netz(lambda u,v:np.array([(u-.5)*3.7,2.75-.62*v-.13*sin(pi*u)*1-.07*abs(sin(u*pi*5))*v,-1.15+2.6*v]),20,5,'stoff',c1,flip=True); b.netz(lambda u,v:np.array([(u-.5)*3.7,2.75-.62*v-.13*sin(pi*u)-.03-.07*abs(sin(u*pi*5))*v,-1.15+2.6*v]),12,3,'stoff',c1)
    b.kiste((0,.88,.55),(3.1,.1,1.0),'holz','#9a7656',None,'vhlrou',.015); b.kiste((0,.42,.95),(3.0,.8,.06),'tuer','#b98a60',None,'vhlr',.01)
    W=[('#e05a48','#e9a23b','#8fb64a'),('#8a6fd8','#58c0c8','#e67fb0'),('#d8a060','#c07a48','#e8c890')][nr-1]
    for i in range(3):
        x=-1+i; b.kiste((x,1.02,.55),(.8,.2,.8),'holz','#7a5a40',None,'vhlr',.02)
        for k in range(8): b.busch((x+r.uniform(-.28,.28),1.10+.1*(k>5),.55+r.uniform(-.28,.28)),r.uniform(.10,.14),W[i],n=6)
    b.laterne((1.5,2.0,.95)); b.box_=[[0,0,1.6,1.1,2.4]]; return b.fertig(.1)
def fass():
    b=Bau('fass',41); b.dreh([(.0,.0),(.30,.0),(.38,.45),(.31,.9),(.27,.9),(.27,.86),(.0,.86)],12,'holz','#a8805c')
    for y,r_ in ((.18,.355),(.70,.36)): b.dreh([(r_,y-.04),(r_+.012,y),(r_,y+.04)],12,'metall','#5a5048')
    b.box_=[[0,0,.35,.35,.9]]; return b.fertig(0)
def kisten():
    b=Bau('kisten',42)
    for p,s,a in (((0,.35,0),.7,.1),((.85,.3,.15),.6,.5),((.1,.98,.05),.55,-.4)):
        with b.an(p,ry(a)):
            b.kiste((0,0,0),(s,s,s),'tuer','#c49a70',None,'vhlrou',.01)
            for q in range(4):
                with b.an((0,0,0),ry(q*pi/2)): b.kiste((0,s*.44,s/2),(s+.06,.09,.06),'holz','#8a6446'); b.kiste((0,-s*.44,s/2),(s+.06,.09,.06),'holz','#8a6446')
    b.box_=[[.4,.05,.85,.45,1.2]]; return b.fertig(0)
def bank():
    b=Bau('bank',43)
    for z in (-.18,.02,.22): b.kiste((0,.48,z),(1.9,.07,.17),'holz','#9a7050',None,'vhlrou',.012,0)
    for y in (.72,.94): b.kiste((0,y,-.32-.1*(y-.7)),(1.9,.16,.06),'holz','#9a7050',None,'vhlrou',.012,0)
    for x in (-.75,.75): b.kiste((x,.23,0),(.16,.46,.5),'sandstein','#d8ccb8'); b.balken((x,.4,-.26),(x,1.06,-.38),.08,.06,'metall','#4a4038')
    b.box_=[[0,0,1,.4,1]]; return b.fertig(.05)
def pilz(nr,seed,cap):
    """Leuchtpilze"""
    b=Bau(f'pilz{nr}',seed); r=b.r
    for i in range(5): 
        a=r.uniform(0,6.28); d=0 if i==0 else r.uniform(.35,.9); s=1 if i==0 else r.uniform(.3,.65); c=(d*sin(a),0,d*cos(a)); b.rohr([c,(c[0]+.05*s,.5*s,c[2]),(c[0]+.12*s,1.0*s,c[2]+.05*s)],lambda t:(.13-.05*t)*s,7,'putz','#e8e2ff'); t=(c[0]+.12*s,.93*s,c[2]+.05*s); b.dreh([(.62*s,-.06*s),(.55*s,.18*s),(.32*s,.42*s),(.0,.52*s)],12,'stoff',cap,t); b.dreh([(.0,.10*s),(.35*s,.02*s),(.61*s,-.06*s)],12,'fenster','#ffffff',t)
    b.lampe((0,.5,0),cap,1,4); return b.fertig(0)
def fels_(nr,seed):
    b=Bau(f'fels{nr}',seed); r=b.r; ph=[(np.array([r.gauss(0,1) for _ in range(3)]),r.uniform(.6,.95)) for _ in range(14)]
    def f(u,v):
        d=np.array([sin(pi*v)*sin(2*pi*u),-cos(pi*v),sin(pi*v)*cos(2*pi*u)]); k=1.
        for a,h in ph:
            x=d@a/np.linalg.norm(a)
            if x>0: k=min(k,h/x)
        return d*k*[1.2,.85,1.]+[0,.25,0]
    b.netz(f,16,10,'fels','#ffffff',True); b.box_=[[0,0,.9,.8,.9]]; return b.fertig(0)
def wegweiser():
    b=Bau('wegweiser',44); b.balken((0,0,0),(0,3,0),.17,.17)
    for y,a,s in ((2.6,.2,1),(2.15,-1.2,-1),(1.7,2.2,1)):
        with b.an((0,y,0),ry(a)): b.kiste((s*.62,0,.1),(1.3,.32,.06),'holz','#a87c56',rz(.05*s),'vhlrou',.02); b.kiste((s*1.32,0,.1),(.23,.23,.055),'holz','#a87c56',rz(pi/4),'vhlrou',.01)
    b.laterne((0,2.7,.05)); b.box_=[[0,0,.2,.2,3]]; return b.fertig(.15)
def zaun():
    b=Bau('zaun',45)
    for x in (-1.5,0,1.5): b.balken((x,0,0),(x,1.1+b.r.uniform(-.08,.08),0),.13,.13,'holz','#8a6a50')
    for y in (.45,.85): b.balken((-1.6,y,.08),(1.6,y+b.r.uniform(-.06,.06),.08),.11,.06,'holz','#94735a')
    return b.fertig(.05)
def leuchtstein():
    """grosser Leuchtstein: Sockel; der Kristall ist ein eigenes Netz"""
    b=Bau('steinsockel',46); 
    for r_,y in ((1.5,.22),(1.15,.45)): b.dreh([(r_,0),(r_,y),(.05,y)],8,'fels','#e4e0ee',(0,0,0),True)
    for i in range(6): a=2*pi*i/6; b.kiste((1.0*sin(a),.75,1.0*cos(a)),(.26,.9,.2),'fels','#e4e0ee',ry(a)@rx(.32),'vhlro',.03)
    b.box_=[[0,0,1.2,1.2,1]]; return b.fertig(0)
def kristall():
    b=Bau('kristall',47); r=b.r
    for i in range(6):
        s=1 if i==0 else r.uniform(.35,.6); a=r.uniform(0,6.28)
        with b.an((0 if i==0 else .28*sin(a),0,0 if i==0 else .28*cos(a)),rz(0 if i==0 else r.uniform(-.5,.5))@rx(0 if i==0 else r.uniform(-.5,.5))): b.dreh([(.0,-.1),(.26*s,.35*s),(.30*s,1.1*s),(.0,1.75*s)],6,'putz','#ffffff',(0,0,0),True)
    return b.fertig(0,boden=False,ao=False)
ORTE=[dionysius,basilika,falkenhof,bentlage,gradierwerk,muehle,rad,bruecke,laterne_,brunnen,portal,lambda:insel(1,16,51,'turm'),lambda:insel(2,10,52,''),lambda:insel(3,6,53,''),wehr,lambda:stand(1,61,'#e8604c'),lambda:stand(2,62,'#6a86d8'),lambda:stand(3,63,'#e0a94a'),fass,kisten,bank,lambda:pilz(1,64,'#58d8e8'),lambda:pilz(2,65,'#b08cff'),lambda:fels_(1,66),lambda:fels_(2,67),wegweiser,zaun,leuchtstein,kristall]
