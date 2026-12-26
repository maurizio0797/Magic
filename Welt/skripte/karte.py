"""Karte von Rheine: Gelaende, Ems, Strassen, Haeuser, Baeume, Lampen, Orte.  x = Osten, z = Sueden, y = hoch.
Schreibt hoehe.bin, boden1.webp (Pflaster, Weg, Wald), boden2.webp (Schatten, Gras, Farbton), welt.json"""
import sys,json,math,random
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw
from haeuser import LISTE
from orte import BR
W=800; HN=513; SN=1024; r=random.Random(48429); pi=math.pi
ziel=sys.argv[1]; info=json.load(open(f'{ziel}/bauten.json'))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rauschen(n,beta,seed,hi=60):
    f=np.fft.fftfreq(n)*n; q=np.hypot(*np.meshgrid(f,f)); a=np.where((q>=1)&(q<=hi),1/np.maximum(q,1)**beta,0); z=np.real(np.fft.ifft2(np.fft.fft2(np.random.RandomState(seed).randn(n,n))*a)); return z/z.std()
# ---- Ems, fliesst von Sueden nach Norden
fl=np.array([(20,470),(28,400),(58,320),(88,240),(93,170),(82,115),(70,70),(62,22),(66,-30),(72,-90),(60,-160),(28,-235),(-6,-310),(-10,-380),(14,-470)],float)
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(fl,axis=0),axis=1))]; cs=CubicSpline(s,fl); FS=np.linspace(0,s[-1],320); FP=cs(FS); WEHR_Z=22; BR_Z=70
breite=15.5+2.2*np.sin(FS*.021)+1.4*np.sin(FS*.047+1); breite=np.where(np.abs(FP[:,1]-45)<45,16,breite); OBEN,UNTEN=-.9,-2.5
pegel=np.where(FP[:,1]>WEHR_Z,OBEN,UNTEN)
ftree=cKDTree(FP)
fx=lambda z: float(FP[np.argmin(np.abs(FP[:,1]-z)),0])
# ---- Orte: Name, Stelle, Drehung, Umkreis, Leuchtstein (x,z,Farbe)
ORTE=[('Marktplatz','Das Herz der Altstadt',-22,48,34,(-40,37),'#ffd27a'),('Stadtkirche St. Dionysius','Auf dem Kalkfelsen über der Ems',10,-6,30,(24,17),'#8fb4ff'),('Nepomukbrücke','Der Heilige wacht über die Ems',70,70,27,(107,83),'#7fe6ff'),
 ('Emsmühle am Wehr','Das Rad steht niemals still',84,24,22,(100,12),'#6ff0c8'),('Falkenhof','Hier fing Rheine an, vor über 1100 Jahren',30,132,26,(35,137),'#ffb06a'),('St.-Antonius-Basilika','Der höchste Turm weit und breit',190,60,46,(160,44),'#ff9ec8'),
 ('Saline Gottesgabe','Salzwasser rieselt durch Schwarzdorn',-118,-200,36,(-112,-184),'#a8f4ff'),('Kloster Bentlage','Stille Höfe zwischen Wald und Ems',-62,-306,36,(-60,-298),'#c9a4ff'),('Alter Zauberbaum','Er war schon da, bevor es Rheine gab',-196,-72,30,(-184,-60),'#7dffcf'),('Waldhügel','Von oben siehst du die ganze Stadt',-196,236,30,(-196,232),'#fff0a0')]
