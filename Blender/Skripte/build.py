import sys,os; sys.path.insert(0,'.')
import importlib; from figur import *
from PIL import Image, ImageFilter
n=sys.argv[1]; TEX=int(sys.argv[2]) if len(sys.argv)>2 else 2048; PC=int(os.environ.get('PC',80000)); MO=int(os.environ.get('MO',30000)); OUT='out/'; os.makedirs(OUT,exist_ok=True)
setup(); c=getattr(importlib.import_module(n),n)(); S=bpy.context.scene; name=c.name; J=c.J
# ---- skin weights + join
bones=['root','hips','spine','chest','neck','head','hat1','hat2','beard1','beard2','hair1','hair2']+[b+s for s in ('.L','.R') for b in ('shoulder','upper_arm','forearm','hand','thigh','shin','foot')]
use=set(); ROCK={'Moosbart':.5,'Ignara':1,'Frostan':1}
for w,o in G.parts:
    vs={}
    for v in o.data.vertices:
        d=w(tuple(v.co)) if callable(w) else ({w:1} if isinstance(w,str) else w)
        if 'hips' in d and not any(q.startswith(('shin','foot')) for q in d):   # Rock folgt den Beinen nur teilweise
            d=dict(d); ks_=ROCK.get(name,.8)
            for q in ('thigh.L','thigh.R'):
                if q in d: x=d[q]; d[q]=x*ks_; d['hips']+=x*(1-ks_)
        for b,x in d.items():
            if x>.004: vs.setdefault((b,round(x,3)),[]).append(v.index)
    for (b,x),ix in vs.items():
        g=o.vertex_groups.get(b) or o.vertex_groups.new(name=b); g.add(ix,x,'REPLACE'); use.add(b)
tris=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
# ---- Verkleinern: jedes Teil bekommt ein eigenes Budget (Gesicht, Haende, Stab, Leuchtendes mehr)
def info(o):
    n_=o.data.vertices; P=np.empty(len(n_)*3,'f4'); n_.foreach_get('co',P); P=P.reshape(-1,3); lo_,hi=P.min(0),P.max(0); mid=(lo_+hi)/2
    ar_=np.empty(len(o.data.polygons),'f4'); o.data.polygons.foreach_get('area',ar_); ma=o.data.materials[0].name; gn_={g.index:g.name for g in o.vertex_groups}
    d={}
    for vi in range(0,len(n_),max(1,len(n_)//20)):
        for g in n_[vi].groups: d[gn_[g.group]]=d.get(gn_[g.group],0)+g.weight
    b=max(d,key=d.get) if d else ''
    size=float(np.linalg.norm(hi-lo_)); nh=min(float(np.linalg.norm(mid-A(c.arm[k][2]))) for k in 'LR'); H=A(c.H)
    face=ma.startswith('fein_') or ((ma in('eye','gloss') or ma.startswith('glow_#ffffff')) and b=='head' and abs(mid[2]-H[2])<c.R and mid[1]<-.35*c.R)
    imp=1.
    if b.startswith('hand') and nh<.14*max(1,c.w) and size<.32*max(1,c.w): imp=3
    elif b=='head' and mid[1]<.2*c.R and abs(mid[2]-H[2])<.9*c.R and ma.startswith(('skin','fein')): imp=3
    elif b.startswith('hand'): imp=2
    elif ma.startswith('glow') : imp=1.6
    elif b in('head','beard1','beard2'): imp=2.0 if ma=='hair' or 'haar' in ma or 'bart' in ma else 1.3
    return dict(raw=tris(o),area=float(ar_.sum()),size=size,face=face,imp=imp)
def plan(I,target,klein):
    use_=[i for i,q in enumerate(I) if q['face'] or q['size']>=klein]
    w_=[I[i]['imp']*I[i]['raw']**.55*max(I[i]['area'],1e-6)**.28 for i in use_]
    fl=lambda q:min(q['raw'],8 if q['size']<.04 else 16 if q['size']<.1 else 40)
    def t(k): return [I[i]['raw'] if I[i]['face'] else min(I[i]['raw'],max(fl(I[i]),k*x)) for i,x in zip(use_,w_)]
    a,b=0,1e7
    for _ in range(60):
        k=(a+b)/2
        if sum(t(k))>target: b=k
        else: a=k
    return dict(zip(use_,t(a)))
import bmesh
def weld(o):        # offene Naehte und Pole schliessen, sonst reisst das Verkleinern Loecher
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-5); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-6); b.to_mesh(o.data); b.free()
def reduce_(o,t):
    m=o.modifiers.new('t','TRIANGULATE'); n0=tris(o)
    if t<n0*.98: m=o.modifiers.new('d','DECIMATE'); m.ratio=max(.0001,t/n0)
    d=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(d),preserve_all_data_layers=True,depsgraph=d); o.modifiers.clear(); o.data=me
