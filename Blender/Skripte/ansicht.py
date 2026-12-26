"""Vorschau: python ansicht.py <figur> [ansichten,...] [samples]
Ansichten: vorne seite hinten schraeg gesicht profil handR handL beine stab torso ruecken"""
import sys,importlib; sys.path.insert(0,'.')
from figur import *
from PIL import Image
import os
def light(S):
    S.render.engine='CYCLES'; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=-.1
    w=bpy.data.worlds.new('w'); S.world=w
    try: w.use_nodes=True
    except Exception: pass
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.42,.46,.56,1); bg.inputs[1].default_value=.55
def rig(S,az):
    for o in [o for o in S.objects if o.type in('LIGHT','CAMERA')]: bpy.data.objects.remove(o)
    Rz=Matrix.Rotation(az,4,'Z')
    for loc,e,sz,col in (((-2.2,-3,3.4),170,1.6,(1,.94,.85)),((2.8,-2.2,1.8),60,2.5,(.75,.85,1)),((1.6,2.8,3),190,1.2,(.8,.88,1)),((-2,2.6,2.2),110,1.2,(1,.8,.7))):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new('l',l); p=Rz@Vector(loc); o.location=p; o.rotation_euler=(Vector((0,0,1))-p).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
def shot(S,tgt,size,az,el,res,f,samples):
    """size = sichtbare Hoehe in Metern"""
    rig(S,az); cam=bpy.data.cameras.new('c'); cam.lens=85; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; o=bpy.data.objects.new('c',cam); d=size/2/math.tan(math.atan(12/85)); t=Vector(tgt)
    cam.clip_start=.02
    o.location=t+d*Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el))); o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
    S.render.resolution_x,S.render.resolution_y=res; S.cycles.samples=samples; S.render.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True)
def views(c):
    R=c.R; H=c.J['head']; top=max(H+R*2.8,c.top[2]+.25); mid=(-.04,0,top*.49); full=top*1.08; aR,aL=c.arm['R'][2],c.arm['L'][2]; k=c.w if c.w>1 else 1
    return {'vorne':(mid,full,0,.06,(600,800)),'schraeg':(mid,full,.6,.1,(600,800)),'seite':(mid,full,pi/2,.05,(600,800)),'hinten':(mid,full,pi,.08,(600,800)),
     'gesicht':((0,-.6*R,H-.15*R),R*3.6,.0,.0,(800,800)),'profil':((0,-.3*R,H-.1*R),R*4,.85,.05,(800,800)),
     'handR':((aR[0]-.03*k,aR[1]-.05*k,aR[2]-.01),.34*k,-.35,.1,(700,700)),'handL':((aL[0]+.02*k,aL[1]-.02,aL[2]-.05*k),.38*k,.35,.1,(700,700)),
     'beine':((0,0,c.J['knee']*.62),c.J['knee']*1.7,.35,.15,(800,800)),'stab':((c.top[0],c.top[1],c.top[2]-.02),.62,-.2,.05,(700,800)),
     'torso':((0,0,(c.J['chest']+c.J['hip'])/2),.75*(1.2 if c.w>1 else 1),.0,.05,(800,800)),'ruecken':((0,0,c.J['chest']),1.0,pi*.85,.1,(800,800))}
if __name__=='__main__':
    n=sys.argv[1]; sm=int(sys.argv[3]) if len(sys.argv)>3 else 20; os.makedirs('bild',exist_ok=True)
    setup(); m=importlib.import_module(n); c=getattr(m,n)(); c=c
    print(n,'Dreiecke roh:',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for _,o in G.parts),'Teile:',len(G.parts))
    bpy.ops.mesh.primitive_plane_add(size=20); f=bpy.data.materials.new('f'); bpy.context.object.data.materials.append(f)
    S=bpy.context.scene; light(S); V=views(c); L=list(V) if len(sys.argv)<3 or sys.argv[2]=='alle' else sys.argv[2].split(',')
    ims=[]
    for v in L: t,s,az,el,res=V[v]; p=f'bild/{n}_{v}.png'; shot(S,t,s,az,el,res,p,sm); ims.append(Image.open(p).convert('RGB').resize((int(res[0]*800/res[1]),800)))
    if len(ims)>1:
        cols=min(4,len(ims)); rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]; W_=max(sum(i.width for i in r) for r in rows); sh=Image.new('RGB',(W_,800*len(rows)))
        for j,r in enumerate(rows):
            x=0
            for i in r: sh.paste(i,(x,j*800)); x+=i.width
        sh.save(f'bild/{n}_bogen.png')