PORTAL=(-268,126)
# ---- Strassen
P='pflaster';G='weg'
STR=[('Emsstraße',P,7.4,[(4,58),(24,66),(45,70)]),('Osnabrücker Straße',P,8,[(95,70),(118,69),(140,64),(166,60)]),('Münsterstraße',P,7,[(-20,62),(-15,96),(-8,140),(-8,190)]),('Tiefe Straße',P,5.6,[(-14,104),(8,107),(32,109),(54,112),(56,132)]),
 ('Marktstraße',P,6.4,[(-42,30),(-51,2),(-62,-38),(-72,-74)]),('Matthiasstraße',P,6.4,[(-46,50),(-78,54),(-108,60)]),('Kirchplatz',P,8,[(-4,30),(-2,20),(14,15),(34,14)]),('Mühlenstraße',P,5.6,[(98,70),(101,42),(99,12),(96,-30)]),('Falkenhofgasse',P,5,[(44.5,132),(58,132)]),
 ('Salzbergener Straße',G,5,[(-72,-74),(-84,-110),(-98,-150),(-94,-178),(-78,-215),(-66,-250),(-60,-292)]),('Weg nach Süden',G,5,[(-8,190),(-18,240),(-40,300),(-52,400)]),('Weg zum Tor',G,4.6,[(-108,60),(-150,72),(-205,102),(-262,126)]),('Waldweg',G,4,[(-66,-52),(-112,-46),(-150,-62),(-190,-72)]),
 ('Hügelweg',G,4,[(-8,186),(-70,196),(-124,214),(-150,250),(-188,262),(-206,240),(-194,231)]),('Auenweg',G,4,[(96,-30),(108,-80),(128,-140),(170,-190),(250,-210)]),('Kirschweg',G,4,[(104,-62),(150,-58),(196,-66)]),('Ostweg',G,4.4,[(166,60),(172,20),(190,-10),(196,-60)]),('Salinenpfad',G,3.4,[(-96,-168),(-118,-186),(-140,-196)])]
def weich(p,schritt=1.5):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    f=CubicSpline(d,p) if len(p)>2 else (lambda t:p[0]+(p[1]-p[0])*(np.asarray(t)[:,None]/d[-1])); return f(np.linspace(0,d[-1],max(3,int(d[-1]/schritt))))
up=[p for p in np.c_[FP[:,0]-24.5-np.maximum(0,(FP[:,1]-90)/60)*0,FP[:,1]] if -178<p[1]<178][::14]; STR.append(('Emspromenade',G,3.6,[tuple(p) for p in up]))
SL=[(n,a,b,weich(p)) for n,a,b,p in STR]; allp=np.concatenate([q for *_,q in SL]); allb=np.concatenate([np.full(len(q),b/2) for _,_,b,q in SL]); stree=cKDTree(allp)
MARKT=(-22,48,31,21)
def rechteck(x,z,c): return np.maximum(np.abs(x-c[0])-c[2],np.abs(z-c[1])-c[3])
# ---- Hoehe
def gitter(n): a=np.linspace(-W/2,W/2,n); return np.meshgrid(a,a)
X,Z=gitter(HN); pts=np.c_[X.ravel(),Z.ravel()]
n1=rauschen(HN,2.1,3,30); n2=rauschen(HN,1.5,4,70); n3=rauschen(HN,2.0,8,12)
stadt=ss(1.0,.55,np.hypot((X-30)/205,(Z-45)/165)); R=np.maximum(np.abs(X),np.abs(Z))*.55+np.hypot(X,Z)*.45
land=1.6+(2.6*n1+.35*n2)*(1-stadt*.93)*.75+1.2*(1-stadt); land+=ss(300,400,R)*(26+9*n3+2*n2)
hug=np.exp(-(((X+196)/62)**2+((Z-236)/50)**2)); land+=30*hug**1.15; hy=None
land+=1.7*np.exp(-(((X-10)/34)**2+((Z+8)/22)**2)**1.6)            # Kalkfelsen der Kirche
def platt(land,x,z,rad,rand=14,y=None):
    d=np.hypot(X-x,Z-z); m=d<rad*.6; y=land[m].mean() if y is None else y; k=ss(rad+rand,rad,d); return land*(1-k)+y*k
