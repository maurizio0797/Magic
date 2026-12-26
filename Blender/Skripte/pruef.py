"""Prueft fertige GLB: python pruef.py datei.glb out.png [clip:zeit,...|ruhe] [az] [breite]  -> Bilder in Pose + Bodenkontakt"""
import sys; from ansicht import *
f=sys.argv[1]; out=sys.argv[2]; poses=(sys.argv[3] if len(sys.argv)>3 else 'Idle:0,Walk:0,Walk:.15,Walk:.3,Walk:.75,Cast:.32,Cast:.5,Hit:.22,Victory:.5').split(','); az=float(sys.argv[4]) if len(sys.argv)>4 else .5; W_=int(sys.argv[5]) if len(sys.argv)>5 else 420
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); S=bpy.context.scene; S.render.fps=30
ar=next(o for o in S.objects if o.type=='ARMATURE'); ob=next(o for o in S.objects if o.type=='MESH' and o.find_armature()); 
for o in list(S.objects):
    if o not in(ar,ob): bpy.data.objects.remove(o)
for t in (ar.animation_data.nla_tracks if ar.animation_data else []): t.mute=True
print(f,'Dreiecke',sum(len(p.vertices)-2 for p in ob.data.polygons),'Ecken',len(ob.data.vertices),'Knochen',len(ar.data.bones),'Clips',[a.name for a in bpy.data.actions],'Material',[m.name for m in ob.data.materials])
bw=np.array([sum(g.weight for g in v.groups) for v in ob.data.vertices]); print('Gewichtssumme min/max %.3f %.3f'%(bw.min(),bw.max()))
def pose(nm,t):
    if nm=='ruhe': ar.data.pose_position='REST'; return
    ar.data.pose_position='POSE'; a=next(a for a in bpy.data.actions if a.name.startswith(nm)); ar.animation_data.action=a
    try: ar.animation_data.action_slot=a.slots[0]
    except Exception: pass
    fr=a.frame_range; x=fr[0]+(fr[1]-fr[0])*t; S.frame_set(int(x),subframe=x-int(x))
def verts():
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); v=v.reshape(-1,3)@np.array(e.matrix_world)[:3,:3].T+np.array(e.matrix_world)[:3,3]; e.to_mesh_clear(); return v
gi={g.index:g.name for g in ob.vertex_groups}; foot=np.array([any(gi[g.group].startswith('foot') and g.weight>.5 for g in v.groups) for v in ob.data.vertices])
if 'ruhe' not in poses:
    for nm in ('Idle','Walk','Cast','Hit','Victory'):
        z=[]
        for i in range(13): pose(nm,i/12); z.append(verts()[foot][:,2].min())
        print(nm,'tiefster Fusspunkt cm: min %.1f max %.1f'%(min(z)*100,max(z)*100))
pose(*( ('Idle',0) if 'ruhe' not in poses else ('ruhe',0))); H=verts(); top=float(H[:,2].max()); light(S)
bpy.ops.mesh.primitive_plane_add(size=20); g=bpy.data.materials.new('f'); bpy.context.object.data.materials.append(g)
ims=[]
for p in poses:
    nm,t=(p.split(':')+['0'])[:2]; pose(nm,float(t)); shot(S,(0,0,top*.5),top*1.25,az,.06,(W_,int(W_*1.15)),'bild/_p.png',10); ims.append(Image.open('bild/_p.png').convert('RGB'))
k=min(5,len(ims)); sh=Image.new('RGB',(k*W_,ims[0].height*((len(ims)-1)//k+1)))
for i,m in enumerate(ims): sh.paste(m,((i%k)*W_,(i//k)*m.height))
sh.save(out)
