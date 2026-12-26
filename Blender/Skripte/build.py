import sys,os; sys.path.insert(0,'.')
from chars import *; import chars, prev
from PIL import Image, ImageFilter
n=sys.argv[1]; TEX=int(sys.argv[2]) if len(sys.argv)>2 else 2048; PC=45000; MO=16000; OUT='out/'
setup(); c=getattr(chars,n)(); S=bpy.context.scene; name=c.name; J=c.J
# ---- skin weights + join
bones=['root','hips','spine','chest','neck','head','hat1','hat2','beard1','beard2','hair1','hair2']+[b+s for s in ('.L','.R') for b in ('shoulder','upper_arm','forearm','hand','thigh','shin','foot')]
use=set()
for w,o in G.parts:
    vs={}
    for v in o.data.vertices:
        d=w(tuple(v.co)) if callable(w) else ({w:1} if isinstance(w,str) else w)
        for b,x in d.items():
            if x>.004: vs.setdefault((b,round(x,3)),[]).append(v.index)
    for (b,x),ix in vs.items():
        g=o.vertex_groups.get(b) or o.vertex_groups.new(name=b); g.add(ix,x,'REPLACE'); use.add(b)
bpy.ops.object.select_all(action='DESELECT')
for _,o in G.parts: o.select_set(True)
ob=G.parts[0][1]; bpy.context.view_layer.objects.active=ob; bpy.ops.object.join(); ob.name=name; ob.data.name=name
print('skin groups',sorted(use))
tris=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
def deci(o,target):
    m=o.modifiers.new('t','TRIANGULATE'); bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='t')
    t=tris(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,target/t); bpy.ops.object.modifier_apply(modifier='d')
names=[m.name for m in ob.data.materials]
def isface(d,p):
    n_=names[p.material_index]
    if n_ in('lid','nail'): return True
    return (n_ in('eye','gloss') or n_.startswith('glow_#ffffff')) and all(c.H.z-c.R<d.vertices[v].co.z<c.H.z+.5*c.R and d.vertices[v].co.y<-.4*c.R and abs(d.vertices[v].co.x)<c.R for v in p.vertices)
def deci2(o,target,fl=None):
    # eyes and mouth keep every triangle
    d=o.data; k='face'; a=d.attributes.get(k)
    if not a:
        a=d.attributes.new(k,'INT','FACE'); a.data.foreach_set('value',[int(isface(d,p)) for p in d.polygons]); a=d.attributes[k]
    f=np.zeros(len(d.polygons),'i4'); a.data.foreach_get('value',f)
    d.vertices.foreach_set('select',[False]*len(d.vertices)); d.edges.foreach_set('select',[False]*len(d.edges)); d.polygons.foreach_set('select',f.astype(bool))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    fc=next(q for q in bpy.context.selected_objects if q!=o); print('face',tris(fc))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); deci(o,target-tris(fc)); fc.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
deci2(ob,PC)
# ---- UV
me=ob.data
while len(me.uv_layers)>1: me.uv_layers.remove(me.uv_layers[1])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=0,scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
big={i for i,m in enumerate(me.materials) if m.name in('skin','face','lid','nail','eye','gloss') or m.name.startswith('glow_#ffffff')}
uv=me.uv_layers[0].data
for p in me.polygons:
    if p.material_index in big and p.center.z>c.H.z-c.R*1.2 and p.center.z<c.H.z+c.R:
        for l in p.loop_indices: uv[l].uv=uv[l].uv*2.2
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0018,rotate=True,scale=True); bpy.ops.object.mode_set(mode='OBJECT')
# ---- bake
S.render.engine='CYCLES'; S.cycles.use_denoising=False
w=bpy.data.worlds.new('w'); S.world=w
mats=list(me.materials); orig={}; img={}
for m in mats:
    t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); orig[m]=(b,o)