for x,z,rad in ((-118,-202,32),(-62,-308,34),(-196,-72,16),(PORTAL[0],PORTAL[1],13),(-196,234,11),(196,60,42),(30,132,24),(86,24,14)): land=platt(land,x,z,rad)
d,i=stree.query(pts); d=d.reshape(X.shape); sb=allb[i].reshape(X.shape)          # Wege glaetten das Gelaende
gl=gaussian_filter(land,4.5); k=ss(7,1,d-sb); land=land*(1-k)+gl*k
fd,fi=ftree.query(pts); fd=fd.reshape(X.shape); fw=breite[fi].reshape(X.shape); fp=np.where(Z>WEHR_Z,OBEN,UNTEN)
ufer=ss(fw-3.5,fw+8.5,fd+.8*n2); bett=fp-2.9+.4*n2; land=np.minimum(land,land*1); H=bett*(1-ufer)+land*ufer
# Muehle steht mit den Fuessen im Wasser; Ufer unter der Bruecke
def hoehe(x,z):
    u=(np.asarray(x,float)/W+.5)*(HN-1); v=(np.asarray(z,float)/W+.5)*(HN-1); a=np.clip(np.floor(u).astype(int),0,HN-2); b=np.clip(np.floor(v).astype(int),0,HN-2); p=np.clip(u-a,0,1);q=np.clip(v-b,0,1); return (H[b,a]*(1-p)+H[b,a+1]*p)*(1-q)+(H[b+1,a]*(1-p)+H[b+1,a+1]*p)*q