bpy.context.view_layer.update(); PT=[o for _,o in G.parts]; [weld(o) for o in PT]; raw=sum(tris(o) for o in PT); IN=[info(o) for o in PT]; TP=plan(IN,PC,.0012)
for i,o in enumerate(PT):
    if i in TP: reduce_(o,TP[i])
    a_=o.data.attributes.new('teil','INT','FACE'); a_.data.foreach_set('value',np.full(len(o.data.polygons),i,'i4'))
print('roh',raw,'Teile',len(PT),'Gesicht',sum(q['raw'] for q in IN if q['face'])); G.parts=[(None,o) for i,o in enumerate(PT) if i in TP]
bpy.ops.object.select_all(action='DESELECT')
for _,o in G.parts: o.select_set(True)
ob=G.parts[0][1]; bpy.context.view_layer.objects.active=ob; bpy.ops.object.join(); ob.name=name; ob.data.name=name
print('PC',sum(len(p.vertices)-2 for p in ob.data.polygons),'Gruppen',len(use))
MIR=n in ('aldemar','moosbart')   # Stab in der linken Hand, wie in der Vorlage
def swp(b): return b[:-1]+('R' if b[-1]=='L' else 'L') if b[-2:] in('.L','.R') else b
if MIR:
    ob.data.transform(Matrix.Scale(-1,4,(1,0,0))); ob.data.flip_normals()
    for g in ob.vertex_groups: g.name='x_'+g.name
    for g in ob.vertex_groups: g.name=swp(g.name[2:])
    fl=lambda p:(-float(p[0]),float(p[1]),float(p[2]))
    c.arm={'L':[fl(p) for p in c.arm['R']],'R':[fl(p) for p in c.arm['L']]}; c.hs=[fl(p) for p in c.hs]; c.top=fl(c.top); c.H=Vector(fl(c.H))
