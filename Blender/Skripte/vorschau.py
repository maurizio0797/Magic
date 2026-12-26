"""Renders the finished GLB files: python vorschau.py Name.glb out.png [clip] [second] [body|face|back|side] [width] [samples]"""
import sys; sys.path.insert(0,'.')
import bpy
from mathutils import Vector
from prev import stage
HEAD={'Aldemar':(1.68,.205),'Ignara':(1.655,.19),'Moosbart':(1.12,.27)}
def load(glb):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=30; bpy.ops.import_scene.gltf(filepath=glb)
    return next(o for o in bpy.data.objects if o.type=='ARMATURE')
def pose(ar,clip,sec):
    for t in ar.animation_data.nla_tracks: t.mute=not t.name.startswith(clip)
    ar.animation_data.action=None; bpy.context.scene.frame_set(int(round(sec*bpy.context.scene.render.fps)))
def shot(glb,out,clip='Idle',sec=0,kind='body',w=560,samples=16):
    ar=load(glb); S=bpy.context.scene; pose(ar,clip,sec); n=next(k for k in HEAD if k in glb)
    class c: H=Vector((0,0,HEAD[n][0])); R=HEAD[n][1]
    bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(bpy.data.materials.new('f'))
    h=ar.matrix_world@ar.pose.bones['head'].tail
    if kind=='face': stage(c,(w,w),samples,.25,3.4 if n!='Moosbart' else 2.4,(h.x,h.y-.1,h.z-c.R*.95))
    elif kind=='hand': q=ar.matrix_world@ar.pose.bones['hand.L'].head; stage(c,(w,w),samples,.9,6,(q.x,q.y,q.z-.05))
    else: stage(c,(w,int(w*1.357)),samples,{'body':0,'back':3.14159,'side':.8}[kind])
    S.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv[1:]; shot(a[0],a[1],*(a[2:3] or ['Idle']),float(a[3]) if len(a)>3 else 0,a[4] if len(a)>4 else 'body',int(a[5]) if len(a)>5 else 560,int(a[6]) if len(a)>6 else 16)
