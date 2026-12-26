"""Gruppenbild aller Bewohner aus den fertigen GLB: python bild_gruppe.py ../../Spiel/bewohner ../../Bilder/bewohner.jpg"""
import sys; from bild import *
d,z=sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; licht(S); S.view_settings.exposure=-.1; x=0
for n,b in (('Liora',.72),('Faelan',1.0),('Krix',.95),('Nubbi',.80),('Funkel',.75),('Hanne',.85),('Grom',2.05),('Anselm',.95),('Borgrim',.98),('Dagna',.82),('Jupp',.95),('Wido',.85)):
    v=set(S.objects); bpy.ops.import_scene.gltf(filepath=f'{d}/{n}.glb'); ar=next(o for o in S.objects if o not in v and o.type=='ARMATURE'); x+=b/2; k=.62 if n=='Funkel' else 1; ar.location=(x,-.35 if n in('Krix','Nubbi','Borgrim','Dagna') else 0,.55 if n=='Funkel' else 0); ar.scale=(k,)*3; x+=b/2
    for t in ar.animation_data.nla_tracks: t.mute=t.name!='Idle'
S.frame_set(4); bpy.ops.mesh.primitive_plane_add(size=200); m=bpy.data.materials.new('b'); m.use_nodes=True; next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.10,.09,.17,1); bpy.context.object.data.materials.append(m)
bg=next(q for q in bpy.data.worlds['w'].node_tree.nodes if q.type=='BACKGROUND'); bg.inputs[0].default_value=(.17,.15,.30,1); bg.inputs[1].default_value=1.1
for i in range(4): l=bpy.data.lights.new('s','AREA'); l.energy=330; l.size=2.4; l.color=((1,.86,.70) if i%2==0 else (.80,.84,1)); o=bpy.data.objects.new('s',l); o.location=(x*(i+.5)/4-1.2,-4.2,3.6); o.rotation_euler=(Vector((x*(i+.5)/4,0,1))-o.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
for i in range(3): l=bpy.data.lights.new('r','AREA'); l.energy=300; l.size=2; l.color=(.72,.66,1); o=bpy.data.objects.new('r',l); o.location=(x*(i+.5)/3,3.2,3.6); o.rotation_euler=(Vector((x*(i+.5)/3,0,1))-o.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
cam=bpy.data.cameras.new('c'); cam.lens=70; o=bpy.data.objects.new('c',cam); o.location=(x/2,-23.5,1.75); o.rotation_euler=(Vector((x/2,0,1.13))-o.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
S.render.resolution_x,S.render.resolution_y=2000,640; cam.sensor_width=36*x/11.4; S.cycles.samples=20; S.render.filepath='/tmp/gruppe.png'; bpy.ops.render.render(write_still=True); Image.open('/tmp/gruppe.png').convert('RGB').save(z,quality=88); print('fertig',x)