# ---- UV
me=ob.data
for l in [l.name for l in me.uv_layers if l.name!='UVMap']: me.uv_layers.remove(me.uv_layers[l])
q_=me.uv_layers.new(name='Bake',do_init=False); me.uv_layers.active=q_; q_.active_render=False; me.uv_layers['UVMap'].active_render=True   # UVMap = Stickerei-Muster, Bake = fertige Textur
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=0,scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
# Sichtbares bekommt mehr Texturplatz als Verstecktes (je UV-Insel)
import time; t0=time.time(); uv=me.uv_layers['Bake'].data; nl=len(me.loops); U=np.empty(nl*2,'f4'); uv.foreach_get('uv',U); U=U.reshape(-1,2); LV=np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',LV)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
key=np.c_[LV,np.round(U*1e5).astype('i8')]; _,kid=np.unique(key,axis=0,return_inverse=True); kid=kid.ravel(); nf=len(me.polygons); LF=np.empty(nl,'i4')
for p in me.polygons: LF[p.loop_start:p.loop_start+p.loop_total]=p.index
nk=kid.max()+1; ncomp,lab=connected_components(coo_matrix((np.ones(nl),(LF,nf+kid)),shape=(nf+nk,nf+nk)),directed=False); isl=lab[:nf]; _,isl=np.unique(isl,return_inverse=True); ni=isl.max()+1
bv=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons]); rr=random.Random(1); dirs=[Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1)*.6+.1)).normalized() for _ in range(10)]
sc=np.zeros(nf); arr=np.empty(nf,'f4'); me.polygons.foreach_get('area',arr)
for p in me.polygons:
    n__=p.normal; o_=p.center+n__*.002; h=m_=0
    for d in dirs:
        if n__.dot(d)>.1:
            m_+=1; h+=bv.ray_cast(o_,d,.8)[0] is None
    e_=h/m_ if m_ else .5; mn=me.materials[p.material_index].name; H_=c.H.z
    k=.35+.9*min(1,e_*1.6)
    if mn.startswith('emb'): k*=1.45
    elif mn in('skin','eye','gloss') or mn.startswith('fein') or mn.startswith('glow_#ffffff'): k*=2.0 if abs(p.center.z-H_)<c.R*1.2 else 1.3
    elif mn=='hair' or 'haar' in mn or 'bart' in mn: k*=2.1 if p.center.y<.05 else 1.1
    elif p.center.y>.02 and not mn.startswith('emb'): k*=.85
    sc[p.index]=k
ks=np.bincount(isl,sc*arr,ni)/np.maximum(np.bincount(isl,arr,ni),1e-12); li=isl[LF]; cn=np.bincount(li,minlength=ni); cen=np.c_[np.bincount(li,U[:,0],ni),np.bincount(li,U[:,1],ni)]/cn[:,None]
U=cen[li]+(U-cen[li])*ks[li][:,None]; uv.foreach_set('uv',U.astype('f4').ravel()); print('UV-Inseln',ni,'%.0f s'%(time.time()-t0))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0009,rotate=True,scale=True); bpy.ops.object.mode_set(mode='OBJECT')
# ---- bake
S.render.engine='CYCLES'; S.cycles.use_denoising=False
w=bpy.data.worlds.new('w'); S.world=w
mats=list(me.materials); orig={}; img={}
for m in mats:
    t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); orig[m]=(b,o)
SZ={'col':TEX*2}
def tgt(k,cs):
    z_=SZ.get(k,TEX); im=bpy.data.images.new(k,z_,z_,float_buffer=False); im.colorspace_settings.name=cs; img[k]=im
    for m in mats:
        t=m.node_tree; q=t.nodes.get('BK') or t.nodes.new('ShaderNodeTexImage'); q.name='BK'; q.image=im; t.nodes.active=q
