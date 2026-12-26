"""Vorschau vor dem Backen: python bild.py <figur> <ordner> [groesse] [samples]  -> ganz, Gesicht, schraeg hinten"""
import sys,time,os; from leute import *; import leute
from PIL import Image
def licht(S):
    S.render.engine='CYCLES'; S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.view_settings.view_transform='Khronos PBR Neutral'; w=bpy.data.worlds.new('w'); S.world=w
    try: w.use_nodes=True
    except Exception: pass
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.42,.46,.56,1); bg.inputs[1].default_value=.6
def aufnahme(S,ziel,hoch,az,el,res,f,samples,k=1.):
    for o in [o for o in S.objects if o.type in('LIGHT','CAMERA')]: bpy.data.objects.remove(o)
    Rz=Matrix.Rotation(az,4,'Z')
    for loc,e,sz,col in (((-2.2,-3,3.4),170,1.6,(1,.94,.85)),((2.8,-2.2,1.8),60,2.5,(.75,.85,1)),((1.6,2.8,3),190,1.2,(.8,.88,1)),((-2,2.6,2.2),110,1.2,(1,.8,.7))):
        l=bpy.data.lights.new('l','AREA'); l.energy=e*k*k; l.size=sz*k; l.color=col; o=bpy.data.objects.new('l',l); p=Rz@Vector(loc)*k; o.location=p; o.rotation_euler=(Vector((0,0,1))*k-p).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
    cam=bpy.data.cameras.new('c'); cam.lens=85; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_start=.02; o=bpy.data.objects.new('c',cam); t=Vector(ziel); o.location=t+hoch*3.54*Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el))); o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
    S.render.resolution_x,S.render.resolution_y=res; S.cycles.samples=samples; S.render.filepath=f; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    n,d=sys.argv[1:3]; g=int(sys.argv[3]) if len(sys.argv)>3 else 560; sm=int(sys.argv[4]) if len(sys.argv)>4 else 8; t0=time.time(); setup(); c=getattr(leute,n)(); print(n,'Dreiecke',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for _,o in G.parts),'Teile',len(G.parts),'%.0f s'%(time.time()-t0))
    S=bpy.context.scene; S.render.threads_mode='FIXED'; S.render.threads=2; licht(S); bpy.ops.mesh.primitive_plane_add(size=30); m=bpy.data.materials.new('f'); bpy.context.object.data.materials.append(m); k=c.h/1.7; hoch=c.h*1.32; ims=[]
    for i,(z,h,az,el,rx) in enumerate((((0,0,c.h*.54),hoch,.30,.05,.80),((0,c.H.y,c.H.z-.05*c.R),c.R*3.9,.22,.02,.85),((0,0,c.h*.54),hoch,2.6,.10,.75))): p=f'{d}/{n}_{i}.png'; aufnahme(S,z,h,az,el,(int(g*rx),g),p,sm,k); ims.append(Image.open(p).convert('RGB'))
    b=Image.new('RGB',(sum(i.width for i in ims),g)); x=0
    for i in ims: b.paste(i,(x,0)); x+=i.width
    b.save(f'{d}/{n}.jpg',quality=88); print('fertig %.0f s'%(time.time()-t0))
