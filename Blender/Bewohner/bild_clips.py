"""Kontrolle der fertigen GLB: python bild_clips.py <datei.glb> <ziel.jpg>  -> eine Reihe Standbilder aus allen Bewegungen"""
import sys; from bild import *
f,z=sys.argv[1:3]; g=300; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); S=bpy.context.scene; S.render.threads_mode='FIXED'; S.render.threads=2; licht(S); S.cycles.max_bounces=1
ar=next(o for o in S.objects if o.type=='ARMATURE'); ms=[o for o in S.objects if o.type=='MESH' and o.parent==ar]; h=max((ar.matrix_world@b.head_local).z for b in ar.data.bones if b.name in('head','lid'))+.12; k=h/1.7
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(bpy.data.materials.new('f'))
for t in ar.animation_data.nla_tracks: t.mute=True
B=[]; BL=(('Idle',.0,.2),('Idle',.13,.2),('Walk',.1,1.2),('Walk',.6,1.2),('Reden',.12,.2),('Reden',.40,.2),('Gruss',.42,.2),('Gruss',.50,.2),('Arbeit',.18,.2),('Arbeit',.33,.2),('Arbeit',.55,.2),('Arbeit',.55,2.7))
for i,(n,t,az) in enumerate(BL):
    a=next(a for a in bpy.data.actions if a.name.split('.')[0].startswith(n)); ar.animation_data.action=a
    try: ar.animation_data.action_slot=a.slots[0]
    except Exception: pass
    fr=a.frame_range; x=fr[0]+(fr[1]-fr[0])*t; S.frame_set(int(x),subframe=x%1); p=z+f'.{i}.png'; aufnahme(S,(0,0,h*.55),h*1.45,az,.06,(int(g*.8),g),p,3,k); B.append(Image.open(p).convert('RGB').copy()); os.remove(p)
b=Image.new('RGB',(B[0].width*6,g*2)); [b.paste(q,(B[0].width*(i%6),g*(i//6))) for i,q in enumerate(B)]; b.save(z,quality=86)