def px(k): z_=SZ.get(k,TEX); a=np.empty(z_*z_*4,'f4'); img[k].pixels.foreach_get(a); return a.reshape(z_,z_,4)[::-1,:,:3].copy()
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
me.uv_layers.remove(me.uv_layers['UVMap']); me.uv_layers['Bake'].name='UVMap'; me.uv_layers['UVMap'].active=True; me.uv_layers['UVMap'].active_render=True
def sv(a,f): Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f)
os.makedirs('tex',exist_ok=True)
ao=px('ao')[:,:,:1]; ao=np.asarray(Image.fromarray((np.clip(ao[:,:,0],0,1)*255).astype('u1')).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1)),'f4')[:,:,None]/255
emi=px('emi'); em=(emi.max(2,keepdims=True)>.05)
up_=lambda q:np.repeat(np.repeat(q,2,0),2,1)
col=px('col')*np.where(up_(em),.35,.74+.26*up_(ao))
T={'BaseColor':col,'ORM':np.dstack([np.where(em[:,:,0],1,ao[:,:,0]),px('rough')[:,:,0],px('metal')[:,:,0]]),'Normal':px('nrm'),'Emissive':emi}
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fuellen import alle; T=alle(T)      # keine schwarzen Raender
def finalmat(res,suf):
    m=bpy.data.materials.new(f'M_{name}{suf}')
    try: m.use_nodes=True
    except Exception: pass
    t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); I={}
    for k,a in T.items():
        f=os.path.abspath(f'tex/T_{name}{suf}_{k}.png'); sv(a,f)
        r_={'BaseColor':res*2,'Normal':res,'ORM':res//2 if suf else res,'Emissive':res//2}[k]; q=Image.open(f)
        if q.size[0]!=r_: q.resize((r_,r_),Image.LANCZOS).save(f)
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
a_=lo.data.attributes['teil']; ids=np.empty(len(lo.data.polygons),'i4'); a_.data.foreach_get('value',ids); uq,inv=np.unique(ids,return_inverse=True)
m0=lo.data.materials[0]; lo.data.materials.clear()
for u in uq: q=bpy.data.materials.new('T%05d'%u); lo.data.materials.append(q)
lo.data.polygons.foreach_set('material_index',inv.astype('i4'))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
LP={int(o.data.materials[o.data.polygons[0].material_index].name[1:6]):o for o in bpy.context.selected_objects if len(o.data.polygons)}
key=sorted(LP); I2=[dict(IN[k],raw=tris(LP[k])) for k in key]; T2=plan(I2,MO,.016)
for j,k in enumerate(key):
    if j in T2: reduce_(LP[k],T2[j])
    else: bpy.data.objects.remove(LP[k])
keep=[LP[k] for j,k in enumerate(key) if j in T2]
bpy.ops.object.select_all(action='DESELECT')
for o in keep: o.select_set(True)
lo=max(keep,key=tris); bpy.context.view_layer.objects.active=lo; bpy.ops.object.join(); lo.name=name+'_Handy'; lo.data.name=lo.name
lo.data.materials.clear(); lo.data.materials.append(m0); lo.data.polygons.foreach_set('material_index',[0]*len(lo.data.polygons)); print('Handy',tris(lo),'Teile',len(keep))
for o in (ob,lo): o.data.attributes.remove(o.data.attributes['teil'])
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
bone('staff_tip',c.top,(c.top[0],c.top[1],c.top[2]+.1),'hand.L' if MIR else 'hand.R')   # socket for effects
bpy.ops.object.mode_set(mode='OBJECT')
for o in (ob,lo): o.parent=ar; m=o.modifiers.new('Armature','ARMATURE'); m.object=ar
# ---- animation
FPS=30; S.render.fps=FPS; PB=ar.pose.bones
from mathutils import Quaternion
for b in PB: b.rotation_mode='QUATERNION'
leg_=J['hip']; X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
Q=lambda ax,deg:Quaternion(ax,math.radians(deg)); LEG={}
gn={g.index:g.name for g in ob.vertex_groups}
for sd in 'LR':
    h_=ad.bones['thigh.'+sd].head_local.copy(); k_=ad.bones['shin.'+sd].head_local.copy(); a_=ad.bones['foot.'+sd].head_local.copy()
    so=[v.co-a_ for v in ob.data.vertices if v.co.z<.05 and any(gn[g.group]=='foot.'+sd and g.weight>.5 for g in v.groups)]
    LEG[sd]=dict(h=h_,k=k_,a=a_,sole=so)
def ankle_z(sd,q):                      # Knoechelhoehe, damit die Sohle genau den Boden beruehrt
    return -min((q@p).z for p in LEG[sd]['sole'])
def legik(sd,R,mv,feet):
    L=LEG[sd]; dy,lift,pitch=feet.get(sd,(0,0,0)); qf=Q((1,0,0),pitch); hb=ad.bones['hips'].head_local; qh=R.get('hips',Quaternion())
    A_=Vector((L['a'].x,L['a'].y+dy,ankle_z(sd,qf)+lift)); P0=hb+Vector(mv)+qh@(L['h']-hb); d=A_-P0
    l1=(L['k']-L['h']).length; l2=(L['a']-L['k']).length; D=min(d.length,(l1+l2)*.9995); d.normalize()
    f=Vector((0,-1,0)); f=(f-d*f.dot(d)).normalized(); x=(l1*l1-l2*l2+D*D)/(2*D); K=P0+d*x+f*math.sqrt(max(0,l1*l1-x*x)); A2=P0+d*D
    q1=(L['k']-L['h']).rotation_difference(K-P0); q2=(L['a']-L['k']).rotation_difference(A2-K)
    R['thigh.'+sd]=qh.inverted()@q1; R['shin.'+sd]=q1.inverted()@q2; R['foot.'+sd]=q2.inverted()@qf
def anim(nm,sec,fn,step=2):
    act=bpy.data.actions.new(nm); ar.animation_data_create(); ar.animation_data.action=act; N=round(sec*FPS); last={}
    for f in range(0,N+1,step):
        R={}
        def r(b,ax,deg):
            if name=='Moosbart' and b.startswith('hat'): deg*=.3
            if MIR: b=swp(b); deg=deg if ax==X else -deg
            if b in PB: R[b]=Quaternion(ax,math.radians(deg))@R.get(b,Quaternion())
        o_=fn(min(1,f/N),r); mv,feet=(o_ if isinstance(o_,tuple) and len(o_)==2 else (o_,{}))
        if MIR: mv=(-mv[0],mv[1],mv[2]); feet={swp('x.'+k)[-1]:v for k,v in feet.items()}
        for sd in 'LR': legik(sd,R,mv,feet)
        for b in PB:
            q=b.bone.matrix_local.to_quaternion(); v=q.inverted()@R.get(b.name,Quaternion())@q
            if b.name in last and last[b.name].dot(v)<0: v.negate()
            last[b.name]=v.copy(); b.rotation_quaternion=v; b.keyframe_insert('rotation_quaternion',frame=f)
        hb=PB['hips']; hb.location=hb.bone.matrix_local.to_3x3().inverted()@Vector(mv); hb.keyframe_insert('location',frame=f)
    ar.animation_data.action=None; t=ar.animation_data.nla_tracks.new(); t.name=nm; st=t.strips.new(nm,0,act); t.mute=True
    for b in PB: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0)