OFF,SC=-20.,100.; Hq=np.round((H-OFF)/SC*65535).clip(0,65535).astype('<u2'); Hq.tofile(f'{ziel}/hoehe.bin'); H=Hq/65535*SC+OFF
# ---- Bauwerke setzen
INST={}; BOX=[]; LIC=[]; RAUCH=[]; belegt=[]   # belegt: gedrehte Rechtecke
def ecken(b): x,z,hx_,hz,a=b; c,s=math.cos(a),math.sin(a); return [(x+c*u*hx_+s*v*hz,z-s*u*hx_+c*v*hz) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
def schnitt(a,b,rand=0):
    if math.hypot(a[0]-b[0],a[1]-b[1])>math.hypot(a[2],a[3])+math.hypot(b[2],b[3])+rand: return False
    A=ecken((a[0],a[1],a[2]+rand,a[3]+rand,a[4])); B=ecken(b)
    for w in (a[4],a[4]+pi/2,b[4],b[4]+pi/2):
        n=(math.cos(w),-math.sin(w)); p=[q[0]*n[0]+q[1]*n[1] for q in A]; q=[k[0]*n[0]+k[1]*n[1] for k in B]
        if max(p)<min(q) or max(q)<min(p): return False
    return True
def setze(name,x,z,a=0,y=None,s=1,ton=(1,1,1),fest=True,unten=False,sperre=None):
    I=info.get(name,{}); c,si=math.cos(a),math.sin(a); L=lambda u,v:(x+s*(c*u+si*v),z+s*(-si*u+c*v))
    if y is None:
        if unten and I.get('box'): b=I['box'][0]; q=[L(b[0]+e*b[2],b[1]+f*b[3]) for e in (-1,1) for f in (-1,1)]; y=min(float(hoehe(*k)) for k in q)+.05
        else: y=float(hoehe(x,z))
    INST.setdefault(name,[]).append([round(x,2),round(y,2),round(z,2),round(a,3),round(s,3),*[round(t,3) for t in ton]])
    if fest:
        for bx,bz,hx_,hz,h in I.get('box',[]): p=L(bx,bz); BOX.append([round(p[0],2),round(p[1],2),round(hx_*s,2),round(hz*s,2),round(a,3),round(y+h*s,1)]); belegt.append((p[0],p[1],hx_*s,hz*s,a))
    for lx,ly,lz,f,k_,rad in I.get('licht',[]):
        p=L(lx,lz); LIC.append([round(p[0],1),round(p[1],1),f,k_,rad*s])
    for lx,ly,lz in I.get('rauch',[]): p=L(lx,lz); RAUCH.append([round(p[0],2),round(y+ly*s,2),round(p[1],2)])
    return y
O={}
O['dionysius']=setze('dionysius',12,-9,0,y=float(hoehe(12,-9))-.25); setze('basilika',200,60,0,y=float(hoehe(196,60))-.15); setze('falkenhof',30,132,0,y=float(hoehe(30,132))-.05); setze('bentlage',-62,-310,0,y=float(hoehe(-62,-308))-.05); setze('gradierwerk',-122,-204,.12,y=float(hoehe(-118,-202))-.1)
mx=fx(26)+16+6.2; my=1.2; setze('muehle',mx,27,0,y=my); RADP=[mx-5.5-1.35,OBEN+1.6,27]; setze('muehlrad',RADP[0],RADP[2],pi/2,y=RADP[1],fest=False)
BY=1.55; setze('bruecke',70,BR_Z,0,y=BY,fest=False); setze('wehr',fx(WEHR_Z),WEHR_Z,.12,y=OBEN-.25,fest=False)
brx,brz=-22,50; setze('brunnen',brx,brz); setze('portal',PORTAL[0],PORTAL[1],pi/2)
ZB=(-200,-76); setze('zauberbaum',*ZB,.4,s=1.15); [LIC.append([ZB[0]+9*math.cos(a),ZB[1]+9*math.sin(a),'#5fe8d0',.9,11]) for a in np.linspace(0,5.2,5)]
STEINE=[]
for n,t,x,z,rad,(sx,sz),f in ORTE: y=setze('steinsockel',sx,sz); STEINE.append([sx,round(y+.45,2),sz,f])
INSELN=[('insel1',118,60,-62,.4,1),('insel2',-92,44,112,1.2,1),('insel3',34,38,-128,2,1.1),('insel3',150,46,-20,.6,.9),('insel2',228,74,176,2.6,1.3),('insel3',-60,58,-70,1,1),('insel1',-250,72,-210,2.1,.9),('insel3',-150,40,20,.3,.8),('insel2',30,66,300,.8,1.2),('insel3',10,30,215,.2,.8)]
INST_INS=[]
for n,x,y,z,a,s_ in INSELN: INST_INS.append([n,x,y,z,a,s_])
def frei(b,rand=.35):
    if any(schnitt(b,q,rand) for q in belegt): return False
    e=np.array(ecken(b)+[((p[0]+q[0])/2,(p[1]+q[1])/2) for p,q in zip(ecken(b),ecken(b)[1:]+ecken(b)[:1])]); d,i=stree.query(e)
    if (d<allb[i]+.25).any() or (ftree.query(e)[0]<24.5).any(): return False
    if (rechteck(e[:,0],e[:,1],MARKT)<-.2).any(): return False
    return not any(math.hypot(b[0]-o[5][0],b[1]-o[5][1])<max(b[2],b[3])+3.4 for o in ORTE) and not (math.hypot(b[0]-168,b[1]-60)<24)
TON=[(1,1,1),(1,.93,.82),(.94,.86,.74),(.95,.80,.72),(.86,.92,.82),(.82,.89,.96),(1,.88,.62),(.98,.84,.84)]
nH=0; letzt=[]
def haus(x,z,a,auswahl=None,tiefe=True):
    """versucht verschiedene Haeuser an dieser Stelle; (x,z) = Mitte der Hausfront"""
    global nH
    w=auswahl or [h['name'] for h in LISTE]; w=[q for q in w if q not in letzt[-2:]] or w; r.shuffle(w)
    for n in w:
        b=info[n]['box'][0]; hx_,hz=b[2],b[3]; c=(x-math.sin(a)*hz,z-math.cos(a)*hz); q=(c[0],c[1],hx_,hz,a)
        if frei(q): setze(n,c[0],c[1],a,unten=True,ton=r.choice(TON),s=1); letzt.append(n); nH+=1; return hx_
    return None
STADTH=['haus1','haus2','haus3','haus4','haus5','haus6','haus7','haus8']
# Markt: Haeuser schauen zum Brunnen
mxx,mz,mhx,mhz=MARKT
def reihe(p,q,a,aus,start=0,lueck=.55):
    p,q=np.array(p,float),np.array(q,float); L_=np.linalg.norm(q-p); u=(q-p)/L_; t=start
    while t<L_-3:
        ok=None
        for v in (3.4,3.9,4.4,4.9):
            c=p+u*(t+v); ok=haus(c[0],c[1],a+r.uniform(-.03,.03),list(aus))
            if ok: t+=v+ok+lueck; break
        if not ok: t+=1.2
reihe((mxx-mhx-.6,mz-mhz+2),(mxx-mhx-.6,mz+mhz+4),pi/2,STADTH); reihe((mxx-mhx+2,mz+mhz+.6),(mxx+mhx+4,mz+mhz+.6),pi,STADTH); reihe((mxx+mhx+.6,mz-mhz-2),(mxx+mhx+.6,mz+mhz+3),-pi/2,STADTH); reihe((mxx-mhx-2,mz-mhz-.6),(mxx-6,mz-mhz-.6),0,STADTH)
for n,art,b,q in SL:
    if art!=P or n in('Kirchplatz','Falkenhofgasse'): continue
    aus=STADTH if n!='Mühlenstraße' else STADTH+['haus9','haus10']
    for s_ in (1,-1):
        i=2; 
        while i<len(q)-2:
            t=q[i+1]-q[i-1]; t/=np.linalg.norm(t); nn=np.array([t[1],-t[0]])*s_; c=q[i]+nn*(b/2+.55); a=math.atan2(-nn[0],-nn[1]); ok=haus(c[0],c[1],a+r.uniform(-.04,.04),list(aus)); i+=int((ok*2 if ok else 1.5)/1.5)+(r.random()<.25 and ok is not None)
for n,cnt in (('Salzbergener Straße',7),('Weg nach Süden',4),('Weg zum Tor',4),('Ostweg',3),('Hügelweg',3)):
    q=next(k for k in SL if k[0]==n); 
    for k in range(cnt): i=int(len(q[3])*(k+.6)/(cnt+1)); s_=1 if k%2 else -1; t=q[3][i+1]-q[3][i-1]; t/=np.linalg.norm(t); nn=np.array([t[1],-t[0]])*s_; c=q[3][i]+nn*(q[2]/2+3+r.random()*3); haus(c[0],c[1],math.atan2(-nn[0],-nn[1])+r.uniform(-.2,.2),['haus9','haus10','haus1','haus8'])
# zweite Reihe hinter den Strassen fuellt die Altstadt
for k in range(1400):
    x,z=r.uniform(-105,56),r.uniform(-40,185); 
    if not(9.5<stree.query((x,z))[0]<26) or nH>104: continue
    d,i=stree.query((x,z)); v=allp[i]-[x,z]; haus(x,z,math.atan2(v[0],v[1])+r.uniform(-.1,.1),STADTH+['haus9','haus10'])
# ---- Lampen, Kleinkram
def ok_klein(x,z,rad=.6,weg=True): 
    return not any(schnitt((x,z,rad,rad,0),q,.1) for q in belegt if abs(q[0]-x)<30 and abs(q[1]-z)<30) and ftree.query((x,z))[0]>17.5
for n,art,b,q in SL:
    sch=11 if art==P else 17 if n=='Emspromenade' else 26
    for j,i in enumerate(range(4,len(q)-2,int(sch/1.5))):
        s_=1 if j%2 else -1; t=q[min(i+1,len(q)-1)]-q[i-1]; t/=np.linalg.norm(t); c=q[i]+np.array([t[1],-t[0]])*s_*(b/2-.35 if art==P else b/2+.5)
        if ok_klein(*c,.3) and rechteck(c[0],c[1],MARKT)>1: setze('laterne',c[0],c[1],r.random()*6)
for x,z in ((-48,32),(-48,64),(4,64),(4,32),(-34,58),(-10,58),(-34,41),(-10,41),(176-22,48),(154,72),(-20,14),(-8,14)): setze('laterne',x,z,0) if ok_klein(x,z,.3) else 0
for k,(x,z,a) in enumerate(((-33,64,pi),(-27.5,65,pi+.1),(-3,57,-1.7),(-4,51,-1.5),(-45,56,1.7),(-44,50.5,1.5),(-14,34,.2),(-20,33.4,-.1))): setze(f'stand{k%3+1}',x,z,a) if ok_klein(x,z,1.3) else 0
for x,z,a in ((-30,46,pi/2),(-14,46,-pi/2),(-26,57,pi),(28,20,0),(160,54,pi/2),(160,68,pi/2),(-190,226,.3),(-201,230,.8),(-60,-286,0),(-104,-186,3)): setze('bank',x,z,a) if ok_klein(x,z,.9) else 0
q=next(k for k in SL if k[0]=='Emspromenade')[3]
for i in range(10,len(q)-4,22): setze('bank',q[i][0]-2.6,q[i][1],pi/2) if ok_klein(q[i][0]-2.6,q[i][1],.9) else 0
for b in [b for b in belegt if b[2]<5.2 and b[3]>3.5 and b[3]<6][:90]:   # Faesser und Kisten neben Hauswaenden
    if r.random()<.65:
        s_=r.choice([-1,1]); u=r.uniform(.45,.95)*b[2]*s_; v=b[3]+.55; c,si=math.cos(b[4]),math.sin(b[4]); x,z=b[0]+c*u+si*v,b[1]-si*u+c*v; n=r.choice(['fass','fass','kisten'])
        if ok_klein(x,z,.35): setze(n,x,z,b[4]+r.uniform(-.3,.3)); 
for x,z,a in ((-46,24,.4),(-66,-46,2),(-104,64,1),(-8,182,0),(108,-56,1.2),(-92,-164,2.6),(48,64,0)): setze('wegweiser',x,z,a) if ok_klein(x,z,.3) else 0
# ---- Bodenkarten
sx,sz=gitter(SN); sp=np.c_[sx.ravel(),sz.ravel()]; d,i=stree.query(sp); art=np.concatenate([np.full(len(q),a==P) for _,a,_,q in SL])
nb=rauschen(SN,1.4,21,160); nw=rauschen(SN,1.9,22,24); rand_=ss(.9,-.9,d.reshape(sx.shape)-allb[i].reshape(sx.shape)+.55*nb*.8); pf=np.zeros_like(sx); wg=np.zeros_like(sx)
for a,q,kk in ((True,'pf',0),(False,'wg',0)):
    M=cKDTree(allp[art==a]); dd,ii=M.query(sp); v=ss(.9,-.9,(dd-allb[art==a][ii]).reshape(sx.shape)+.45*nb); 
    if a: pf=v
    else: wg=v
pf=np.maximum(pf,ss(1.2,-.6,rechteck(sx,sz,(MARKT[0],MARKT[1],MARKT[2]+1,MARKT[3]+1))+.4*nb)); pf=np.maximum(pf,ss(17.5,15.5,np.hypot(sx-164,sz-60)+.5*nb)); pf=np.maximum(pf,ss(1,-1,rechteck(sx,sz,(6,6,34,18))+.5*nb)*ss(-2,0,sz+8))
pf=np.maximum(pf,ss(.8,-.8,rechteck(sx,sz,(35,132,9,7.5))+.4*nb)); pf=np.maximum(pf,.9*ss(1,-1,rechteck(sx,sz,(-60,-300,13,12))+.8*nb)); 
im=Image.new('L',(SN,SN)); dr=ImageDraw.Draw(im); U=lambda x:(x/W+.5)*(SN-1)
for b in belegt:
    if b[2]>1: dr.polygon([(U(x),U(z)) for x,z in ecken((b[0],b[1],b[2]+.3,b[3]+.3,b[4]))],fill=255)
fuss=np.asarray(im,float)/255; ao=1-np.clip(gaussian_filter(fuss,1.6)*.75+gaussian_filter(fuss,4.5)*.55,0,.72); altstadt=np.clip(gaussian_filter(fuss,9)*2.6,0,1); wg=np.maximum(wg,altstadt*.8*(1-pf)*ss(.2,.8,altstadt+.12*nb)); 
wald=ss(.05,.75,nw+1.5*ss(-120,-260,sx)+1.0*ss(260,380,np.hypot(sx,sz))-1.2-3*ss(1,.7,np.hypot((sx-30)/170,(sz-50)/150)))
for x,z,rad in ((-118,-200,38),(-62,-306,38),(-196,-72,27),(*PORTAL,18),(-196,236,34),(190,-66,40)): wald*=ss(rad*.8,rad*1.25,np.hypot(sx-x,sz-z)+2*nb)
hs=hoehe(sx,sz); gy,gx=np.gradient(hs,W/(SN-1)); steil=ss(.55,1.1,np.hypot(gx,gy)); was=np.where(sz>WEHR_Z,OBEN,UNTEN); nass=ss(was+.5,was-.1,hs)
wg=np.maximum(wg*(1-pf),nass*.9); fels=np.maximum(wald*(1-pf)*(1-wg),steil*.9*(1-pf)); gr=np.clip((1-pf*1.4-wg*1.3-fuss*3)*ss(was+.25,was+.9,hs)*(1-steil),0,1)*(1-.35*wald); gr*=ss(.0,.35,ao)
u8=lambda a:(np.clip(a,0,1)*255+.5).astype('u1')
Image.fromarray(np.dstack([u8(pf),u8(wg),u8(fels)])).save(f'{ziel}/boden1.webp',quality=92,method=6); Image.fromarray(np.dstack([u8(ao),u8(gr),u8(.5+.18*nw+.08*nb)])).save(f'{ziel}/boden2.webp',quality=92,method=6)
probe=lambda F,x,z: float(F[int(np.clip(U(z),0,SN-1)),int(np.clip(U(x),0,SN-1))])
# ---- Pflanzen
baeume=[]; bt=[]
def pflanze(n,x,z,s,ton,rad):
    for a,b,c in baeume[-400:]:
        if (a-x)**2+(b-z)**2<(rad+c)**2: return False
    d,i=stree.query((x,z)); 
    if d<allb[i]+rad*.55 or ftree.query((x,z))[0]<17.5+rad*.6 or probe(pf,x,z)>.3: return False
    if any(schnitt((x,z,rad*.75,rad*.75,0),q,0) for q in belegt if abs(q[0]-x)<40 and abs(q[1]-z)<40) or any(math.hypot(x-o[5][0],z-o[5][1])<4+rad for o in ORTE): return False
    setze(n,x,z,r.uniform(0,6.28),s=s,ton=ton,y=float(hoehe(x,z))-.12,fest=n not in('busch','bluetenbusch')); baeume.append((x,z,rad)); return True
for x,z in ((-47,30),(1,30),(-46,68),(152,40),(152,80),(178,88),(178,32),(20,122),(36,147),(-66,-296),(-54,-300),(-20,22)): pflanze('linde',x,z,r.uniform(.8,1),(1,1,1),1.4)
for k in range(260): x,z=r.gauss(192,26),r.gauss(-68,20); pflanze('kirsche',x,z,r.uniform(.85,1.3),(1,r.uniform(.85,1.1),r.uniform(.9,1.1)),2.7) if math.hypot(x-192,z+68)<42 and len([1 for b in baeume if b[0]>140])<46 else 0
for i in range(6,len(q)-2,9): pflanze('kirsche' if (i//9)%3 else 'linde',q[i][0]-4.2,q[i][1]+r.uniform(-2,2),r.uniform(.85,1.1),(1,1,1),2.2)
nW=0
for k in range(16000):
    x,z=r.uniform(-392,392),r.uniform(-392,392); w=probe(wald,x,z)
    if r.random()>w or nW>880: continue
    t=probe(nw*.0+.5+.25*nb if False else np.clip(.5+.25*nw,0,1),z*.5,x*.5); n=('tanne' if r.random()<.6 else 'tanne2') if t>.52 else r.choice(['eiche','eiche','linde']); g=r.uniform(.82,1.1); nW+=bool(pflanze(n,x,z,r.uniform(.8,1.35),(g*r.uniform(.85,1.05),g,g*r.uniform(.9,1.15)),2.6 if n[0]=='t' else 3.6))
nE=0
for k in range(5000):
    x,z=r.uniform(-330,330),r.uniform(-330,330)
    if nE>95 or probe(wald,x,z)>.2 or math.hypot(x+196,z-236)<26: continue
    nE+=bool(pflanze(r.choice(['linde','eiche','linde','kirsche']),x,z,r.uniform(.75,1.2),(1,r.uniform(.9,1.05),.95),5.5))
nB=0
for k in range(9000):
    x,z=r.uniform(-300,300),r.uniform(-330,330)
    if nB>330: break
    if probe(gr,x,z)<.55 or r.random()>.35+.6*probe(wald,x,z): continue
    nB+=bool(pflanze(r.choice(['busch','busch','bluetenbusch']),x,z,r.uniform(.6,1.25),(1,r.uniform(.9,1.05),1),1.0))
nP=0
for k in range(9000):
    x,z=r.uniform(-330,330),r.uniform(-340,330); w=probe(wald,x,z); zb=math.hypot(x-ZB[0],z-ZB[1])
    if nP>120: break
    if (w>.35 or zb<22) and zb>6 and stree.query((x,z))[0]<34: 
        if pflanze(r.choice(['pilz1','pilz2']),x,z,r.uniform(.7,1.7) if zb<24 else r.uniform(.5,1.2),(1,1,1),.8): nP+=1
nF=0
for k in range(4000):
    x,z=r.uniform(-370,370),r.uniform(-370,370); st=probe(steil,x,z); u=abs(ftree.query((x,z))[0]-18)
    if nF<130 and (st>.3 or u<2.5 or r.random()<.02) and stree.query((x,z))[0]>4 and probe(pf,x,z)<.1 and not any(schnitt((x,z,1,1,0),b,0) for b in belegt if abs(b[0]-x)<30 and abs(b[1]-z)<30): setze(r.choice(['fels1','fels2']),x,z,r.uniform(0,6),s=r.uniform(.5,1.8),y=float(hoehe(x,z))-.2); nF+=1
for i in range(8,60,2): c=next(k for k in SL if k[0]=='Kirschweg')[3][i]; pass
kw=next(k for k in SL if k[0]=='Weg zum Tor')[3]
for i in range(6,len(kw)-24,2): t=kw[i+1]-kw[i]; t/=np.linalg.norm(t); c=kw[i]+np.array([t[1],-t[0]])*3.4; setze('zaun',c[0],c[1],math.atan2(-t[1],t[0]),fest=False) if ok_klein(*c,1.4) and i%14<9 else 0
json.dump(dict(groesse=W,hoehe=[HN,OFF,SC],fluss=[[round(float(v),2) for v in (*p,b,l)] for p,b,l in zip(FP,breite,pegel)][::2],wehr=[round(fx(WEHR_Z),2),WEHR_Z],pegel=[OBEN,UNTEN],bruecke=[70,BY,BR_Z,BR['l'],BR['w']-.9,BR['steig']],rad=RADP,brunnen=[brx,round(float(hoehe(brx,brz)),2),brz],portal=[PORTAL[0],round(float(hoehe(*PORTAL)),2),PORTAL[1]],zauberbaum=[ZB[0],round(float(hoehe(*ZB)),2),ZB[1]],gradierwerk=[-122,round(float(hoehe(-118,-202)),2),-204,.12],
 orte=[dict(name=n,seite={'Marktplatz':'l','Stadtkirche St. Dionysius':'lo','Alter Zauberbaum':'o','Nepomukbrücke':'r','Emsmühle am Wehr':'ro','St.-Antonius-Basilika':'r','Falkenhof':'r'}.get(n,''),text=t,x=x,z=z,r=rad,stein=s_) for (n,t,x,z,rad,_,_),s_ in zip(ORTE,STEINE)],inseln=INST_INS,strassen=[dict(name=n,p=[[round(float(v),1) for v in k] for k in q[::5]],b=b,art=a) for n,a,b,q in SL],inst=INST,box=BOX,licht=[l for l in LIC if l[3]>0],rauch=RAUCH),open(f'{ziel}/welt.json','w'),separators=(',',':'),ensure_ascii=False)
print('Haeuser',nH,'Wald',nW,'Einzelbaeume',nE,'Buesche',nB,'Pilze',nP,'Felsen',nF,'Lampen',len(LIC),'Kaesten',len(BOX),{k:len(v) for k,v in INST.items() if k.startswith('haus') or k in('laterne','kirsche')})
if len(sys.argv)>2:
    im=np.dstack([pf*.6+wald*.0+.25+.2*wg,.45-.2*wald+.1*pf,.25+.4*pf+.5*nass]); im=np.clip(im*(.6+.4*ao[...,None]),0,1); I=Image.fromarray(u8(im)); D=ImageDraw.Draw(I)
    for b in belegt: D.polygon([(U(x),U(z)) for x,z in ecken(b)],fill='#c0402a' if b[2]>2 else '#103010')
    for a in STEINE: D.ellipse([U(a[0])-4,U(a[2])-4,U(a[0])+4,U(a[2])+4],fill=a[3])
    I.save(sys.argv[2])
