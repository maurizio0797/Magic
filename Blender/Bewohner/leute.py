"""Die Bewohner von Rheine. Jede Funktion baut eine Figur, keine davon ist ein Zauberer."""
from koerper import *
GOLD='#cf9d44'; EISEN='#5a5e66'; HOLZ='#7a5230'
def neu(name,skin,rot,**k):
    stoffe(); c=C(); c.name=name; masse(c,**k); c.skin=skin; c.rot=rot; c.nagel=mix(skin,'#f6dccb',.55); c.kn=.1; return c
def haltung(c,**a):
    for s in 'LR':
        q=a.get(s) or {}
        if 'p' in q: arm_griff(c,s,**q)
        else: arm_haengt(c,s,**q)
def haende(c):
    for s in 'LR': (hand_griff if s in c.vb else hand_offen)(c,s)
def beine(c,col,**k):
    for s in (1,-1): stiefel(c,s,col,**k)
def knopfreihe(c,f,z0,z1,n,col=GOLD,r=.008,th=0,o=.012):
    W(w_rumpf(c)); B=Bt()
    for i in range(n): p=f(th,z0+(z1-z0)*i/max(1,n-1),o); B.ell(p,(r,r*.5,r),col,8)
    B.out('messing')
def umhang(c,col,innen,L,breit=.9,seed=1,z0=None,mat='cloth',spange=GOLD,vorn=.55):
    """Umhang ueber den Schultern, haengt hinten"""
    z0=z0 or c.sz+.035; F=c.F; J=c.J
    def w(v):
        z=v[2]; a=ss(J['spine'],J['chest'],z); h=ss(J['hip'],J['spine'],z); k=.35*ss(c.sh*.8,c.sh*1.3,abs(v[0]))*ss(c.sz-.2,c.sz,z); d={'chest':a*(1-k),'spine':(1-a)*h,'hips':(1-a)*(1-h)*.75,'thigh.L':(1-a)*(1-h)*.125,'thigh.R':(1-a)*(1-h)*.125}; d['upper_arm.'+('L' if v[0]>0 else 'R')]=a*k; return d
    W(w)
    def f(u,v):
        th=pi+(2*u-1)*(pi-vorn-(.95)*ss(.12,.5,v)); z=z0-L*v; zz=max(z,c.tz); p=A(F(th,zz,.028)); k=ss(0,1,v); r=U((sin(th),-cos(th),0)); fo=.045*k*sin(9*th+seed)+.02*k*sin(17*th+2*seed+4*v); return tuple(p*V(1+breit*.30*k,1,0)+V(0,.10*k+.03*sin(pi*v),z)+r*(fo+.02))
    grid(f,56,24,mat,lambda u,v:mul(col,(.78+.3*(.5+.5*sin(9*(pi+(2*u-1)*(pi-vorn))+seed)))*(1-.25*v)),solid=.010)
    if spange:
        W('chest'); a,b=A(f(0,.02)),A(f(1,.02)); m=(a+b)/2+V(0,-.02,-.012); rohr([a,m,b],.006,'messing',spange,6,12)
        for p in (a,b): ell(tuple(p+V(0,-.008,0)),(.017,.008,.017),'messing',spange,12)
    return f
def schulter(c):
    wl,wr,wc=w_arm(c,'L'),w_arm(c,'R'),w_rumpf(c)
    def f(v):
        k=ss(c.sh*.62,c.sh*1.0,abs(v[0])) if v[2]>c.sz-.75*c.ua else ss(c.sh*.82,c.sh*.98,abs(v[0])); a=(wl if v[0]>0 else wr)(v) if callable(wl) else {}; b=wc(v); return {n:a.get(n,0)*k+b.get(n,0)*(1-k) for n in {*a,*b}}
    return f
def apfel(B,p,r,col,sd=0): B.ell(p,(r,r,r*.92),lambda d:mix(col,'#d8b84a',max(0,.5*d[2]+.3*sin(5*d[0]+sd))),10); B.ell(V(*p)+V(0,0,r*.95),(r*.08,r*.08,r*.3),'#4a3018',5)
def korb(p,r,h,col='#9a6f3c'):
    """geflochtener Korb"""
    p=V(*p); grid(lambda u,v:tuple(p+V(1,0,0)*0+V(sin(2*pi*u),-cos(2*pi*u),0)*r*(.78+.22*v+.022*sin(2*pi*u*14+pi*round(v*9)))+V(0,0,h*(v-1))),84,9,'wood',lambda u,v:mul(col,.72+.42*(.5+.5*sin(2*pi*u*14+pi*round(v*9)))),True,solid=.008,flip=True); ell(tuple(p+V(0,0,-h)),(r*.78,r*.78,.008),'wood',mul(col,.6),18)
    for i in range(2): rohr(lambda t,i=i:p+V(sin(2*pi*t)*r*1.01,-cos(2*pi*t)*r*1.01,0)+V(0,0,.007*sin(2*pi*t*11+i*pi)),.0075,'wood',mul(col,1.05),6,66,closed=True,up=(0,0,1))
def laterne(p,s=1.,kette=.06):
    p=V(*p); M=mul(EISEN,.55); rohr([p,p-V(0,0,kette)],.0035,'eisen',M,5,3); q=p-V(0,0,kette); torus(tuple(q+V(0,0,-.008)),.014*s,.0035,'eisen',M,'Y',n=14,tw=5)
    grid(lambda u,v:tuple(q+V(sin(2*pi*u)*.052*s*(.12+.88*v),-cos(2*pi*u)*.052*s*(.12+.88*v),-.022*s-.045*s*v**.8)),12,4,'eisen',M,True,solid=.003); ell(tuple(q-V(0,0,.125*s)),(.033*s,.033*s,.055*s),glow('#ffb04a',1.),'#ffb04a',14)
    for i in range(6): a=i*pi/3; tube([q+V(sin(a)*.045*s,-cos(a)*.045*s,-.066*s),q+V(sin(a)*.045*s,-cos(a)*.045*s,-.185*s)],.0036*s,'eisen',M,5,2)
    for z in (.068,.186): torus(tuple(q-V(0,0,z*s)),.046*s,.0055*s,'eisen',M,n=20,tw=6)
    ell(tuple(q-V(0,0,.192*s)),(.046*s,.046*s,.007*s),'eisen',M,14)

# =================== ELFEN ===================
def liora():
    c=neu('Liora','#efc09d','#d9735c',h=1.74,R=.126,hip=.90,sh=.158,dick=.86,hand=.88); form(c,(.130,.086,.090),(.104,.074,.074),(.146,.096,.112),busen=.026); haltung(c,L=dict(p=(.375,-.20,.98),achse=(0,-.10,1),rs=.017),R=dict(aus=.10))
    hose(c,'#4a3a2b',(.088,.060,.050),bis=.40); beine(c,'#5f3d25',top=.44,k=.92,stulpe='#7a5232',riemen=(.18,.30))
    zack=lambda th:.055*abs(sin(3.5*th))-.02; f=kleid(c,.60,c.sz+.045,'cloth','#46683a',.012,.26,.06,8,saum=zack); borte(c,f,.016,'cloth','#c2a75a')
    m=kleid(c,.80,1.30,'leather','#5d3b23',.024,.10,.02,7,op=curve([(.8,.55),(1.02,.10),(1.30,.52)]),nu=60,nv=20); borte(c,m,.012,'leather','#3c2415',unten=True)
    for i in range(6): z=1.0+.04*i; W(w_rumpf(c)); a=.10+.42*ss(1.02,1.30,z); [tube([m(-a,z,.010),m(0,z+.016,.016),m(a,z+.032,.010)][::sg],.0032,'leather','#d2b27a',5,6) for sg in (1,)]
    guertel(c,f,c.tz-.05,.042,'#3d2616',o=.040); tasche(c,f,1.15,.92,.95,'#6b4427',.05)
    # Blaetterkragen
    W(w_rumpf(c)); B=Bt(); r=random.Random(3)
    for q in range(3):
        for i in range(17-q): a=2*pi*(i+.5*q)/(17-q); p=A(c.F(a,c.sz+.045-.032*q,.028+.004*(2-q))); B.blatt(p,(sin(a),-cos(a),.75),(sin(a)*.8,-cos(a)*.8,-.7),.075,mix('#3a5e2c','#8aa04a',r.random()),.12,.38)
    B.out('cloth')
    for s in 'LR': aermel(c,s,'cloth','#d9cba6',(.058,.048,.037),.66); unterarm(c,s,(.038,.026)); W(w_arm(c,s)); E,w=[A(p) for p in c.arm[s][1:]]; rohr([tuple(E+(w-E)*.38),tuple(E+(w-E)*.9)],lambda t:.041-.008*t,'leather','#5d3b23',14,8); [torus(tuple(E+(w-E)*q),.043-.010*(q-.38),.004,'leather','#33200f',rot=zu(w-E),n=18,tw=5) for q in (.42,.62,.84)]
    haende(c); kopf(c,breit=.80,kiefer=.27,kinn=(.17,.14,.13),kinnv=.02,wange=.95,braue=.55,nase=(.062,.075,.060),nz=-.17,ex=.335,ez=.03,er=.182,auf=(30,24),kipp=9,weit=66,iris=('#6fa04a','#2c4f22'),mund=.155,mz=-.49,lachen=.05,lippe=('#b9574c','#d07f70'),lippe_d=1.15,bl=.6,sprossen=26,wd=1.6,hals=.36,iw=34)
    ohr_spitz(c,.92,.17,.62,.62,ringe={1:(.55,.68)}); brauen(c,'#8a6432',.040,.25,.25,.46); haar_lang(c,'#b98a45','#e7c67d',3.0,seed=4,scheitel=.10,vor=1,fuelle=.92)
    for s in (1,-1): H=A(c.H); W('head'); zopf([tuple(H+c.R*V(s*.62,-.62,.62)),tuple(H+c.R*V(s*.92,-.15,.38)),tuple(H+c.R*V(s*.80,.55,.18)),tuple(H+c.R*V(s*.18,.99,.05))],.030,'#b98a45','#e7c67d',n=7,quaste=.5)
    # Bogen und Koecher
    W('hand.L'); g=V(.375,-.20,.98); bo=lambda t:g+V(0,0,1)*(t-.5)*1.34+V(0,-1,0)*(.11*(1-(2*t-1)**2)-.105+.05*max(0,abs(2*t-1)-.8)*5*abs(2*t-1)*0)+V(0,-.07,0)*max(0,abs(2*t-1)-.78)/.22; rohr(bo,lambda t:.0165*(1-.55*abs(2*t-1)**1.5),'wood',lambda t:mix('#8a5a30','#4d2e17',.5+.5*sin(t*40)),9,44,.75); rohr([tuple(g-V(0,0,.055)),tuple(g+V(0,0,.055))],.0185,'leather','#3d2616',10,4); tube([bo(.015),bo(.985)],.0016,'cloth','#efe6cf',4,2)
    for t in (.3,.7): torus(tuple(bo(t)),.0165,.004,'messing',GOLD,n=14,tw=5)
    W('chest'); a,b=V(-.17,.165,1.42),V(.06,.185,.98); d=U(a-b); rohr([tuple(b),tuple(a)],lambda t:.043+.010*t,'leather',lambda t:mul('#6b4427',.75+.3*t),14,8); [torus(tuple(b+(a-b)*q),.046+.010*q,.006,'leather','#3a2314',rot=zu(d),n=20,tw=6) for q in (.05,.5,.97)]; B=Bt(); r=random.Random(8)
    for i in range(7):
        q=a+V(.022*cos(i*2.1),.018*sin(i*2.1),0); e=q+d*(.13+.05*r.random()); tube([q,e],.0035,'wood','#c9a56a',5,2)
        for k in range(3): x=zu(d)@Vector((cos(k*2.09),sin(k*2.09),0)); B.blatt(e-d*.06,np.cross(d,A(x)),d,.062,('#e8dcc0','#b5482f','#e8dcc0')[k],0,.20); 
    B.out('cloth'); rohr([tuple(c.F(-.9,c.sz+.02,.03)),tuple(c.F(-.25,1.28,.045)),tuple(c.F(.55,1.10,.036)),tuple(c.F(1.4,.99,.034))],.013,'leather','#3d2616',8,24,.4,up=lambda t:(.2,-1,.1)); c.arbeit='spaehen'; return c
