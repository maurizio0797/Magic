"""Bilder einer fertigen GLB: python bilder.py datei.glb ziel.png teil(1|2)"""
import sys; f,out,teil=sys.argv[1],sys.argv[2],sys.argv[3]
src=open('pruef.py').read().split("print(f,'Dreiecke'")[0]; sys.argv=['x',f,out]; exec(src)
a=next(a for a in bpy.data.actions if a.name.startswith('Idle')); ar.animation_data.action=a
try: ar.animation_data.action_slot=a.slots[0]
except Exception: pass
S.frame_set(0); B=ar.pose.bones; P=lambda b:np.array(ar.matrix_world@B[b].head); T=lambda b:np.array(ar.matrix_world@B[b].tail)
e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(e.matrix_world); v=v@M[:3,:3].T+M[:3,3]; top=float(v[:,2].max())
light(S); S.view_settings.exposure=.1; bpy.ops.mesh.primitive_plane_add(size=20); g=bpy.data.materials.new('f'); bpy.context.object.data.materials.append(g)
hd=(P('head')+T('head'))/2; R=float(np.linalg.norm(T('head')-P('head')))/1.6; st=P('staff_tip'); sl='L' if st[0]>0 else 'R'; fr='R' if sl=='L' else 'L'; w=1.35 if 'Moosbart' in f else 1
mid=(0.0,0,top*.5); full=top*1.12; sg=1 if sl=='L' else -1; hc=lambda s:(P('hand.'+s)*.45+T('hand.'+s)*.55)
A1=[(mid,full,0),(mid,full,-.6*sg),(mid,full,pi)]; hh=(hd[0],hd[1]-R*.6,hd[2])
A2=[(hh,R*4.6,0),(hc(sl),.3*w,.45*sg),(hc(fr),.32*w,-.35*sg),(st,.62,.1*sg),((0,0,.2),.55,.35)]
ims=[]; tmp='bild/_'+os.path.basename(out)
for t,h,az in (A1 if teil=='1' else A2):
    r=(900,1100) if teil=='1' else (760,760); shot(S,tuple(map(float,t)),float(h),az,.05,r,tmp,16); ims.append(Image.open(tmp).convert('RGB'))
W=sum(i.width for i in ims); sh=Image.new('RGB',(W,ims[0].height)); x=0
for i in ims: sh.paste(i,(x,0)); x+=i.width
sh.save(out)