def tgt(k,cs):
    im=bpy.data.images.new(k,TEX,TEX,float_buffer=False); im.colorspace_settings.name=cs; img[k]=im
    for m in mats:
        t=m.node_tree; q=t.nodes.get('BK') or t.nodes.new('ShaderNodeTexImage'); q.name='BK'; q.image=im; t.nodes.active=q
def px(k): a=np.empty(TEX*TEX*4,'f4'); img[k].pixels.foreach_get(a); return a.reshape(TEX,TEX,4)[::-1,:,:3].copy()
def emitpass(k,inp,cs):
    tgt(k,cs)
    for m in mats:
        t=m.node_tree; b,o=orig[m]; e=t.nodes.get('EM') or t.nodes.new('ShaderNodeEmission'); e.name='EM'; i=b.inputs[inp]
        for l in list(e.inputs['Color'].links): t.links.remove(l)
        if inp=='Emission Color' and not m.name.startswith('glow'): e.inputs['Color'].default_value=(0,0,0,1)
        elif i.links: t.links.new(i.links[0].from_socket,e.inputs['Color'])
        else:
            v=i.default_value; e.inputs['Color'].default_value=tuple(v) if hasattr(v,'__len__') else (v,v,v,1)
        t.links.new(e.outputs[0],o.inputs['Surface'])
    S.cycles.samples=4; bpy.ops.object.bake(type='EMIT',margin=6)
ob.select_set(True)
emitpass('col','Base Color','sRGB'); emitpass('rough','Roughness','Non-Color'); emitpass('metal','Metallic','Non-Color'); emitpass('emi','Emission Color','sRGB')
for m in mats: b,o=orig[m]; m.node_tree.links.new(b.outputs[0],o.inputs['Surface'])
tgt('nrm','Non-Color'); S.cycles.samples=4; bpy.ops.object.bake(type='NORMAL',margin=6)
tgt('ao','Non-Color'); w.light_settings.distance=.25; S.cycles.samples=24; bpy.ops.object.bake(type='AO',margin=6)
def rawpass(k,src):
    # unlit helper pass: object position or material number per texel
    im=bpy.data.images.new(k,TEX,TEX,float_buffer=True); im.colorspace_settings.name='Non-Color'; img[k]=im
    for i,m in enumerate(mats):
        t=m.node_tree; q=t.nodes['BK']; q.image=im; t.nodes.active=q; e=t.nodes['EM']
        for l in list(e.inputs['Color'].links): t.links.remove(l)
        if src=='pos': t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Position'],e.inputs['Color'])
        else: e.inputs['Color'].default_value=(i+1,0,0,1)
        t.links.new(e.outputs[0],orig[m][1].inputs['Surface'])
    S.cycles.samples=1; bpy.ops.object.bake(type='EMIT',margin=6)
