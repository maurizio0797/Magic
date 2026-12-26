import sys; sys.path.insert(0,'.')
from chars import *
import chars
def stage(c,res=(560,760),samples=20,view=0,zoom=1,tgt=None,transp=False):
    S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=samples; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.render.resolution_x,S.render.resolution_y=res; S.view_settings.view_transform='Khronos PBR Neutral'
    S.view_settings.exposure=-.1
    w=bpy.data.worlds.new('w'); S.world=w
    try: w.use_nodes=True
    except Exception: pass
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.42,.46,.56,1); bg.inputs[1].default_value=.55
    H=c.H.z+c.R*2.6; mid=tgt or (-.05,0,H*.5)
    for loc,e,sz,col in (((-2.2,-3,3.4),170,1.6,(1,.94,.85)),((2.8,-2.2,1.8),50,2.5,(.75,.85,1)),((1.6,2.8,3),190,1.2,(.8,.88,1)),((-2,2.6,2.2),110,1.2,(1,.8,.7))):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
    cam=bpy.data.cameras.new('c'); cam.lens=70; o=bpy.data.objects.new('c',cam); d=H*2.45/zoom*(res[1]/res[0])/1.357*(1 if res[0]<res[1] else 1.0); a=view
    o.location=(mid[0]+d*sin(a),mid[1]-d*cos(a),mid[2]+.12*d); o.rotation_euler=(Vector(mid)-o.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
    S.render.film_transparent=transp
if __name__=='__main__':
    n=sys.argv[1]; setup(); c=getattr(chars,n)(); print(n,'tris',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for _,o in G.parts))
    if not '--t' in sys.argv: bpy.ops.mesh.primitive_plane_add(size=20); m=bpy.data.materials.new('f'); bpy.context.object.data.materials.append(m)
    S=bpy.context.scene
    stage(c); S.render.filepath=f'/tmp/p_{n}.png'; bpy.ops.render.render(write_still=True)
    stage(c,(560,560),16,.25,3.0,(0,-.1,c.H.z-.05)); S.render.filepath=f'/tmp/f_{n}.png'; bpy.ops.render.render(write_still=True)