def faelan():
    c=neu('Faelan','#a9714c','#8f4636',h=1.84,R=.128,hip=.95,sh=.196,dick=.95,hand=.95); form(c,(.158,.100,.102),(.124,.086,.082),(.138,.094,.108)); g=V(.40,-.235,1.235); lb=V(-.13,-.245,1.03); d=U(g-lb); haltung(c,L=dict(p=tuple(g),achse=tuple(-d),von=(.25,.35,-1),rs=.014,pol=(.7,.3,-1)),R=dict()); w=V(-.225,-.20,1.13); S=A(c.arm['R'][0]); c.arm['R']=[tuple(S),tuple(ik(S,w,c.ua,c.fa,(-1,.35,-.2))),tuple(w)]
    hose(c,'#33303f',(.092,.062,.052),bis=.36); beine(c,'#4a2f22',top=.40,k=1.,stulpe='#8a5a36',spitz=.0)
    f=kleid(c,.66,c.sz+.05,'cloth','#1f6470',.012,.24,.05,9,op=curve([(.66,.30),(1.05,.03),(1.5,.0)]),saum=lambda th:.02*sin(4*th)); borte(c,f,.022,'cloth','#c79a45',muster='#1f6470'); borte(c,f,.014,'cloth','#c79a45',unten=False,seiten=True); knopfreihe(c,f,1.12,1.44,7)
    guertel(c,f,c.tz-.05,.045,'#51301d',o=.020,form_='rund'); kragen(c,c.sz+.075,.022,.03,'cloth','#c79a45',o=.0)
    u=umhang(c,'#8c2f3b','#5c1c28',.92,.75,seed=2)
    for s in 'LR': aermel(c,s,'cloth','#1f6470',(.072,.058,.046),.55,saum='#c79a45',sm='messing'); aermel(c,s,'cloth','#e9dfc8',(.046,.042,.036),.93,falten=.8)
    haende(c); kopf(c,breit=.82,kiefer=.20,kinn=(.20,.15,.15),wange=.9,braue=.8,nase=(.075,.09,.07),nz=-.19,ex=.34,ez=.03,er=.170,auf=(26,23),kipp=7,weit=64,iris=('#c88a2e','#5c3410'),mund=.165,mz=-.50,lachen=.075,lippe=('#7c4034','#985a49'),blush='#8f4636',bl=.45,seed=4,hals=.42,wd=1.2)
    ohr_spitz(c,1.0,.18,.62,.60,ringe={-1:(.3,.42,.54)}); brauen(c,'#241a20',.050,.26,.12,.47); haar_lang(c,'#2a2029','#4a3a4c',2.5,seed=9,scheitel=-.12,vor=0,fuelle=.72); H=A(c.H); W(w_haar(c)); zopf([tuple(H+c.R*V(.80,-.30,.35)),tuple(H+c.R*V(.98,-.35,-.6)),tuple(H+c.R*V(.88,-.85,-1.4)),tuple(H+c.R*V(.86,-1.12,-2.1))],.026,'#2a2029','#5a475c',n=9)
    # Laute
    W('chest'); n=U(np.cross(np.cross(d,(0,-1,.15)),d)); x=np.cross(d,n); M=M3(x,d,n); q=lambda a,b,e=0:lb+x*a+d*b+n*e
    ell(tuple(q(0,0,.0)),1,'wood',lambda u,v:mix('#7a4522','#c98a4a',.5+.5*sin(2*pi*u*9)),28,lambda e:Vector((e.x*.115*(1-.35*max(0,e.y)),e.y*.16,(e.z*.014 if e.z>0 else e.z*.085))),M); P=[(sin(a)*.110*(1-.35*max(0,cos(a))),cos(a)*.153) for a in np.linspace(0,2*pi,33)[:-1]]
    mesh([tuple(q(a,b,.0155)) for a,b in P]+[tuple(q(0,0,.0165))],[(i,(i+1)%32,32) for i in range(32)],'#dba75e','wood',None,False); ell(tuple(q(0,.045,.016)),(.030,.030,.002),'wood','#24140c',18,rot=M); torus(tuple(q(0,.045,.018)),.031,.004,'wood','#6b3c1e',rot=M,n=24,tw=5)
    L=float(np.linalg.norm(g-lb)); rohr([tuple(q(0,.13,.006)),tuple(q(0,L+.17,.006))],lambda t:.0165-.003*t,'wood','#5a3218',8,6,.7,up=tuple(n)); rohr([tuple(q(0,L+.16,.006)),tuple(q(0,L+.26,-.05))],lambda t:.019-.005*t,'wood','#5a3218',8,4,.6,up=tuple(n)); tube([tuple(q(-.035,-.075,.020)),tuple(q(.035,-.075,.020))],.005,'wood','#4a2713',6,2)
    for i in range(5): tube([q((i-2)*.011,-.075,.025),q((i-2)*.0045,L+.16,.021)],.0011,'cloth','#f3ead2',4,2)
    for i in range(4): p=q((1 if i%2 else -1)*.022,L+.185+.022*(i//2),-.012-.012*(i//2)); tube([p,p+x*(1 if i%2 else -1)*.022],.0048,'wood','#2a1710',6,2)
    c.arbeit='laute'; return c

# =================== KOBOLDE ===================
def kobold(name,skin,rot,**k):
    c=neu(name,skin,rot,**{**dict(h=1.0,R=.175,hip=.36,sh=.132,dick=.80,hand=.95,vor=.03,fx=.085,ua=.165,fa=.165),**k}); c.krallen=.6; c.nagel='#4a3d2a'; return c
def krix():
    c=kobold('Krix','#8d9d52','#a8683c'); form(c,(.112,.085,.095),(.120,.105,.090),(.108,.090,.095),bauch=.045,bb=.09); gp=V(-.150,-.155,.715); haltung(c,R=dict(p=tuple(gp),achse=(-.25,-.75,.35),von=(-.5,.1,-1),rs=.021,pol=(-1,-.1,-.5)),L=dict(aus=.35,vor=.35,beug=.75))
    hose(c,'#6a4a2c',(.070,.055,.050),bis=.17,flicken=1); [fuss(c,s,c.skin,1.12,'#4a3d2a') for s in (1,-1)]
    f=kleid(c,.27,c.sz+.03,'leinen','#cdbb92',.008,.30,.07,8,saum=lambda th:.02*abs(sin(4*th))); m=kleid(c,.30,c.sz+.015,'cloth','#7c2f3a',.022,.25,.03,7,op=curve([(.30,.62),(.5,.36),(.68,.55)]),saum=lambda th:.015*sin(5*th),nu=60); borte(c,m,.012,'cloth','#c79a45',seiten=True); flicken(c,m,1.25,.40,.030,'#4a6a5a'); flicken(c,m,-2.3,.46,.034,'#b98a3e')
    guertel(c,f,.415,.034,'#3a2415',o=.034); tasche(c,f,-.95,.37,.72,'#8a5a30',.05); tasche(c,f,1.0,.375,.60,'#5a3a20',.05); kragen(c,c.sz+.028,.020,.022,'wolle','#d8a13a',True)
    for s in 'LR': aermel(c,s,'leinen','#cdbb92',(.052,.046,.040),.42); unterarm(c,s,(.034,.024))
    haende(c); kopf(c,breit=.94,kiefer=.16,kinn=(.17,.17,.14),kinnv=.10,wange=1.05,braue=1.25,nase=(.105,.10,.095),nz=-.20,nv=.36,haken=.9,ex=.37,ez=.08,er=.225,auf=(33,30),kipp=6,weit=66,iris=('#f0b92a','#a34e0c'),weiss='#f3ecc8',mund=.30,mz=-.52,lachen=.13,lippe=('#6f6a35','#7f7a42'),lippe_d=.7,blush='#b0713e',bl=.8,falten=.9,sprossen=18,seed=5,hals=.30,iw=30)
    ohr_spitz(c,1.25,.34,.18,.45,haeng=.5,kerbe=True,ringe={-1:(.60,.70)}); brauen(c,'#4a3b1c',.055,.32,.45,.46,busch=1); W('head')
    for x in (-.15,.18): p=A(on(c,x,-.47,-.01)); locke([tuple(p),tuple(p+V(0,-.008,.006)),tuple(p+V(0,-.009,.017))],.0075,'#efe3bf',mat='nail',n=7,m=5,base=1)
    # rote Zipfelmuetze
    H=A(c.H); R=c.R; W(lambda v:(lambda k:{'head':1-ss(.15,.5,k),'hat1':ss(.15,.5,k)*(1-ss(.55,.9,k)),'hat2':ss(.15,.5,k)*ss(.55,.9,k)})((v[2]-H[2]-.35*R+.9*abs(v[0]))/(1.5*R))); fz=spline([H+R*V(*p) for p in ((0,.05,.40),(0,.055,.62),(.03,.13,1.0),(.18,.22,1.42),(.62,.30,1.50),(.98,.30,1.12))]); c.hs=[fz(t) for t in (.1,.45,.72,1)]
    rohr(fz,lambda t,a:R*(1.02*(1-t)**.72+.05)*(1+.05*sin(30*t+a)*(t>.05)),'wolle',lambda t,a:mul('#b23a2c',.72+.4*(.5+.5*sin(30*t+a))),22,30,caps=False); W('head'); torus(tuple(H+R*V(0,.05,.42)),R*.99,R*.12,'wolle','#e0b14e',n=36,tw=8); W('hat2'); ell(tuple(fz(1)),R*.17,'wolle','#e0b14e',14)
    # Beutesack
    W('chest'); sk=V(-.04,.235,.50); r=random.Random(2); ell(tuple(sk),1,'leinen',lambda u,v:mul('#a58a5c',.72+.4*noise(u*14,v*9)),26,lambda d:Vector((d.x*.155*(1+.08*sin(6*d.z+3*d.x)),d.y*.120,d.z*(.19 if d.z<0 else .16)*(1+.05*sin(7*d.x))))); rohr([tuple(sk+V(-.02,0,.13)),tuple(sk+V(-.06,-.04,.235)),tuple(gp+V(.02,.10,.015)),tuple(gp),tuple(gp+V(-.012,-.055,.012))],lambda t:.075-.058*min(1,t*1.5)**.7+.010*max(0,t-.88)*8,'leinen','#8f764b',12,20,.7,ridge=.10,lobes=5); flicken_sack=Bt(); [flicken_sack.ell(sk+V(.03+.022*i,.112,.03-.03*(i%2)),(.022,.010,.022),'#7c5a8a',8) for i in range(2)]; flicken_sack.out('cloth')
    W('hand.L'); w=A(c.arm['L'][2]); d=U(w-A(c.arm['L'][1])); ell(tuple(w+d*.085+V(-.030,-.01,.012)),(.022,.022,.005),'messing','#e6b13c',16,rot=Matrix.Rotation(.5,4,'Y')); c.arbeit='muenze'; return c
def nubbi():
    c=kobold('Nubbi','#bd7c50','#a23f2c',h=.96,sh=.126); form(c,(.106,.082,.090),(.108,.090,.082),(.112,.092,.100),bauch=.02,busen=.012); haltung(c,R=dict(p=(-.245,-.185,.47),achse=(-.12,-.45,1),rs=.016),L=dict(aus=.22,vor=.1,beug=.35))
    hose(c,'#3f5163',(.072,.052,.040),bis=.15); beine(c,'#5a3a24',top=.20,k=.92,stulpe='#7a5232',riemen=(.12,))
    f=kleid(c,.26,c.sz+.03,'cloth','#d49a3a',.008,.34,.07,9); a=kleid(c,.24,.585,'leather','#6b4427',.026,.36,.03,7,op=lambda z:0.,nu=60); 
    for s in (1,-1): W(w_rumpf(c)); rohr([tuple(a(s*.42,.575,.006)),tuple(c.F(s*.55,c.sz+.0,.026)),tuple(c.F(s*1.7,c.sz+.035,.020)),tuple(c.F(pi-s*-.45,c.sz-.05,.028)),tuple(a(pi+s*.40,.57,.006))],.012,'leather','#4a2d18',8,24,.35,up=lambda t:(0,-1+2.2*t,.8)); ell(a(s*.42,.565,.014),(.012,.006,.012),'messing',GOLD,12)
    guertel(c,a,.40,.036,'#33200f',o=.016); flicken(c,a,.9,.315,.028,'#8a5a34',.006,'#e0c080'); tasche(c,a,.05,.335,.80,'#7f5230',.012); tasche(c,a,-1.05,.36,.66,'#5a3a20',.02)
    W(w_rumpf(c)); p=Vector(a(1.15,.375,.03))
    for i,(l,cl) in enumerate(((.11,'#9aa0a8'),(.09,'#c99a45'),(.12,'#8a5a34'))): q=V(*p)+V(.004,-.024*(i-1),.02); tube([q,q-V(0,0,l)],.006,'metal',cl,6,3); ell(tuple(q+V(0,0,.012)),(.011,.007,.016),'metal',cl,10)
    for s in 'LR': aermel(c,s,'cloth','#d49a3a',(.050,.044,.042),.30); unterarm(c,s,(.033,.024)); W(w_arm(c,s)); E,w=[A(p) for p in c.arm[s][1:]]; rohr([tuple(E+(w-E)*.55),tuple(E+(w-E)*.93)],lambda t:.036-.004*t+.004*t*t,'leather','#4a2d18',12,6)
    haende(c); kopf(c,breit=.93,kiefer=.15,kinn=(.18,.15,.14),kinnv=.02,wange=1.12,braue=.7,nase=(.095,.10,.085),nz=-.17,nv=.20,haken=-.3,ex=.375,ez=.06,er=.24,auf=(37,31),kipp=3,weit=67,iris=('#59b0a2','#17524f'),weiss='#f6eedb',mund=.25,mz=-.52,lachen=.12,lippe=('#8f4636','#a85a45'),lippe_d=.9,blush='#c2523a',bl=.9,sprossen=40,seed=7,hals=.30,iw=33,wd=1.4)
    ohr_spitz(c,1.05,.32,.42,.40,haeng=.1,ringe={1:(.7,)}); brauen(c,'#8c3a16',.050,.33,-.15,.42); haar_kurz(c,'#c24e1c','#ef8f3a',.50,4,.60,.55,-.30); H=A(c.H); R=c.R; W('head')
    for s in (1,-1):       # zwei wilde Zoepfe
        for i in range(8): a_=i*.785; b=H+R*V(s*.62,.35,.80); d=U(V(s*(.75+.4*cos(a_)),.35+.4*sin(a_)*.5,.75+.45*sin(a_))); W('hat1'); locke([tuple(b),tuple(b+d*R*.42),tuple(b+d*R*.70+V(s*.02,0,-.03)),tuple(b+d*R*.85+V(s*.05,0,-.075))],R*.15,'#c24e1c','#f2a04a',up=tuple(np.cross(d,(0,1,.2))),th=.6)
        W('head'); torus(tuple(H+R*V(s*.68,.37,.87)),R*.15,R*.05,'leather','#2f6a66',rot=zu((s,.3,.8)),n=16,tw=6)
    c.hs=[H+R*V(0,.3,z) for z in (.6,.8,1.1,1.5)]
    # Schweisserbrille auf der Stirn
    W('head'); rohr(lambda t:H+R*V(1.10*sin(2*pi*t)*(c.g['breit']+.08),-1.10*cos(2*pi*t),.60+.10*cos(2*pi*t)),R*.055,'leather','#3a2314',8,44,.45,closed=True,up=lambda t:(sin(2*pi*t),-cos(2*pi*t),0))
    for s in (1,-1): p=H+R*V(s*.34,-1.10,.70); X=zu((s*.25,-1,.45)); torus(tuple(p),R*.235,R*.062,'messing',GOLD,rot=X,n=24,tw=8); ell(tuple(p),(R*.22,R*.22,R*.05),'gloss','#2d6a78',18,rot=X)
    # Schraubenschluessel, Zahnrad auf dem Ruecken
    W('hand.R'); g=V(-.245,-.185,.47); d=U((-.12,-.45,1)); X=zu(d); rohr([tuple(g-d*.10),tuple(g+d*.27)],.0125,'metal','#8d949c',8,6,.6); q=g+d*.30
    for a0 in (.55,): tube([q+A(X@Vector((sin(a)*.045,0,-cos(a)*.045))) for a in np.linspace(-pi+a0,pi-a0,15)][::1],.0145,'metal','#a4abb3',8,18,.8); torus(tuple(g-d*.115),.022,.009,'metal','#8d949c',rot=X@Matrix.Rotation(pi/2,4,'X'),n=16,tw=6)
    W('chest'); zr=[(cos(a)*r_,sin(a)*r_) for i in range(12) for a,r_ in ((2*pi*(i-.28)/12,.092),(2*pi*(i-.16)/12,.115),(2*pi*(i+.16)/12,.115),(2*pi*(i+.28)/12,.092))]; plate((0,.150,.56),zr,1,.011,'messing',GOLD); torus((0,.165,.56),.050,.010,'messing',mul(GOLD,.8),'Y',n=24); ell((0,.165,.56),(.026,.02,.026),'eisen',EISEN,14)
    c.arbeit='schrauben'; return c

# =================== ZWERGE ===================
def borgrim():
    c=neu('Borgrim','#d99c77','#c0503c',h=1.28,R=.166,hip=.46,sh=.262,dick=1.45,hand=1.38,fx=.125,ua=.215,fa=.20); form(c,(.225,.150,.155),(.205,.150,.140),(.180,.135,.140),bauch=.06,bb=.14); haltung(c,R=dict(p=(-.45,-.235,.64),achse=(-.05,-.35,1),rs=.021,von=(-.1,1,.15)),L=dict(aus=.20,vor=.06,beug=.30))
    hose(c,'#4b4038',(.090,.075,.062)); beine(c,'#43291a',top=.22,k=1.38,stulpe='#6b4427',riemen=(.13,))
    f=kleid(c,.36,c.sz+.05,'cloth','#8a5b32',.012,.18,.05,9)
    W(w_rumpf(c,.6)); br=curve([(.17,.86),(.52,.98),(.66,.72),(.88,.42)]); sch=lambda u,v:(lambda z:f((2*u-1)*br(z),max(z,.36),.018+.03*ss(.40,.17,z)*(1+.4*sin(9*u)))[:2]+(z,))(.17+.71*v); grid(sch,30,26,'leather',lambda u,v:mul('#5b3820',(.62+.45*ss(0,.4,v))*(.8+.4*noise(u*9,v*12))),solid=.010)
    for s in (0,1): rohr([sch(s,v) for v in np.linspace(0,1,14)],.007,'leather','#33200f',6,26)
    for s in (1,-1): rohr([sch(.5+s*.46,1.),c.F(s*.62,c.sz+.03,.024),c.F(s*1.8,c.sz+.055,.02),c.F(pi-s*.6,.80,.02),f(pi-s*.45,.57,.012)],.015,'leather','#33200f',8,30,.35,up=lambda t:(0,-1+2.4*min(1,t*1.4),.7*(1-t))); ell(tuple(A(sch(.5+s*.46,.975))+V(0,-.012,0)),(.016,.008,.016),'messing',GOLD,12)
    guertel(c,f,.545,.060,'#2f1d10',o=.036,form_='eckig'); tasche(c,f,1.75,.50,1.15,'#6b4427',.045)
    W(w_rumpf(c)); p=V(*f(-1.35,.50,.06)); tube([p+V(0,0,.05),p-V(0,0,.17)],.010,'metal','#7d838b',7,4); tube([p+V(0,-.012,.05),p+V(-.004,-.035,-.17)],.010,'metal','#7d838b',7,4)   # Zange
    for s in 'LR':
        aermel(c,s,'cloth','#8a5b32',(.075,.066,.062),.10); unterarm(c,s,(.056,.038)); W(w_arm(c,s)); E,w=[A(p) for p in c.arm[s][1:]]; rohr([tuple(E+(w-E)*.42),tuple(E+(w-E)*.94)],lambda t:.066-.013*t,'leather','#4d2f1c',14,8)
        for q in (.45,.68,.91): torus(tuple(E+(w-E)*q),.0675-.015*(q-.42)/.5,.0065,'messing',GOLD,rot=zu(w-E),n=22,tw=6)
    haende(c); kopf(c,breit=.95,kiefer=.05,kinn=(.30,.18,.20),wange=1.2,braue=1.5,nase=(.150,.13,.120),nz=-.19,ex=.365,ez=.05,er=.172,auf=(25,26),kipp=-3,weit=60,iris=('#5b86a8','#1f3d57'),mund=.16,mz=-.50,lachen=.03,blush='#cc5a40',bl=1.,falten=1.,seed=11,hals=.55)
    ohr_rund(c,1.15); brauen(c,'#8f2f10',.075,.29,.38,.50,busch=1); haar_kurz(c,'#a03a14','#d8642a',.50,6,.70,.25,-.45); bart(c,'#9c3411','#dd6e2c',2.05,11,1.10,3,3); schnurrbart(c,'#9c3411','#e07a34',.78,.17,.05,.26,5)
    H=A(c.H); R=c.R; W(w_bart(c))
    for s in (1,-1): zopf([tuple(H+R*V(s*.38,-1.12,-.85)),tuple(H+R*V(s*.44,-1.30,-1.4)),tuple(H+R*V(s*.36,-1.28,-2.0))],.045,'#a83c14','#e07a34',n=6)
    # Schmiedehammer
    W('hand.R'); g=V(-.45,-.235,.64); d=U((-.05,-.35,1)); rohr([tuple(g-d*.20),tuple(g+d*.40)],.020,'wood',lambda t:mul(HOLZ,.8+.3*sin(t*25)**2),9,10); X=zu(d)@Matrix.Rotation(.3,4,'Z'); q=g+d*.42
    n=8
    for a,b,r0,r1 in ((-.125,-.085,.050,.062),(-.085,.085,.050,.050),(.085,.125,.062,.050)): P=[tuple(q+A(X@Vector((x,r_*cos(2*pi*(i+.5)/n),r_*sin(2*pi*(i+.5)/n))))) for x,r_ in ((a,r0),(b,r1)) for i in range(n)]; o=mesh(P,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],EISEN,'eisen',None,False); richt(o,tuple(q))
    for x in (-.04,.04): torus(tuple(q+A(X@Vector((x,0,0)))),.054,.006,'messing',GOLD,rot=X@Matrix.Rotation(pi/2,4,'Y'),n=16,tw=5)
    c.arbeit='haemmern'; return c
def dagna():
    c=neu('Dagna','#e9b592','#d2604c',h=1.18,R=.158,hip=.44,sh=.208,dick=1.18,hand=1.16,fx=.10,ua=.190,fa=.180); form(c,(.180,.125,.130),(.150,.115,.110),(.185,.135,.150),bauch=.025,busen=.045); g=V(.335,-.275,.70); haltung(c,L=dict(p=tuple(g),achse=(0,0,1),rs=.016,von=(.30,1,0)),R=dict(aus=.22,vor=.1,beug=.25))
    hose(c,'#3a3440',(.080,.065,.058)); beine(c,'#5a3520',top=.20,k=1.15,stulpe='#7a4c2a')
    f=kleid(c,.10,c.sz+.035,'cloth','#2f5580',.012,.42,.07,10,bein=.6); borte(c,f,.030,'cloth','#d8c08a',muster='#a03a32',bein=.6); m=kleid(c,.50,.80,'leather','#7a3528',.028,.12,.02,6,op=curve([(.5,.10),(.66,.10),(.80,.50)]),nu=60)
    borte(c,m,.012,'cloth','#d8a94a',seiten=True)
    for i in range(4): z=.55+.045*i; W(w_rumpf(c)); a=.12+.30*ss(.68,.80,z); tube([m(-a,z,.008),m(0,z+.012,.012),m(a,z+.02,.008)],.004,'cloth','#e8d8a8',5,6)
    W(w_rumpf(c,.6)); sch=lambda u,v:(lambda z:f((2*u-1)*(.92-.25*v),z,.027))(.17+.36*v); grid(sch,24,18,'leinen',lambda u,v:mul('#e9e0cc',(.80+.22*v)*(.92+.12*sin(u*26))),solid=.006); guertel(c,f,.535,.045,'#4a2a1a',o=.032,form_='rund'); tasche(c,f,-1.0,.48,.95,'#6b4427',.02); W(w_rumpf(c)); p=V(*f(1.15,.47,.05)); torus(tuple(p),.028,.004,'eisen',EISEN,'X',n=18,tw=5); [tube([p-V(0,.010*(i-1),.025),p-V(0,.018*(i-1),.095)],.005,'metal','#b08a4a',6,3) for i in range(3)]
    for s in 'LR': aermel(c,s,'leinen','#eee4cf',(.074,.066,.050),.55,falten=1.4); unterarm(c,s,(.045,.031))
    kragen(c,c.sz+.045,.018,.018,'leinen','#eee4cf',o=.004); haende(c); kopf(c,breit=.93,kiefer=.11,kinn=(.22,.16,.17),wange=1.18,braue=.6,nase=(.110,.10,.092),nz=-.17,ex=.36,ez=.05,er=.188,auf=(31,28),kipp=3,weit=64,iris=('#4f7fb0','#1c3a5c'),mund=.18,mz=-.50,lachen=.10,lippe=('#b4483f','#cf6f60'),lippe_d=1.1,blush='#d85f4c',bl=1.1,falten=.35,sprossen=22,seed=13,hals=.46,wd=1.3)
    ohr_rund(c,1.05); brauen(c,'#a8742c',.050,.29,.0,.44); haarkappe(c,'#c98d34',-.36,-.45); H=A(c.H); R=c.R; r=random.Random(4); W('head')
    for s in (1,-1):       # gescheitelt, zwei dicke Zoepfe
        for i in range(9): t=i/8; a=.10+.85*t; locke([tuple(H+R*A(auf(c,(s*.02,-.66+1.35*t,.98-.35*abs(t-.4)),1.06))),tuple(H+R*A(auf(c,(s*.45,-.74+1.35*t,.80-.2*abs(t-.4)),1.09))),tuple(H+R*A(auf(c,(s*.93,-.58+.95*t,.42),1.08))),tuple(H+R*V(s*1.02,-.14+.36*t,-.10))],.155*R,mix('#c98d34','#f0c566',.5*r.random()),mix('#c98d34','#f0c566',.3+.6*r.random()),up=(s*.6,-.8+1.6*t,.5),th=.42,m=12,base=.7)
        W(w_bart(c)); c.bz=c.J['chest']-.02; zopf([tuple(H+R*V(s*1.0,-.02,-.15)),tuple(H+R*V(s*1.12,-.45,-.85)),tuple(H+R*V(s*.95,-.98,-1.6)),tuple(H+R*V(s*.90,-1.05,-2.45))],.062,'#c98d34','#f0c566',n=9); W('head')
    rohr(lambda t:H+R*V(1.06*sin(2*pi*t)*.98,-1.04*cos(2*pi*t)+.0,.56+.05*cos(2*pi*t)),R*.05,'cloth','#a03a32',8,40,.5,closed=True,up=lambda t:(sin(2*pi*t),-cos(2*pi*t),0))
    # Krug
    W('hand.L'); q=g+V(-.055,-.055,-.01); grid(lambda u,v:tuple(q+V(sin(2*pi*u),-cos(2*pi*u),0)*(.052-.006*v+.003*abs(sin(8*pi*u)))+V(0,0,-.075+.155*v)),40,6,'wood',lambda u,v:mul('#9a6636',.7+.4*abs(sin(8*pi*u))),True,solid=.007,flip=True); ell(tuple(q-V(0,0,.073)),(.050,.050,.006),'wood','#5a3a20',16); [torus(tuple(q+V(0,0,z)),.0545-.006*(z+.075)/.155,.006,'eisen',EISEN,n=26,tw=6) for z in (-.045,.045)]
    B=Bt(); rr=random.Random(6); [B.ell(q+V(.030*sin(i*2.4)*(i%3)/2,-.030*cos(i*2.4)*(i%3)/2,.080+.008*rr.random()),.019+.006*rr.random(),'#fff6e0',9) for i in range(12)]; B.out('cloth'); hh=U(g-q); tube([q+hh*.045+V(0,0,.055),g+V(.004,.004,.062),g+V(.006,.006,0),g+V(.004,.004,-.052),q+hh*.047+V(0,0,-.045)],.011,'wood','#7a4c28',8,16)
    c.arbeit='prosten'; return c

# =================== MENSCHEN ===================
def hanne():
    c=neu('Hanne','#e6b08c','#cf5f4c',h=1.66,R=.130,hip=.85,sh=.178,dick=1.12,hand=.95); form(c,(.165,.112,.115),(.146,.112,.104),(.190,.128,.150),bauch=.025,busen=.045); g=V(.30,-.275,1.055); haltung(c,L=dict(p=tuple(g),achse=(-.9,-.25,.0),von=(.30,.75,.55),rs=.013,pol=(1,.5,-.3)),R=dict(aus=.16,vor=.02,beug=.25))
    hose(c,'#5a4638',(.085,.062,.052)); beine(c,'#4a2f20',top=.24,k=.95)
    f=kleid(c,.07,c.sz+.045,'cloth','#8f4a2c',.012,.62,.075,11,bein=.6); borte(c,f,.030,'cloth','#d8a24a',bein=.6); m=kleid(c,.92,1.30,'cloth','#3f5136',.028,.10,.02,7,op=curve([(.92,.08),(1.10,.10),(1.30,.50)]),nu=60); borte(c,m,.012,'cloth','#d8a24a',seiten=True)
    for i in range(5): z=.98+.055*i; W(w_rumpf(c)); a=.10+.32*ss(1.12,1.30,z); tube([m(-a,z,.006),m(0,z+.012,.012),m(a,z+.024,.006)],.0035,'cloth','#e9ddb8',5,6)
    W(w_rumpf(c,.6)); sch=lambda u,v:(lambda z:f((2*u-1)*(.98-.35*v**.6),z,.026+.004*sin(24*u)))(.20+.80*v); grid(sch,30,30,'leinen',lambda u,v:mul('#e8dfca',(.78+.24*ss(0,.7,v))*(.92+.13*sin(24*u))),solid=.006); guertel(c,f,.985,.036,'#e8dfca',None,.032,'leinen'); flicken(c,f,.35,.48,.045,'#b9c0a0',.036,'#8a6a4a')
    for s in 'LR': aermel(c,s,'leinen','#efe6d2',(.074,.068,.052),.40,falten=1.5); unterarm(c,s,(.043,.030))
    W(w_rumpf(c)); tuch=lambda u,v:(lambda th:A(c.F(th,c.sz+.055-(.10+.10*gs(sin(th/2)-1,.35)+.12*gs(sin(th/2),.12))*v,.036+.010*max(0,-cos(th))+.006*sin(9*th+3*v)*v)))(2*pi*u); grid(lambda u,v:tuple(tuch(u,v)),64,9,'wolle',lambda u,v:mix('#c08a35','#8f5a2a',.5+.5*sin(v*20)),True,solid=.008,flip=True)
    haende(c); kopf(c,breit=.90,kiefer=.09,kinn=(.23,.17,.17),wange=1.18,braue=.6,nase=(.095,.095,.080),nz=-.17,ex=.35,ez=.04,er=.166,auf=(26,26),kipp=1,weit=60,iris=('#5a7a4a','#24361c'),mund=.19,mz=-.49,lachen=.10,lippe=('#ac4c42','#c56d5f'),blush='#d2604c',bl=1.15,falten=.75,seed=17,hals=.42,wd=1.1)
    brauen(c,'#7d6a5a',.042,.27,-.05,.44); H=A(c.H); R=c.R; W('head'); r=random.Random(3)
    for s in (1,-1):
        for i in range(5): t=i/4; locke([tuple(H+R*A(auf(c,(s*.03,-.80-.04*t,.80-.05*i)))),tuple(H+R*A(auf(c,(s*.45,-.82+.04*i,.60-.03*i)))),tuple(H+R*A(auf(c,(s*.80,-.56+.05*i,.30)))),tuple(H+R*V(s*.88,-.28+.04*i,-.10-.10*r.random()))],.13*R,mix('#8a7464','#cfc4b4',r.random()),mix('#8a7464','#cfc4b4',r.random()),up=(s*.5,-1,.4),th=.4)
    # Kopftuch mit Knoten im Nacken
    def kt(u,v): a=2*pi*u; e=-.25+1.82*v; fr=cos(a); e0=.62*max(0,fr)**.6-.42*max(0,-fr); e=e0+(1.57-e0)*v; k=1.10+.02*sin(9*a+6*v)*(1-v); return tuple(H+R*V(sin(a)*cos(e)*(c.g['breit']+.06)*k,-cos(a)*cos(e)*1.02*k+.03,sin(e)*1.10*k))
    grid(kt,56,16,'cloth',lambda u,v:mix('#b8392f','#f0dcb0',1. if (sin(2*pi*u*18)*sin(v*34)>.62) else 0),True,solid=.008,flip=True); torus(tuple(H+R*V(0,.03,.28)),R*1.0,R*.05,'cloth','#9c2d26',rot=Matrix.Rotation(-.50,4,'X'),n=40,tw=6); W('hair1'); c.hz=c.J['neck']-.14; ell(tuple(H+R*V(0,1.10,-.38)),(R*.17,R*.13,R*.14),'cloth','#a5322a',12); [locke([tuple(H+R*V(s*.05,1.12,-.40)),tuple(H+R*V(s*.28,1.25,-.75)),tuple(H+R*V(s*.34,1.22,-1.2))],R*.22,'#b8392f','#8c2620',up=(0,1,.2),th=.25,mat='cloth',ril=0) for s in (1,-1)]
    # Korb mit Aepfeln
    W('hand.L'); q=g+V(.0,-.045,-.255); korb(q+V(0,0,.05),.150,.150); rohr([tuple(q+V(-.148,0,.04)),tuple(q+V(-.115,.03,.20)),tuple(g+V(0,0,.0)),tuple(q+V(.115,.03,.20)),tuple(q+V(.148,0,.04))],.0125,'wood','#8a6234',8,24); B=Bt(); r=random.Random(12)
    for i in range(15): a=i*2.4; k=.10*math.sqrt(i/15); apfel(B,q+V(k*1.15*cos(a),k*1.15*sin(a),.065+.035*(1-i/15)+.01*r.random()),.036,('#c0392b','#c9502c','#9db53c')[i%3],i)
    B.out('gloss'); c.arbeit='winken'; return c
def jupp():
    c=neu('Jupp','#cf946c','#b04c38',h=1.75,R=.129,hip=.90,sh=.202,dick=1.05,hand=1.03); form(c,(.168,.112,.112),(.150,.112,.100),(.150,.105,.115),bauch=.035); g=V(-.36,-.245,1.02); d=U((-.06,-.62,1)); haltung(c,R=dict(p=tuple(g),achse=tuple(d),rs=.014,von=(-.25,1,.1)),L=dict(aus=.14,vor=.04,beug=.3))
    hose(c,'#4a4a46',(.094,.066,.058),bis=.42); beine(c,'#3a2c22',top=.47,k=1.03,stulpe='#5a4534')
    f=kleid(c,.78,c.sz+.055,'wolle','#3d5a72',.014,.10,.035,9); borte(c,f,.045,'wolle','#33495e',o=.006)
    kragen(c,c.sz+.072,.030,.03,'wolle','#3d5a72',o=.0); m=kleid(c,.60,1.33,'leather','#a9812f',.032,.16,.03,7,op=curve([(.60,.50),(1.0,.34),(1.33,.80)]),nu=64); borte(c,m,.014,'leather','#6f521c',seiten=True); guertel(c,m,1.0,.038,'#3a2415',o=.012); tasche(c,m,1.1,.92,1.1,'#5f452a',.02)
    for s in 'LR': aermel(c,s,'wolle','#3d5a72',(.074,.064,.050),.90,falten=1.2)
    haende(c); kopf(c,breit=.88,kiefer=.08,kinn=(.25,.18,.18),kinnv=.04,wange=1.05,braue=1.25,nase=(.115,.125,.095),nz=-.19,haken=.3,ex=.345,ez=.04,er=.158,auf=(21,24),kipp=-4,weit=60,iris=('#6f9db8','#28495e'),mund=.17,mz=-.51,lachen=.07,lippe=('#a3594a','#b67060'),blush='#b8503a',bl=1.1,falten=1.3,seed=19,hals=.46)
    ohr_rund(c,1.18); brauen(c,'#a9a49c',.060,.27,-.10,.47,busch=1); haar_kurz(c,'#8d8a86','#d8d5ce',.42,8,.66,.25,-.55,n=(15,14,0,0)); bart(c,'#9a968f','#e9e6df',1.02,11,1.12,3,7,.45)
    # Schiffermuetze
    H=A(c.H); R=c.R; W('head'); X=Matrix.Rotation(.02,3,'X'); q=lambda p:tuple(H+A(X@Vector(R*V(p[0],p[1],p[2]+.10))))
    grid(lambda u,v:(lambda a,k,z:q((sin(a)*k*.98,-cos(a)*k*1.04+.02,z)))(2*pi*u,(1.03,1.05,1.24,1.22,1.0,.55,.02)[round(v*6)]+.02*sin(5*2*pi*u+v*6),(.42,.60,.78,.92,1.05,1.10,1.12)[round(v*6)]),44,6,'wolle',lambda u,v:mul('#26324a',.8+.4*v),True,solid=.006,flip=True); rohr(lambda t:V(*q((sin(2*pi*t)*1.05,-cos(2*pi*t)*1.10+.02,.50))),R*.055,'leather','#1a1c26',8,44,.8,closed=True,up=(0,0,1)); grid(lambda u,v:q((sin((2*u-1)*1.05)*(1.02+.30*v),-cos((2*u-1)*1.05)*(1.06+.42*v),.45-.14*v)),22,6,'leather','#16161e',solid=.010); [ell(q((s*.92,-.52,.50)),R*.06,'messing',GOLD,10) for s in (1,-1)]
    # Angel mit Rolle, Fisch am Guertel
    W('hand.R'); rr=lambda t:g-d*.42+d*2.35*t+V(0,-.16,-.10)*max(0,t-.45)**2*2; rohr(rr,lambda t:.014*(1-.82*t),'wood',lambda t:mix('#8a5f30','#c9a05a',.5+.5*sin(60*t)),8,40); rohr([tuple(g-d*.16),tuple(g+d*.09)],.0165,'leather','#4a2f1c',10,4); e=rr(1.); tube([e,e+V(.0,-.02,-.45),e+V(0,-.01,-.78)],.0013,'cloth','#f0eada',4,8); ell(tuple(e+V(0,-.01,-.80)),(.016,.016,.022),'gloss','#d0402c',10); torus(tuple(g+d*.16+V(0,.03,0)),.030,.010,'messing',GOLD,'X',n=20)
    W(w_rumpf(c)); p=V(*m(-1.15,.96,.05)); rohr([tuple(p),tuple(p-V(0,0,.05)),tuple(p-V(.01,.0,.16)),tuple(p-V(0,.0,.27))],lambda t:(.004+.036*sin(pi*min(1,t*1.12))**.8),'gloss',lambda t,a:mix('#5f7f8c','#dfe6e4',.5-.5*sin(a)),12,20,.42,up=(1,0,0)); locke([tuple(p-V(0,0,.255)),tuple(p-V(0,.028,.31))],.02,'#6f8f9a',mat='gloss',up=(1,0,0),ril=0); locke([tuple(p-V(0,0,.255)),tuple(p-V(0,-.028,.31))],.02,'#6f8f9a',mat='gloss',up=(1,0,0),ril=0); ell(tuple(p+V(-.015,-.008,-.045)),.0055,'gloss','#0c0c10',8)
    c.arbeit='angeln'; return c
def wido():
    c=neu('Wido','#8a5a3e','#7a3a2a',h=1.83,R=.130,hip=.95,sh=.212,dick=1.05,hand=1.03); form(c,(.172,.112,.112),(.142,.100,.096),(.148,.100,.112),bauch=.012); g=V(-.38,-.225,1.16); l=V(.335,-.235,.97); haltung(c,R=dict(p=tuple(g),rs=.0165),L=dict(p=tuple(l),achse=(-.35,-1,.0),von=(.3,.35,1),rs=.011,pol=(1,.5,-.4)))
    hose(c,'#2f2c33',(.092,.064,.056),bis=.41); beine(c,'#2c1f18',top=.45,k=1.04,stulpe='#4a3526',riemen=(.18,.32))
    f=kleid(c,.72,c.sz+.055,'cloth','#8a6a3a',.010,.14,.04,8); m=kleid(c,.30,c.sz+.045,'cloth','#2f3350',.030,.42,.06,9,op=curve([(.30,.55),(.8,.30),(1.05,.16),(1.30,.12),(1.5,.35)]),saum=lambda th:.015*sin(5*th)); borte(c,m,.026,'cloth','#9a7a3e',seiten=True); knopfreihe(c,m,1.12,1.42,5,th=.30); knopfreihe(c,m,1.12,1.42,5,th=-.30); guertel(c,m,1.045,.050,'#3a2415',o=.012); tasche(c,m,1.3,.96,1.0,'#5a3a20',.02)
    for s in 'LR': aermel(c,s,'cloth','#2f3350',(.080,.066,.060),.84,saum='#9a7a3e',sm='cloth'); unterarm(c,s,(.045,.034),'leinen','#d8caa8')
    # kurzer Schulterkragen
    W(w_rumpf(c)); grid(lambda u,v:(lambda th:tuple(A(c.F(th,c.sz+.065-.15*v,.036))*V(1+.10*v,1+.12*v,1)+V(sin(th),-cos(th),0)*.010*sin(8*th)*v))(.22+(2*pi-.44)*u),64,12,'cloth',lambda u,v:mul('#3b4166',.85+.2*sin(8*2*pi*u)),solid=.010,flip=True); kragen(c,c.sz+.078,.024,.03,'wolle','#a33a30',True)
    haende(c); kopf(c,breit=.86,kiefer=.09,kinn=(.24,.17,.18),kinnv=.03,wange=1.,braue=1.1,nase=(.120,.105,.095),nz=-.19,ex=.345,ez=.04,er=.162,auf=(24,25),kipp=0,weit=60,iris=('#5a3a1e','#22130a'),weiss='#efe6da',mund=.18,mz=-.51,lachen=.07,lippe=('#6a352a','#85493b'),lippe_d=1.25,blush='#7a3428',bl=.6,falten=.7,seed=23,hals=.46,bart='#1c1412')
    ohr_rund(c,1.08); brauen(c,'#1f1512',.056,.27,.05,.46); haar_kurz(c,'#1c1413','#4a3b35',.34,12,.68,.15,-.5,n=(15,14,0,0)); schnurrbart(c,'#231816','#5a4a42',.80,.13,.24,.20,4)
    # breiter Filzhut mit Feder
    H=A(c.H); R=c.R; W('head'); X=Matrix.Rotation(-.03,3,'X')@Matrix.Rotation(.06,3,'Y'); q=lambda p:tuple(H+A(X@Vector(R*V(p[0],p[1],p[2]+.08)))); grid(lambda u,v:(lambda a:q((sin(a)*(.90+1.05*v),-cos(a)*(.96+1.0*v),.50+.20*v*v*abs(sin(a))**3*1.4-.10*v*max(0,cos(a))+.04*v*sin(3*a+1))))(2*pi*u),60,8,'cloth',lambda u,v:mul('#2c2a33',1.05-.25*v),True,solid=.012,flip=True); hut=curve([(0,.98),(.45,.90),(.8,.78),(.93,.55),(1,.03)]); grid(lambda u,v:(lambda a:q((sin(a)*hut(v)*.97,-cos(a)*hut(v)*1.02,.46+.92*(1-(1-v)**1.5)-.05*gs(sin(a),.4)*ss(.6,.85,v)*(1-ss(.9,1,v)))))(2*pi*u),40,16,'cloth',lambda u,v:mul('#2c2a33',.85+.3*v),True,flip=True); torus(q((0,0,.58)),R*.98,R*.075,'cloth','#a33a30',rot=X.to_4x4(),n=40,tw=6); W('hat1'); a,b=V(*q((.86,-.30,.60))),V(*q((1.05,.65,1.75))); c.hs=[H,a,(a+b)/2,b]; fe=lambda t:a+(b-a)*t+V(.02,.05,0)*sin(pi*t); rohr(fe,.004,'nail','#e8dcc0',5,14); [grid(lambda u,v,s=s:tuple(fe(u)+U(V(s*.35,-.5*s,.25*s))*.038*sin(pi*min(1,u*1.05+.05))**.6*v),18,3,'cloth',lambda u,v:mix('#c9a25a','#7d2f24',ss(.4,1,u)),solid=.002) for s in (1,-1)]
    # Hellebarde und Laterne
    W('hand.R'); rohr([(g[0],g[1],.02),(g[0],g[1],2.13)],.0165,'wood',lambda t:mul(HOLZ,.75+.25*sin(t*50)**2),9,14); T=V(g[0],g[1],2.10); mt='#a6adb6'; gem(tuple(T+V(0,0,.16)),.022,.17,'metal',mt,4)
    Y=Matrix.Rotation(pi/2,4,'Z'); plate(tuple(T+V(0,-.005,.0)),[(0,-.10),(.13,-.16),(.175,-.02),(.165,.09),(.12,.15),(.05,.06),(0,.075)],1,.006,'metal',mt,Y@Matrix.Rotation(pi,4,'Z')); plate(tuple(T+V(0,.005,.0)),[(0,-.03),(.07,-.045),(.15,-.10),(.08,.0),(0,.035)],1,.006,'metal',mt,Y); [torus((g[0],g[1],z),.020,.007,'messing',GOLD,n=16,tw=6) for z in (1.98,2.22)]
    W('hand.L'); laterne(l+V(-.010,-.01,-.008),1.18,.05); tube([l+V(.012,.045,0),l+V(-.03,-.09,0)],.009,'wood',HOLZ,8,3); c.arbeit='leuchten'; return c
def anselm():
    c=neu('Anselm','#edbd9e','#d56e5c',h=1.70,R=.133,hip=.87,sh=.190,dick=1.12,hand=.98); form(c,(.175,.120,.120),(.180,.140,.120),(.178,.125,.130),bauch=.075,bb=.15); haltung(c,R=dict(aus=.12,vor=.08,beug=.35)); S=A(c.arm['L'][0]); w=V(.155,-.265,1.045); c.arm['L']=[tuple(S),tuple(ik(S,w,c.ua,c.fa,(1,.5,-.5))),tuple(w)]
    hose(c,'#6a5a48'); beine(c,'#4a3422',top=.18,k=1.)
    f=kleid(c,.05,c.sz+.05,'wolle','#d9d0bd',.012,.36,.07,10,bein=.55); W(w_rumpf(c,.55))
    for th0 in (0,pi): grid(lambda u,v,th0=th0:f(th0+(2*u-1)*(.42+.20*v),.13+(c.sz+.04-.13)*v,.036+.004*sin(18*u)),16,40,'cloth',lambda u,v:mul('#2a2630',.8+.3*v),solid=.006,flip=False)
    k=.052; zz=1.27; [mesh([f(th/.19,z,.050) for th,z in q],[(0,1,2,3)],cl,'cloth',None,False,flip=False) for q,cl in ((((-.0-.028,zz-.10),(.028,zz-.10),(.028,zz+.02),(-.028,zz+.02)),'#e8e0d0'),(((-.028,zz+.02),(.028,zz+.02),(.028,zz+.07),(-.028,zz+.07)),'#a8322c'),(((-.085,zz-.012),(.085,zz-.012),(.085,zz+.035),(-.085,zz+.035)),'#a8322c'))]
    W(w_rumpf(c)); [rohr(lambda t,i=i:A(f(2*pi*t,.99+.010*cos(40*pi*t+i*pi),.048+.010*sin(40*pi*t+i*pi))),.010,'wolle','#b9925a',7,130,closed=True,up=(0,0,1)) for i in range(2)]; p=A(f(-.42,.98,.068)); ell(tuple(p),.022,'wolle','#b9925a',10); [rohr([tuple(p),tuple(p+V(s*.012,-.012,-.14)),tuple(p+V(s*.022,-.01,-.34-.05*s))],.0095,'wolle','#b9925a',7,18) for s in (1,-1)]; [ell(tuple(p+V(s*.022,-.01,-.34-.05*s)),(.014,.014,.02),'wolle','#8f6c3c',9) for s in (1,-1)]
    kragen(c,c.sz+.066,.042,.05,'wolle','#cfc5b0',True,.012); W({'chest':1}); ell((0,c.cy(c.sz)+.155,c.sz-.01),1,'wolle',lambda u,v:mul('#cfc5b0',.75+.3*noise(u*12,v*8)),20,lambda d:Vector((d.x*.14*(1-.5*max(0,-d.z)),d.y*.055,d.z*(.10+.05*max(0,-d.z)))))
    for s in 'LR': aermel(c,s,'wolle','#d9d0bd',(.080,.082,.086),.86,w_ende=.088); unterarm(c,s,(.043,.030))
    haende(c); kopf(c,breit=.95,kiefer=.03,kinn=(.27,.18,.18),wange=1.30,braue=.7,nase=(.110,.105,.092),nz=-.17,ex=.35,ez=.04,er=.160,auf=(25,27),kipp=-2,weit=60,iris=('#7a5a34','#352212'),mund=.21,mz=-.49,lachen=.115,lippe=('#b45a4c','#c97a6a'),blush='#dd6a56',bl=1.25,falten=.7,seed=29,hals=.50)
    ohr_rund(c,1.12); brauen(c,'#6a4a30',.050,.28,-.08,.44); H=A(c.H); R=c.R; W('head'); r=random.Random(5)      # Tonsur
    for q in range(3):
        N=(25,23,20)[q]
        for i in range(N):
            a=2*pi*(i+.5*(q%2))/N; fr=cos(a); e0=(.42,.56,.68)[q]; l=.62+.12*r.random() if fr<.45 else .20
            D=lambda a_,e_,k:V(sin(a_)*cos(e_)*(c.g['breit']+.05)*k,-cos(a_)*cos(e_)*k,sin(e_)*1.05*k); locke([tuple(H+R*D(a,e0+.12,1.01)),tuple(H+R*D(a,e0,1.09)),tuple(H+R*D(a+.06*r.random(),e0-l*.5,1.11)),tuple(H+R*D(a+.12*(r.random()-.5),e0-l,1.05))],.125*R*(.9+.3*r.random()),mix('#5c4028','#8a6844',r.random()),mix('#5c4028','#8a6844',r.random()),up=(sin(a),-cos(a),.3),th=.45,n=7,m=7)
    # Buch in der Armbeuge
    W('hand.L'); q=Vector(w+V(-.085,-.065,-.005)); X=Matrix.Rotation(-.18,4,'Z')@Matrix.Rotation(.12,4,'Y'); box=lambda a,b,h:[(-a,-h),(a,-h),(a,h),(-a,h)]; plate(tuple(q),box(.085,0,.115),1,.022,'leinen','#e8dcbc',X); [plate(tuple(q+X@Vector((0,s*.026,0))),box(.094,0,.124),1,.005,'leather','#6d2a22',X) for s in (1,-1)]; plate(tuple(q+X@Vector((-.090,0,0))),box(.006,0,.124),1,.030,'leather','#5a211b',X); [ell(tuple(q+X@Vector((a*.080,-.034,b*.108))),(.013,.004,.013),'messing',GOLD,8) for a in (1,-1) for b in (1,-1)]; plate(tuple(q+X@Vector((0,-.036,0))),[(0,-.045),(.009,-.045),(.009,.008),(.03,.008),(.03,.024),(.009,.024),(.009,.045),(-.009,.045),(-.009,.024),(-.03,.024),(-.03,.008),(-.009,.008),(-.009,-.045)][1:],1,.003,'messing',GOLD,X)
    c.arbeit='lesen'; return c

# =================== TROLL ===================
def grom():
    c=neu('Grom','#7f8a68','#6a5a42',h=2.38,R=.235,hip=.86,sh=.47,dick=2.35,hand=2.35,vor=.23,fx=.21,ua=.56,fa=.53,neck=1.93,sz=1.86,knie=.46); c.krallen=.7; c.nagel='#4d4636'; form(c,(.42,.27,.30),(.375,.27,.24),(.33,.25,.26),hals=.17,bauch=.16,bb=.26); g=V(-.80,-.36,.98); d=U((-.10,-.30,1)); haltung(c,R=dict(p=tuple(g),achse=tuple(d),rs=.052,von=(-.1,1,.2)),L=dict(aus=.22,vor=.12,beug=.22))
    skin=c.skin; hose(c,skin,(.092,.074,.054),'skin',bis=.10); [fuss(c,s,skin,2.35,c.nagel) for s in (1,-1)]
    W(w_rumpf(c)); F=c.F; mu=lambda th,z:F(th,z,.020*sin(3*th)*sin(z*9)+.012*gs(sin(th),.06)*ss(1.1,1.6,z)*-2.5); ru=grid(lambda u,v:mu(2*pi*u,.80+1.16*v),72,40,'skin','#ffffff',True,flip=True); bm=bmesh.new(); bm.from_mesh(ru.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(ru.data); bm.free(); guss=[ru]
    B=Bt(); r=random.Random(4)     # Steinplatten und Warzen
    for i in range(46): th=pi+(r.random()-.5)*3.6; z=1.25+.62*r.random(); p=F(th,z,.004); B.ell(p,(.030+.05*r.random(),.022,.026+.04*r.random()),mix('#6c7260','#8f927e',r.random()),7,Matrix.Rotation(th,4,'Z'))
    B.out('stone')
    f=kleid(c,.50,1.10,'leather','#5b4128',.035,.22,.05,8,saum=lambda th:.10*abs(sin(3.5*th+.6))-.05,dick=.02); [flicken(c,f,th,z,.075,cl,.012,'#c9b48a') for th,z,cl in ((.5,.74,'#7c5a34'),(-1.1,.82,'#4a5a44'),(2.6,.75,'#7a3f2e'))]
    [rohr(lambda t,i=i:A(f(2*pi*t,1.085+.022*cos(26*pi*t+i*pi),.02+.022*sin(26*pi*t+i*pi))),.024,'wolle','#a98a55',8,120,closed=True,up=(0,0,1)) for i in range(2)]; W(w_rumpf(c)); p=A(f(.15,1.07,.09)); torus(tuple(p-V(0,0,.09)),.045,.011,'messing',GOLD,'Y',n=22,tw=6); [(lambda q:(tube([q,q-V(0,0,.13)],.010,'eisen',c_,6,3),torus(tuple(q+V(0,0,.022)),.022,.008,'eisen',c_,'Y',n=14,tw=5),plate(tuple(q-V(-.016,0,.115)),[(-1,-1),(1,-1),(1,1),(-1,1)],.014,.005,'eisen',c_)))(p-V((i-1)*.035,.008*i,.155)) for i,c_ in enumerate((EISEN,'#8a6a3a','#6e737b'))]   # Schluessel vom Zollhaus
    for s in 'LR': S,E,w=[A(q) for q in c.arm[s]]; guss+=[rohr([tuple(S+V(-.06 if s=='L' else .06,0,.03)),tuple(S+(E-S)*.3),tuple(E),tuple(E+(w-E)*.35),tuple(w)],curve([(0,.150),(.18,.158),(.45,.108),(.62,.122),(1,.080)]),'skin','#ffffff',18,26),ell(tuple(S+V(0,0,.0)),(.165,.165,.15),'skin','#ffffff',18)]; W('forearm.'+s); [rohr(lambda t,q=q:(E+(w-E)*q)+A(zu(w-E)@Vector((sin(2*pi*t)*(.128-.045*q),cos(2*pi*t)*(.128-.045*q),0))),.014,'wolle','#a98a55',7,30,closed=True,up=tuple(U(w-E))) for q in (.60,.67,.74)]
    W(schulter(c)); fuse(guss,.021,'skin',lambda v:mix(mix(skin,'#a9a884',.5*max(0,-v.y*3)*ss(1.9,1.2,v.z)*(abs(v.x)<.36)),'#55604a',.42*noise(v.x*17+v.y*9,v.z*17,v.y*8)),4,.45)
    haende(c); kopf(c,breit=.98,kiefer=-.10,kinn=(.42,.24,.22),kinnv=.16,wange=1.15,braue=2.1,nase=(.215,.19,.165),nz=-.10,nv=.10,haken=.4,ex=.37,ez=.13,er=.125,auf=(30,30),kipp=-6,weit=64,iris=('#e0a83a','#7a3f10'),weiss='#efe4c0',mund=.42,mz=-.47,lachen=-.05,lippe=('#5c5a44','#6f6c52'),lippe_d=1.2,blush='#8f6a4a',bl=.7,falten=1.1,seed=31,hals=.72,iw=36)
    ohr_spitz(c,.62,.26,.10,.35,haeng=.4,kerbe=True); brauen(c,'#3f4a2a',.085,.40,.30,.50,busch=1); H=A(c.H); R=c.R; W('head')
    for s in (1,-1): p=A(on(c,s*.30,-.50,.02)); locke([tuple(p-V(0,-.012,.02)),tuple(p+V(s*.004,-.018,.022)),tuple(p+V(s*.012,-.020,.058))],.0165,'#efe2bd','#fff6dc',mat='nail',n=9,m=8,base=1,peak=.2,ril=0)
    B=Bt(); r=random.Random(9); W('head')     # Moosschopf und Moos auf den Schultern
    for i in range(170):
        a=2*pi*r.random(); e=.62+.9*r.random(); 
        if cos(a)>.35 and e<.95: continue
        n_=U((sin(a)*cos(e),-cos(a)*cos(e),sin(e))); p=H+R*n_*V(.99,.95,1.03); B.blatt(p,n_,V(.4*sin(i),.6+.3*cos(i*2),-.4*r.random()),.10+.05*r.random(),mix('#3b5a22','#8aa83c',r.random()),.35,.3)
    B.out('moss'); W(w_rumpf(c))
    for i in range(230):
        s=1 if i%2 else -1; t=r.random(); p=V(s*(.16+.42*t),.03+.22*(r.random()-.45),c.sz+.105-.14*t*t); B.blatt(p,(s*.3*t,.1,1),(s*(.5+r.random()),r.random()-.5,-.4),.085+.05*r.random(),mix('#35521f','#8aa83c',r.random()),.35,.32)
    B.out('moss')
    def pilz(p,n_,s,cap): p,n_=V(*p),U(n_); tube([p-n_*.3*s,p+n_*.8*s],lambda t:s*(.26-.06*t),'cloth','#efe3c8',7,3); q=Vector(p+n_*.75*s); X=zu(n_); ell(q,1,'gloss',cap,14,lambda e:Vector((e.x*s*.75,e.y*s*.75,max(-.12,e.z)*s*.62)),X); B.ell(p,s*.01,'#ffffff',4); [B.ell(A(q+X@Vector((sin(k*1.6)*.42*s,-cos(k*1.6)*.42*s,.47*s))),s*.11,'#fff6e6',6) for k in range(4)]
    for p,n_,s,cl in (((.42,.02,c.sz+.075),(.5,-.2,1),.085,'#c8432c'),((.50,-.04,c.sz+.03),(.8,-.4,.8),.055,'#d9772c'),((-.38,.10,c.sz+.09),(-.3,.1,1),.070,'#c8432c')): pilz(p,n_,s,cl)
    B.out('cloth')
    # Baumstamm als Keule
    W('hand.R'); ke=lambda t:g-d*.52+d*1.50*t; rohr(ke,lambda t,a:(.047+.075*ss(.45,.95,t))*(1+.07*sin(3*a+9*t)+.05*sin(7*a+4*t))*(1-.35*ss(.96,1,t)),'wood',lambda t,a:mix('#6b4a2c','#3a2716',.5+.5*sin(7*a+4*t)),20,34); [tube([ke(t)+u*.05,ke(t)+u*l],lambda q:.030*(1-.45*q),'wood','#5a3d24',8,5) for t,u,l in ((.72,U((-1,-.2,.5)),.19),(.86,U((.8,-.6,.4)),.17),(.80,U((.1,1,.3)),.16))]
    for i in range(16): a=i*2.4; u=U((cos(a),sin(a),.2)); B.blatt(ke(.90+.09*r.random())+u*.10,u,(cos(a)*.3,sin(a)*.3,1),.10,mix('#4f7a2a','#9abf4a',r.random()),.2)
    B.out('moss'); [torus(tuple(ke(t)),.056,.012,'eisen',EISEN,rot=zu(d),n=22,tw=6) for t in (.20,.46)]; c.arbeit='kratzen'; return c

# =================== FEE ===================
def funkel():
    c=neu('Funkel','#f3cbb4','#e58a8a',h=1.52,R=.150,hip=.76,sh=.128,dick=.70,hand=.78,fx=.055); form(c,(.106,.072,.074),(.080,.060,.058),(.112,.078,.088),busen=.014); haltung(c,L=dict(aus=.42,vor=.0,beug=.10),R=dict(aus=.42,vor=.12,beug=.45))
    hose(c,'#8fb27a',(.100,.070,.058),bis=.12); [fuss(c,s,c.skin,.74,'#f0c8c0') for s in (1,-1)]
    f=kleid(c,.70,c.sz-.035,'cloth','#8a5cc0',.010,.10,.02,7,schmutz=0); W(w_rumpf(c,.6)); r=random.Random(3)
    for q,(N,z0,L,wt,cl) in enumerate(((9,.86,.36,.62,'#b77fe0'),(8,.88,.29,.50,'#d79bf0'),(7,.90,.20,.36,'#f3c0f2'))):    # Bluetenrock
        for i in range(N):
            a=2*pi*(i+.5*q)/N; br=.62*2*pi/N*1.25
            def bl(u,v,a=a): t=v; w_=br*(.55+.62*sin(pi*min(1,.18+t*.78))); th=a+(2*u-1)*w_*(1-.62*ss(.72,1,t)); z=z0-L*(t-.10*t*(2*u-1)**2); p=A(c.F(th,max(z,c.J['hip']),.018+.010*(2-q)*0+.012*(3-q)*.5)); o=V(sin(th),-cos(th),0); return tuple(V(p[0],p[1],z)+o*(wt*L*t**1.25*.62-.018*(1-(2*u-1)**2)*sin(pi*t)))
            grid(bl,8,9,'cloth',lambda u,v,cl=cl:mix(mul(cl,.72+.2*(1-abs(2*u-1))),'#fff0fb',.7*ss(.55,1,v)),solid=.005)
    W(w_rumpf(c)); B=Bt()
    for i in range(12): a=2*pi*i/12; B.blatt(c.F(a,c.sz-.045,.024),(sin(a),-cos(a),.25),(sin(a)*.4,-cos(a)*.4,-1),.085,mix('#5f9a4a','#a8d070',r.random()),.10,.36)
    for i in range(14): a=2*pi*i/14; B.blatt(c.F(a,.89,.034),(sin(a),-cos(a),.3),(sin(a)*.5,-cos(a)*.5,1 if i%2 else -1),.070,mix('#5f9a4a','#a8d070',r.random()),.10,.36)
    B.out('cloth')
    W(schulter(c)); guss=[ell((0,c.cy(c.sz),c.sz-.012),1,'skin','#ffffff',24,lambda d:Vector((d.x*c.sh*1.02,d.y*.058,d.z*.052))),rohr([(0,c.cy(c.sz),c.sz-.03),(0,c.cy(c.J['neck']),c.J['neck']+.02)],lambda t:.062-.018*t,'skin','#ffffff',12,5)]
    for s in 'LR': S,E,w=[A(p) for p in c.arm[s]]; guss.append(rohr([tuple(S+V(-.02 if s=='L' else .02,0,.006)),tuple(S+(E-S)*.15),tuple(E),tuple(w)],curve([(0,.034),(.1,.038),(.5,.029),(.62,.028),(1,.021)]),'skin','#ffffff',12,20))
    fuse(guss,.0085,'skin',lambda v:mix(c.skin,c.rot,.18*noise(v.x*30,v.z*30)),5,.6)
    for s in 'LR': W(w_arm(c,s)); S,E,w=[A(p) for p in c.arm[s]]; B=Bt(); T=U(w-E); X=zu(T); [B.blatt(w-T*.03+A(X@Vector((cos(a)*.022,sin(a)*.022,0))),A(X@Vector((cos(a),sin(a),0))),-T,.05,'#8fc05f',.2,.4) for a in np.linspace(0,2*pi,7)[:-1]]; B.out('cloth')
    haende(c); kopf(c,breit=.88,kiefer=.20,kinn=(.17,.14,.13),wange=1.05,braue=.3,nase=(.065,.075,.060),nz=-.19,ex=.355,ez=.0,er=.215,auf=(35,29),kipp=7,weit=67,iris=('#8f6ae0','#3b2380'),mund=.15,mz=-.50,lachen=.09,lippe=('#d0626c','#e58f90'),lippe_d=1.1,blush='#ee8f92',bl=1.0,sprossen=24,seed=37,hals=.30,wd=1.7,iw=36)
    ohr_spitz(c,.85,.19,.55,.45); brauen(c,'#b8609a',.036,.29,.10,.42); haar_kurz(c,'#d96aa8','#ffc2e2',.80,14,.52,.45,-.6); H=A(c.H); R=c.R; c.hs=[H+R*V(0,-.2,z) for z in (.7,.9,1.3,1.7)]
    for s in (1,-1): W('hat1' if s>0 else 'hat2'); q=[H+R*V(s*.18,-.55,.85),H+R*V(s*.30,-.75,1.35),H+R*V(s*.55,-1.0,1.60)]; rohr([tuple(p) for p in q],.0055,'wood','#6f9a4a',6,14); ell(tuple(q[2]),R*.085,glow('#ffe07a',1.),'#ffe07a',12)
    W('head'); B=Bt(); 
    for i in range(9): a=-1.5+3.0*i/8; p=H+R*V(sin(a)*.97,-cos(a)*.98,.60+.10*cos(a)); [B.ell(p+R*.075*V(cos(k*1.257)*cos(a),cos(k*1.257)*sin(a),sin(k*1.257)),R*.062,('#ffffff','#ffd6ee','#fff0a8')[i%3],7) for k in range(5)]; B.ell(p+R*.05*V(sin(a),-cos(a),0),R*.045,'#f0b838',7)
    B.out('cloth')
    # Fluegel: Aederchen und Haut leuchten ein wenig
    for s in (1,-1):
        W('fluegel.'+('L' if s>0 else 'R')); b=V(s*.022,.075,1.16)
        for (L,B_,an,ro) in ((.66,.24,.85,'#8fe3ff'),(.44,.19,-.35,'#c9a6ff')):
            d=U((s*cos(an),.28,sin(an))); x=U(np.cross(d,(0,1,.1)))*s; pr=lambda t:B_*(sin(pi*min(1,t**.75))**.7*(.35+.85*t)); fl=lambda u,v:tuple(b+d*L*u+x*pr(u)*(2*v-1)*(1 if v>.5 else .8)+V(0,.03*sin(pi*u),0)+d*.03*sin(9*v)*u)
            G.mats['fluegel']=G.mats.get('fluegel') or fluegelstoff(); grid(fl,16,10,'fluegel',lambda u,v:mix(mix('#eafcff',ro,ss(0,.8,u)),'#ff9ee0',.55*ss(.7,1,u)+.3*abs(2*v-1)**3),solid=.003); [rohr([fl(t,.5+(q-.5)*min(1,t*1.4)) for t in np.linspace(.02,.94,8)],lambda t:.0052*(1-.7*t),glow('#fff3c0',.8),'#fff3c0',5,14) for q in (.12,.34,.5,.68,.9)]; rohr([fl(t,1.) for t in np.linspace(.0,1,14)]+[fl(t,0.) for t in np.linspace(.97,0,14)],.0042,glow('#fff3c0',.8),'#fff3c0',5,54)
    c.fluegel=1.16; c.arbeit='drehen'; return c
def fluegelstoff():
    m=G.mats['gloss'].copy(); m.name='glow_fluegel'; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); k=next(x for x in m.node_tree.nodes if x.type=='VERTEX_COLOR'); m.node_tree.links.new(k.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.4; return m
ALLE=['liora','faelan','krix','nubbi','borgrim','dagna','hanne','jupp','wido','anselm','grom','funkel']