def sway(r,p,a=1):
    r('hat1',X,3*a*sin(p-.6)); r('hat2',X,6*a*sin(p-1.2)); r('hat2',Y,3*a*sin(p-.9)); r('beard1',X,2*a*sin(p-.5)); r('beard2',X,4*a*sin(p-1.1)); r('hair1',X,2*a*sin(p-.5)); r('hair2',X,4*a*sin(p-1.1))
def idle(t,r):
    p=2*pi*t; b=sin(p); r('spine',X,1.0*b); r('chest',X,1.6*b); r('head',X,-1.8*b); r('head',Z,4*sin(p)*.6); r('upper_arm.L',Y,3+2*b); r('forearm.L',X,-6-3*b); r('upper_arm.R',X,-1.5*b); r('hand.R',X,-1.1*b); sway(r,p,.8); return (0,0,-.006*leg_*(1-b))
STEP=.26*leg_       # halbe Schrittlaenge
def walk(t,r):
    p=2*pi*t; feet={}
    for s_,o in (('L',0),('R',.5)):     # Standphase 60 %, gleichmaessig nach hinten (kein Rutschen)
        u=(t+o)%1
        if u<.6: y=STEP*(-1+2*u/.6); feet[s_]=(y,0,-14*ss(.10,0,u)+24*ss(.42,.6,u))
        else:
            v=(u-.6)/.4; e=v*v*(3-2*v); feet[s_]=(STEP*(1-2*e),(.07 if name=='Moosbart' else .10)*leg_*sin(pi*v)**1.3,24*(1-ss(0,.55,v))-14*ss(.55,1,v))
    q=p-.3*pi
    r('hips',Z,5*cos(p)); r('hips',Y,2*sin(q)); r('spine',X,4); r('chest',Z,-9*cos(p)); r('head',Z,4*cos(p)); r('head',X,-3); r('upper_arm.L',X,22*cos(p)); r('forearm.L',X,-16+8*cos(p)); r('upper_arm.R',X,-7-7*cos(p)); r('forearm.R',X,-6); r('hand.R',X,9+7*cos(p)); sway(r,2*p,1.5); return (.012*sin(q),0,-leg_*(.052+.02*cos(2*p))),feet
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: u=ss(a,b,t); return x+(y-x)*u
    return ks[-1][1]