rawpass('pos','pos'); rawpass('mid','id')
def sv(a,f): Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f)
os.makedirs('tex',exist_ok=True)
ao=px('ao')[:,:,:1]; ao=np.asarray(Image.fromarray((np.clip(ao[:,:,0],0,1)*255).astype('u1')).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1)),'f4')[:,:,None]/255
mid=np.rint(px('mid')[:,:,0]).astype(int); lidm=np.isin(mid,[i+1 for i,m in enumerate(mats) if m.name in('lid','nail')]); ao[lidm]=1   # parked lids sit in the dark
emi=px('emi'); em=(emi.max(2,keepdims=True)>.05)
col=px('col')*np.where(em,.35,.62+.38*ao)
T={'BaseColor':col,'ORM':np.dstack([np.where(em[:,:,0],1,ao[:,:,0]),px('rough')[:,:,0],px('metal')[:,:,0]]),'Normal':px('nrm'),'Emissive':emi}
import paint; paint.paint(c,T,px('pos'),mid,[m.name for m in mats])
def finalmat(res,suf):
    m=bpy.data.materials.new(f'M_{name}{suf}')
    try: m.use_nodes=True
    except Exception: pass
    t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); I={}
    for k,a in T.items():
        f=os.path.abspath(f'tex/T_{name}{suf}_{k}.png'); sv(a,f)
        if res!=TEX or (k=='Emissive'): r_=min(res,1024) if k=='Emissive' else res; Image.open(f).resize((r_,r_),Image.LANCZOS).save(f)
        im=bpy.data.images.load(f); im.colorspace_settings.name='sRGB' if k in('BaseColor','Emissive') else 'Non-Color'; q=t.nodes.new('ShaderNodeTexImage'); q.image=im; I[k]=q.outputs[0]
    L=t.links; L.new(I['BaseColor'],b.inputs['Base Color']); L.new(I['Emissive'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0
    sp=t.nodes.new('ShaderNodeSeparateColor'); L.new(I['ORM'],sp.inputs[0]); L.new(sp.outputs[1],b.inputs['Roughness']); L.new(sp.outputs[2],b.inputs['Metallic'])
    nm=t.nodes.new('ShaderNodeNormalMap'); L.new(I['Normal'],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal'])
    ng=bpy.data.node_groups.get('glTF Material Output')
    if not ng: ng=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree'); ng.interface.new_socket('Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
    gn=t.nodes.new('ShaderNodeGroup'); gn.node_tree=ng; L.new(sp.outputs[0],gn.inputs[0]); return m
ca=me.color_attributes
def setmat(o,m):
    o.data.materials.clear(); o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
lo=ob.copy(); lo.data=ob.data.copy(); lo.name=name+'_Handy'; S.collection.objects.link(lo)
setmat(ob,finalmat(TEX,'')); setmat(lo,finalmat(TEX//2,'_Handy'))
bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active=lo
deci2(lo,MO)
# ---- skeleton
ad=bpy.data.armatures.new(name+'_Rig'); ar=bpy.data.objects.new(name+'_Rig',ad); S.collection.objects.link(ar); bpy.context.view_layer.objects.active=ar; bpy.ops.object.mode_set(mode='EDIT')
def bone(b,h,t,p=None):
    e=ad.edit_bones.new(b); e.head=h; e.tail=t
    if p: e.parent=ad.edit_bones[p]
z=lambda k:(0,.01,J[k])
bone('root',(0,0,0),(0,0,.12)); bone('hips',z('hip'),z('spine'),'root'); bone('spine',z('spine'),z('chest'),'hips'); bone('chest',z('chest'),z('neck'),'spine'); bone('neck',z('neck'),(0,.01,J['head']-.6*c.R),'chest'); bone('head',(0,.01,J['head']-.6*c.R),(0,.01,J['head']+c.R),'neck')
h=[tuple(map(float,q)) for q in c.hs]; bone('hat1',h[1],h[2],'head'); bone('hat2',h[2],h[3],'hat1')
if 'beard1' in use: zz=J['head']-.75*c.R; mid=(zz+c.bz)/2; bone('beard1',(0,-.75*c.R,zz),(0,-.85*c.R,mid),'head'); bone('beard2',(0,-.85*c.R,mid),(0,-.85*c.R,c.bz),'beard1')
if 'hair1' in use: zz=J['head']-.2*c.R; mid=zz*.45+c.hz*.55; bone('hair1',(0,.9*c.R,zz),(0,1.1*c.R,mid),'head'); bone('hair2',(0,1.1*c.R,mid),(0,1.2*c.R,c.hz),'hair1')
for s in 'LR':
    q=1 if s=='L' else -1; a,b,w_=c.arm[s]; x=c.fx*q; d=(A(w_)-A(b)); d=d/np.linalg.norm(d)*.12
    bone('shoulder.'+s,(.03*q,.01,a[2]+.02),a,'chest'); bone('upper_arm.'+s,a,b,'shoulder.'+s); bone('forearm.'+s,b,w_,'upper_arm.'+s); bone('hand.'+s,w_,tuple(A(w_)+d),'forearm.'+s)
    bone('thigh.'+s,(x*.85,0,J['hip']),(x,-.01,J['knee']),'hips'); bone('shin.'+s,(x,-.01,J['knee']),(x,.015,.1),'thigh.'+s); bone('foot.'+s,(x,.015,.1),(x,-.13,.03),'shin.'+s)
for s in 'LR':     # small face bones: gaze and blink
    q=1 if s=='L' else -1; e=(q*.35*c.R,-.8*c.R,J['head']); bone('eye.'+s,e,(e[0],e[1],e[2]+.05),'head'); bone('lid.'+s,e,(e[0],e[1],e[2]+.05),'head')
bone('staff_tip',c.top,(c.top[0],c.top[1],c.top[2]+.1),'hand.R')   # socket for effects
bpy.ops.object.mode_set(mode='OBJECT')
for o in (ob,lo): o.parent=ar; m=o.modifiers.new('Armature','ARMATURE'); m.object=ar
# ---- animation
FPS=30; S.render.fps=FPS; PB=ar.pose.bones
from mathutils import Quaternion
for b in PB: b.rotation_mode='QUATERNION'
leg_=J['hip']; X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
feet=[]            # heel, ball and toe, to keep the soles on the ground
fs_=1.45 if name=='Moosbart' else .92 if name=='Ignara' else 1
for s in 'LR':
    q=1 if s=='L' else -1; feet+=[('foot.'+s,Vector((c.fx*q,y*fs_,-.005))) for y in (.09,-.045,-.18)]
def lowest(): return min((PB[b].matrix@PB[b].bone.matrix_local.inverted()@p).z for b,p in feet)
FACE={}
def look(x,z=0): FACE['look']=(x,z)
def gaze(s):
    x,z=FACE.get('look',(0,0)); k=x/.03; g=c.gaze[s][1 if k>0 else 0]*abs(k); return Vector((x*c.R,g-.012*c.R*min(1,abs(k)),z*c.R))
def blink(k): FACE['lid']=k
def anim(nm,sec,fn,step=2):
    act=bpy.data.actions.new(nm); ar.animation_data_create(); ar.animation_data.action=act; N=round(sec*FPS); last={}
    for f in range(0,N+1,step):
        R={};
        def r(b,ax,deg):
            if name=='Moosbart' and b.startswith('hat'): deg*=.3
            if b in PB: R[b]=Quaternion(ax,math.radians(deg))@R.get(b,Quaternion())
        FACE.clear(); mv=Vector(fn(f/N,r) or (0,0,0))
        for b in PB:
            q=b.bone.matrix_local.to_quaternion(); v=q.inverted()@R.get(b.name,Quaternion())@q
            if b.name in last and last[b.name].dot(v)<0: v.negate()
            last[b.name]=v.copy(); b.rotation_quaternion=v; b.keyframe_insert('rotation_quaternion',frame=f)
        for s in 'LR':
            for bn,v in (('eye.'+s,gaze(s)),('lid.'+s,-Vector(c.lidhide)*c.R*FACE.get('lid',0))):
                pb=PB[bn]; pb.location=pb.bone.matrix_local.to_3x3().inverted()@v; pb.keyframe_insert('location',frame=f)
        hb=PB['hips']; hl=hb.bone.matrix_local.to_3x3().inverted(); hb.location=hl@mv; bpy.context.view_layer.update(); mv.z-=lowest(); hb.location=hl@mv; hb.keyframe_insert('location',frame=f)
    ar.animation_data.action=None; t=ar.animation_data.nla_tracks.new(); t.name=nm; st=t.strips.new(nm,0,act); t.mute=True
    for b in PB: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0)
def sway(r,p,a=1):
    r('hat1',X,3*a*sin(p-.6)); r('hat2',X,6*a*sin(p-1.2)); r('hat2',Y,3*a*sin(p-.9)); r('beard1',X,2*a*sin(p-.5)); r('beard2',X,4*a*sin(p-1.1)); r('hair1',X,2*a*sin(p-.5)); r('hair2',X,4*a*sin(p-1.1))
CH={'Aldemar':dict(side=-1,shift=.022,tilt=2.5,stoop=4,look=1),'Ignara':dict(side=1,shift=.030,tilt=-4,stoop=-1.5,look=-1),'Moosbart':dict(side=1,shift=.018,tilt=3,stoop=0,look=1)}[name]
def stance(r,k=1):
    """relaxed standing: weight on one leg, other knee soft, head a bit tilted. Each figure has its own."""
    q=CH['side']; free='R' if q>0 else 'L'; a=math.degrees(math.asin(CH['shift']/J['hip']))
    for s in 'LR': r('thigh.'+s,Y,-a*q*k); r('foot.'+s,Y,a*q*k)
    r('thigh.'+free,X,-9*k); r('shin.'+free,X,13*k); r('foot.'+free,X,-4*k); r('foot.'+free,Z,(7 if free=='L' else -7)*k)
    r('hips',Z,3*q*k); r('spine',Y,-2.2*q*k); r('chest',Y,1.4*q*k); r('chest',Z,-4*q*k); r('spine',X,CH['stoop']*k); r('head',Y,CH['tilt']*k); r('head',X,-CH['stoop']*.8*k)
    r('upper_arm.L',Y,5*k); r('upper_arm.L',X,4*k); r('forearm.L',X,-9*k)
    r('upper_arm.R',X,-CH['stoop']*.5*k); r('hand.R',X,-CH['stoop']*.5*k); return (CH['shift']*q*k,0,0)
def pulse(t,a,b_,c_,d): return ss(a,b_,t)*(1-ss(c_,d,t))
def idle(t,r):
    # two uneven breaths, one slow look to the side, three blinks at irregular times
    m=stance(r); p=2*pi*t; b=sin(2*p-.35*sin(p)); slow=sin(p+.6)-sin(.6); lk=pulse(t,.30,.37,.55,.66)*CH['look']; nod=pulse(t,.72,.78,.80,.90)
    r('spine',X,.8*b); r('chest',X,1.3*b); r('head',X,-1.3*b+2.5*nod); r('head',Z,11*lk+1.5*slow); r('chest',Z,3*lk); r('head',Y,1.2*slow)
    r('upper_arm.L',Y,1.6*b+.8*slow); r('forearm.L',X,-2.2*b-2*slow); r('hand.L',X,-5*pulse(t,.12,.18,.22,.30)); r('upper_arm.R',X,-1.2*b); r('hand.R',X,-.7*b); sway(r,2*p,.55)
    look(.024*(pulse(t,.27,.29,.50,.52)*CH['look'])-.022*pulse(t,.66,.68,.82,.84)*CH['look'],-.010*nod)
    fr=t*180; blink(max(ss(a,a+2,fr)*(1-ss(a+4,a+8,fr)) for a in (22,50,57,118)))
    return (m[0]+.004*slow,.003*sin(p),0)
def walk(t,r):
    p=2*pi*t; Aw=24
    for s,k in (('L',1),('R',-1)):
        th=-Aw*k*cos(p); kn=6+46*max(0,-k*sin(p)); r('thigh.'+s,X,th); r('shin.'+s,X,kn); r('foot.'+s,X,-(th+kn)*.75+8*max(0,-k*cos(p)))
    r('hips',Z,5*cos(p)); r('spine',X,4); r('chest',Z,-9*cos(p)); r('head',Z,4*cos(p)); r('head',Y,1.5*sin(p)+CH['tilt']*.4); r('chest',Y,2*sin(p+.4)); r('hips',Y,-2*sin(p)); r('head',X,-3+1.2*cos(2*p-.7)); blink(ss(.55,.6,t)*(1-ss(.66,.78,t))); r('upper_arm.L',X,22*cos(p)); r('forearm.L',X,-16+8*cos(p)); r('upper_arm.R',X,-7-7*cos(p)); r('forearm.R',X,-6); r('hand.R',X,9+7*cos(p)); sway(r,2*p,1.5); return (0,0,0)
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: u=ss(a,b,t); return x+(y-x)*u
    return ks[-1][1]
def cast(t,r):
    m=stance(r)
    up=key(t,[(0,0),(.32,1),(.5,.55),(.72,.55),(1,0)]); th=key(t,[(0,0),(.32,-.6),(.48,1),(.72,.9),(1,0)])
    r('spine',X,9*th); r('chest',X,11*th); r('chest',Z,14*th); r('head',X,-14*th); r('head',Z,-8*th)
    r('upper_arm.R',X,-62*up-10*max(0,th)); r('forearm.R',X,-30*up); r('hand.R',X,92*up+18*max(0,th)-20*th)
    r('upper_arm.L',X,-70*max(0,th)-10*up); r('upper_arm.L',Y,-10*up); r('forearm.L',X,-22*max(0,th)-25*up*(1-max(0,th))); r('hand.L',X,-45*max(0,th))
    r('thigh.L',X,-16*max(0,th)); r('shin.L',X,20*max(0,th)); r('thigh.R',X,10*max(0,th)); r('foot.L',X,-4*max(0,th)); r('foot.R',X,-10*max(0,th))
    if name=='Moosbart': r('beard1',X,-16*max(0,th)); r('beard2',X,4*th)     # keeps the beard in front of the belly
    r('hat1',X,-10*th); r('hat2',X,-22*th); r('beard1',X,-6*th); r('beard2',X,-14*th); r('hair1',X,-10*th); r('hair2',X,-18*th); blink(.0 if t<.86 else ss(.86,.9,t)*(1-ss(.92,1,t))); return (m[0],-.04*th,0)
def hit(t,r):
    m=stance(r); k=key(t,[(0,0),(.22,1),(.5,.45),(1,0)]); blink(pulse(t,.02,.12,.42,.6)); r('spine',X,-13*k); r('chest',X,-13*k); r('chest',Z,12*k); r('head',X,20*k); r('upper_arm.L',Y,-35*k); r('forearm.L',X,-35*k); r('upper_arm.R',X,-12*k); r('hand.R',X,30*k); r('thigh.R',X,14*k); r('shin.R',X,8*k); r('thigh.L',X,-8*k); r('shin.L',X,14*k); r('foot.R',X,-20*k)
    r('hat1',X,16*k); r('hat2',X,30*k); r('beard2',X,-20*k); r('hair2',X,22*k); return (m[0],.07*k,0)
def win(t,r):
    p=2*pi*t; b=.5-.5*cos(p); h=max(0,sin(p*2-pi/2)) if .25<t<.75 else 0
    m=stance(r,.6); blink(pulse(t,.45,.5,.56,.64)); r('chest',Y,4*sin(p)); r('upper_arm.R',X,-52-26*b); r('forearm.R',X,-28); r('hand.R',X,80+26*b); r('upper_arm.L',Y,-75-18*b); r('forearm.L',Y,-55-10*b); r('chest',X,-6-3*b); r('head',X,-6-4*b); r('head',Y,5*sin(p)); 
    for s in 'LR': r('thigh.'+s,X,-10*b); r('shin.'+s,X,20*b); r('foot.'+s,X,-10*b)
    sway(r,2*p,1.8 if name!='Moosbart' else .7); r('beard1',X,-10 if name=='Moosbart' else 0); return (m[0]+.012*sin(p),0,0)
anim('Idle',6,idle,2); anim('Walk',1,walk,1); anim('Cast',1.5,cast,1); anim('Hit',.7,hit,1); anim('Victory',1.6,win,2)
# ---- export
def export(o,f):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ar.select_set(True); bpy.context.view_layer.objects.active=ar
    for t in ar.animation_data.nla_tracks: t.mute=False
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_image_format='JPEG',export_jpeg_quality=90,export_tangents=False,export_skins=True,export_influence_nb=4,export_yup=True)
    for t in ar.animation_data.nla_tracks: t.mute=True
    print(f,'tris',tris(o),'MB %.2f'%(os.path.getsize(f)/1e6))
export(ob,f'{OUT}{name}_PC.glb'); export(lo,f'{OUT}{name}_Handy.glb')
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{name}.blend'))