def cast(t,r):
    up=key(t,[(0,0),(.32,1),(.5,.55),(.72,.55),(1,0)]); th=key(t,[(0,0),(.32,-.6),(.48,1),(.72,.9),(1,0)])
    r('spine',X,9*th); r('chest',X,11*th); r('chest',Z,14*th); r('head',X,-14*th); r('head',Z,-8*th)
    r('upper_arm.R',X,-62*up-10*max(0,th)); r('forearm.R',X,-30*up); r('hand.R',X,92*up+18*max(0,th)-20*th)
    r('upper_arm.L',X,-70*max(0,th)-10*up); r('upper_arm.L',Y,-10*up); r('forearm.L',X,-22*max(0,th)-25*up*(1-max(0,th))); r('hand.L',X,-45*max(0,th))
    r('hat1',X,-10*th); r('hat2',X,-22*th); r('beard1',X,-6*th); r('beard2',X,-14*th); r('hair1',X,-10*th); r('hair2',X,-18*th); return (0,-.06*th*leg_,-.05*leg_*max(0,th)-.01*leg_)
def hit(t,r):
    k=key(t,[(0,0),(.22,1),(.5,.45),(1,0)]); r('spine',X,-13*k); r('chest',X,-13*k); r('chest',Z,12*k); r('head',X,20*k); r('upper_arm.L',Y,-35*k); r('forearm.L',X,-35*k); r('upper_arm.R',X,-12*k); r('hand.R',X,30*k)
    r('hat1',X,16*k); r('hat2',X,30*k); r('beard2',X,-20*k); r('hair2',X,22*k); return (0,.07*k*leg_,-.05*leg_*k)
def win(t,r):
    p=2*pi*t; b=.5-.5*cos(p); h=max(0,sin(p*2-pi/2)) if .25<t<.75 else 0
    r('upper_arm.R',X,-52-26*b); r('forearm.R',X,-28); r('hand.R',X,80+26*b); r('upper_arm.L',Y,-75-18*b); r('forearm.L',Y,-55-10*b); r('chest',X,-6-3*b); r('head',X,-6-4*b); r('head',Y,5*sin(p)); 
    sway(r,2*p,1.8); return (0,0,-.045*leg_*b)
anim('Idle',3,idle,3); anim('Walk',1,walk,1); print('Laufgeschwindigkeit m/s %.2f'%(2*STEP/.6)); anim('Cast',1.5,cast,1); anim('Hit',.7,hit,1); anim('Victory',1.6,win,2)
# ---- export
def export(o,f):
    o.data.validate()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ar.select_set(True); bpy.context.view_layer.objects.active=ar
    for t in ar.animation_data.nla_tracks: t.mute=False
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_image_format='JPEG',export_jpeg_quality=90,export_tangents=False,export_skins=True,export_influence_nb=4,export_yup=True)
    for t in ar.animation_data.nla_tracks: t.mute=True
    print(f,'tris',tris(o),'MB %.2f'%(os.path.getsize(f)/1e6))
export(ob,f'{OUT}{name}_PC.glb'); export(lo,f'{OUT}{name}_Handy.glb')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{name}.blend'))
