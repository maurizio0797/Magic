"""Baut einen Bewohner: verkleinern, Texturen backen, Skelett, Bewegungen, GLB.
   python bau.py <figur> [zielordner]      Umgebung: MO = Dreiecke im Spiel (14000), TEX = 1024"""
import sys,os,time; from leute import *; import leute
from PIL import Image, ImageFilter; from fuellen import alle
n=sys.argv[1]; OUT=os.path.abspath(sys.argv[2] if len(sys.argv)>2 else '../../Spiel/bewohner'); E_=lambda k,d:int(os.environ.get(k,d)); TEX=E_('TEX',1024); PC=E_('PC',44000); MO=E_('MO',14000); os.makedirs(OUT,exist_ok=True); TMP=os.environ.get('TMP_BAU','/tmp/bau_'+n); os.makedirs(TMP,exist_ok=True)
T00=time.time(); setup(); c=getattr(leute,n)(); S=bpy.context.scene; S.render.threads_mode='FIXED'; S.render.threads=E_('KERNE',2); name=c.name; J=c.J; gr=c.h/1.7
# ---- skin weights + join
use=set()
for w,o in G.parts:
    vs={}
    for v in o.data.vertices:
        d=w(tuple(v.co)) if callable(w) else ({w:1} if isinstance(w,str) else w)
        if 'hips' in d and not any(q.startswith(('shin','foot')) for q in d):   # Rock folgt den Beinen nur teilweise
            d=dict(d); ks_=.85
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
# ---- UV
me=ob.data
for l in [l.name for l in me.uv_layers if l.name!='UVMap']: me.uv_layers.remove(me.uv_layers[l])
q_=me.uv_layers.new(name='Bake',do_init=False); me.uv_layers.active=q_; q_.active_render=False; me.uv_layers['UVMap'].active_render=True   # UVMap = Stickerei-Muster, Bake = fertige Textur
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=0,scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
# Sichtbares bekommt mehr Texturplatz als Verstecktes (je UV-Insel)
t0=time.time(); uv=me.uv_layers['Bake'].data; nl=len(me.loops); U=np.empty(nl*2,'f4'); uv.foreach_get('uv',U); U=U.reshape(-1,2); LV=np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',LV)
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
ao=px('ao')[:,:,:1]; ao=np.asarray(Image.fromarray((np.clip(ao[:,:,0],0,1)*255).astype('u1')).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1)),'f4')[:,:,None]/255
emi=px('emi'); em=(emi.max(2,keepdims=True)>.05)
up_=lambda q:np.repeat(np.repeat(q,2,0),2,1)
col=px('col')*np.where(up_(em),.35,.74+.26*up_(ao))
T={'BaseColor':col,'ORM':np.dstack([np.where(em[:,:,0],1,ao[:,:,0]),px('rough')[:,:,0],px('metal')[:,:,0]]),'Normal':px('nrm'),'Emissive':emi}
T=alle(T); LEUCHT=bool(em.any())      # keine schwarzen Raender
def finalmat(res,suf):
    m=bpy.data.materials.new(f'M_{name}{suf}')
    try: m.use_nodes=True
    except Exception: pass
    t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); I={}
    for k,a in T.items():
        if k=='Emissive' and not LEUCHT: continue
        f=f'{TMP}/T_{name}_{k}.png'; sv(a,f)
        r_={'BaseColor':res*2,'Normal':res,'ORM':res//2 if suf else res,'Emissive':res}[k]; q=Image.open(f)
        if q.size[0]!=r_: q.resize((r_,r_),Image.LANCZOS).save(f)
        im=bpy.data.images.load(f); im.colorspace_settings.name='sRGB' if k in('BaseColor','Emissive') else 'Non-Color'; q=t.nodes.new('ShaderNodeTexImage'); q.image=im; I[k]=q.outputs[0]
    L=t.links; L.new(I['BaseColor'],b.inputs['Base Color']); 
    if LEUCHT: L.new(I['Emissive'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0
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
setmat(lo,finalmat(TEX//2,'_'))
bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active=lo
a_=lo.data.attributes['teil']; ids=np.empty(len(lo.data.polygons),'i4'); a_.data.foreach_get('value',ids); uq,inv=np.unique(ids,return_inverse=True)
m0=lo.data.materials[0]; lo.data.materials.clear()
for u in uq: q=bpy.data.materials.new('T%05d'%u); lo.data.materials.append(q)
lo.data.polygons.foreach_set('material_index',inv.astype('i4'))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
LP={int(o.data.materials[o.data.polygons[0].material_index].name[1:6]):o for o in bpy.context.selected_objects if len(o.data.polygons)}
key=sorted(LP); I2=[dict(IN[k],raw=tris(LP[k])) for k in key]; T2=plan(I2,MO,.014*min(1,gr))
for j,k in enumerate(key):
    if j in T2: reduce_(LP[k],T2[j])
    else: bpy.data.objects.remove(LP[k])
keep=[LP[k] for j,k in enumerate(key) if j in T2]
bpy.ops.object.select_all(action='DESELECT')
for o in keep: o.select_set(True)
lo=max(keep,key=tris); bpy.context.view_layer.objects.active=lo; bpy.ops.object.join(); lo.name=name+'_Handy'; lo.data.name=lo.name
lo.data.materials.clear(); lo.data.materials.append(m0); lo.data.polygons.foreach_set('material_index',[0]*len(lo.data.polygons)); print('Handy',tris(lo),'Teile',len(keep))
lo.data.attributes.remove(lo.data.attributes['teil']); bpy.data.objects.remove(ob); ob=lo; ob.name=ob.data.name=name
# ---- skeleton
ad=bpy.data.armatures.new(name+'_Rig'); ar=bpy.data.objects.new(name+'_Rig',ad); S.collection.objects.link(ar); bpy.context.view_layer.objects.active=ar; bpy.ops.object.mode_set(mode='EDIT')
def bone(b,h,t,p=None):
    e=ad.edit_bones.new(b); e.head=h; e.tail=t
    if p: e.parent=ad.edit_bones[p]
z=lambda k:(0,.01,J[k]); hy=c.H.y; R_=c.R; hb_=J['head']-.6*R_
bone('root',(0,0,0),(0,0,.12)); bone('hips',z('hip'),z('spine'),'root'); bone('spine',z('spine'),z('chest'),'hips'); bone('chest',z('chest'),z('neck'),'spine'); bone('neck',z('neck'),(0,hy*.7+.01,hb_),'chest'); bone('head',(0,hy*.7+.01,hb_),(0,hy*.7+.01,J['head']+R_),'neck')
if 'hat1' in use: h=[tuple(map(float,q)) for q in c.hs]; bone('hat1',h[1],h[2],'head'); bone('hat2',h[2],h[3],'hat1' if name!='Funkel' else 'head')
if 'beard1' in use: zz=J['head']-.75*R_; mid=(zz+c.bz)/2; bone('beard1',(0,hy-.75*R_,zz),(0,hy-.85*R_,mid),'head'); bone('beard2',(0,hy-.85*R_,mid),(0,hy-.85*R_,c.bz),'beard1')
if 'hair1' in use: zz=J['head']-.2*R_; mid=zz*.45+c.hz*.55; bone('hair1',(0,hy+.9*R_,zz),(0,hy+1.1*R_,mid),'head'); bone('hair2',(0,hy+1.1*R_,mid),(0,hy+1.2*R_,c.hz),'hair1')
bone('lid',tuple(map(float,c.auge)),(0,float(c.auge[1])-.05,float(c.auge[2])),'head')
for s in 'LR':
    if 'ohr.'+s in use: bone('ohr.'+s,*[tuple(map(float,q)) for q in c.ohr[s]],'head')
    if 'fluegel.'+s in use: q=1 if s=='L' else -1; bone('fluegel.'+s,(q*.022,.075,c.fluegel),(q*.022,.175,c.fluegel),'chest')
for s in 'LR':
    q=1 if s=='L' else -1; a,b,w_=c.arm[s]; x=c.fx*q; d=(A(w_)-A(b)); d=d/np.linalg.norm(d)*.12
    bone('shoulder.'+s,(.03*q,.01,a[2]+.02),a,'chest'); bone('upper_arm.'+s,a,b,'shoulder.'+s); bone('forearm.'+s,b,w_,'upper_arm.'+s); bone('hand.'+s,w_,tuple(A(w_)+d),'forearm.'+s)
    bone('thigh.'+s,(x*.85,0,J['hip']),(x,-.01,J['knee']),'hips'); bone('shin.'+s,(x,-.01,J['knee']),(x,.015,c.kn),'thigh.'+s); bone('foot.'+s,(x,.015,c.kn),(x,-.13*c.kn/.1,.03*c.kn/.1),'shin.'+s)
bpy.ops.object.mode_set(mode='OBJECT')
for o in (ob,): o.parent=ar; m=o.modifiers.new('Armature','ARMATURE'); m.object=ar
# ---- animation
FPS=30; S.render.fps=FPS; PB=ar.pose.bones
from mathutils import Quaternion
for b in PB: b.rotation_mode='QUATERNION'
leg_=J['hip']; X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
Q=lambda ax,deg:Quaternion(ax,math.radians(deg)); LEG={}
gn={g.index:g.name for g in ob.vertex_groups}
for sd in 'LR':
    h_=ad.bones['thigh.'+sd].head_local.copy(); k_=ad.bones['shin.'+sd].head_local.copy(); a_=ad.bones['foot.'+sd].head_local.copy()
    so=[v.co-a_ for v in ob.data.vertices if v.co.z<.05*max(1,c.kn/.1) and any(gn[g.group]=='foot.'+sd and g.weight>.5 for g in v.groups)]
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
            if b in PB: R[b]=Quaternion(ax,math.radians(deg))@R.get(b,Quaternion())
        o_=fn(min(1,f/N),r); mv,feet=(o_ if isinstance(o_,tuple) and len(o_)==2 else (o_,{}))
        if not c.fluegel:
            for sd in 'LR': legik(sd,R,mv,feet)
        for b in PB:
            q=b.bone.matrix_local.to_quaternion(); v=q.inverted()@R.get(b.name,Quaternion())@q
            if b.name in last and last[b.name].dot(v)<0: v.negate()
            last[b.name]=v.copy(); b.rotation_quaternion=v; b.keyframe_insert('rotation_quaternion',frame=f)
        hb=PB['hips']; hb.location=hb.bone.matrix_local.to_3x3().inverted()@Vector(mv); hb.keyframe_insert('location',frame=f)
    ar.animation_data.action=None; t=ar.animation_data.nla_tracks.new(); t.name=nm; st=t.strips.new(nm,0,act); t.mute=True
    for b in PB: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0)

def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: u=ss(a,b,t); return x+(y-x)*u
    return ks[-1][1]
def sway(r,p,a=1):
    r('hat1',X,3*a*sin(p-.6)); r('hat2',X,6*a*sin(p-1.2)); r('hat2',Y,3*a*sin(p-.9)); r('beard1',X,1.5*a*sin(p-.5)); r('beard2',X,3*a*sin(p-1.1)); r('hair1',X,1.5*a*sin(p-.5)); r('hair2',X,3*a*sin(p-1.1))
LIDW=c.lidw
def blinz(t,r,*zeiten):
    r('lid',X,LIDW*max([gs((t-z)/.018,1) for z in zeiten]+[0]))
def beine_fee(t,r,a=1.):      # die Fee schwebt: Beine haengen locker
    p=2*pi*t
    for s_,o in (('L',0),('R',1.3)): r('thigh.'+s_,X,8*a+5*sin(p+o)+(4 if s_=='L' else -6)); r('shin.'+s_,X,16*a+7*sin(p+o-.7)); r('foot.'+s_,X,34)
frei=[s for s in 'LR' if s not in c.vb]; F_=('R' if 'R' in frei else 'L') if frei and n!='anselm' else ('R' if n=='anselm' else None); fs=1 if F_=='R' else -1       # freie Hand; +Y hebt den rechten Arm zur Seite
def ruhe(t,r,a=1.):
    p=2*pi*t; b=sin(2*p); r('spine',X,.8*b); r('chest',X,1.5*b); r('head',X,-1.6*b); r('upper_arm.L',Y,-1.2*b); r('upper_arm.R',Y,1.2*b); r('forearm.L',X,-1.5*b); r('forearm.R',X,-1.2*b); r('hips',Y,1.2*sin(p)); r('spine',Y,-1.0*sin(p)); sway(r,2*p,.7*a)
    if c.fluegel: beine_fee(t,r)
    return (.010*gr*sin(p),0,-.006*leg_*(1-b))
def idle(t,r):
    mv=ruhe(t,r); lo=key(t,[(0,0),(.12,0),(.22,17),(.40,15),(.52,-3),(.62,-19),(.80,-15),(.92,0),(1,0)]); r('neck',Z,.35*lo); r('head',Z,.75*lo); r('head',Y,.12*lo+2*sin(2*pi*t)); r('head',X,1.5*sin(4*pi*t+1)); blinz(t,r,.13,.44,.47,.83); o=gs((t-.55)/.02,1); r('ohr.L',Z,-16*o); r('ohr.R',Z,14*gs((t-.3)/.02,1)); return mv
STEP=.26*leg_; WS=max(.5,min(1.1,1.0*math.sqrt(leg_/.9))); WS=round(WS*30)/30
def walk(t,r):
    p=2*pi*t; feet={}
    for s_,o in (('L',0),('R',.5)):     # Standphase 60 %, gleichmaessig nach hinten (kein Rutschen)
        u=(t+o)%1
        if u<.6: y=STEP*(-1+2*u/.6); feet[s_]=(y,0,-12*ss(.10,0,u)+22*ss(.42,.6,u))
        else: v=(u-.6)/.4; e=v*v*(3-2*v); feet[s_]=(STEP*(1-2*e),.10*leg_*sin(pi*v)**1.3,22*(1-ss(0,.55,v))-12*ss(.55,1,v))
    q=p-.3*pi; blinz(t,r,.4)
    if c.fluegel: beine_fee(t,r,1.7); r('spine',X,9); r('chest',X,6); r('head',X,-13); r('upper_arm.L',X,14); r('upper_arm.R',X,14); sway(r,p,1.2); return (0,0,.02*sin(p))
    r('hips',Z,5*cos(p)); r('hips',Y,2.2*sin(q)); r('spine',X,3); r('chest',Z,-9*cos(p)); r('head',Z,4*cos(p)); r('head',X,-2); sway(r,2*p,1.4)
    for s_,v in (('L',1),('R',-1)):
        k=1. if s_ not in c.vb and s_==F_ else .22
        r('upper_arm.'+s_,X,v*22*k*cos(p)); r('forearm.'+s_,X,-14*k+v*8*k*cos(p))
        if s_ in c.vb: r('hand.'+s_,X,v*4*cos(p))
    return (.012*gr*sin(q),0,-leg_*(.05+.02*cos(2*p))),feet
def reden(t,r):       # Gespraech: Kopf nickt, die freie Hand erzaehlt mit
    mv=ruhe(t,r,1.3); p=2*pi*t; r('head',X,3.5*sin(3*p)+2.5*sin(5*p+1)); r('head',Y,4*sin(p+.6)+2*sin(4*p)); r('head',Z,5*sin(p)); r('chest',Z,3*sin(p)); blinz(t,r,.21,.68)
    if F_:
        g=key(t,[(0,.35),(.12,1),(.24,.75),(.36,1),(.52,.45),(.64,.95),(.80,.6),(1,.35)]); w=sin(3*p); r('upper_arm.'+F_,X,-26*g); r('upper_arm.'+F_,Y,fs*10*g); r('forearm.'+F_,X,-58*g-7*w); r('forearm.'+F_,Z,fs*(-14+16*sin(2*p))*g); r('hand.'+F_,Y,fs*20*g*sin(2*p+.8)); r('hand.'+F_,X,10*w*g)
    else: r('forearm.L',X,-5*max(0,sin(2*p))); r('forearm.R',X,-4*max(0,sin(3*p)))
    return mv
def gruss(t,r):
    a=key(t,[(0,0),(.20,1),(.78,1),(1,0)]); mv=ruhe(t,r); w=sin(2*pi*4*t)*a; blinz(t,r,.12,.85); r('head',Y,-fs*7*a); r('head',X,-4*a)
    if F_: r('upper_arm.'+F_,Y,fs*66*a); r('upper_arm.'+F_,X,-22*a); r('forearm.'+F_,Y,fs*(82+17*w)*a); r('forearm.'+F_,X,-10*a); r('hand.'+F_,Y,fs*11*w); r('chest',Y,-fs*4*a)
    else: r('spine',X,13*a); r('chest',X,11*a); r('head',X,18*a)         # beide Haende voll: Verbeugung
    return mv
def arbeit(t,r):
    p=2*pi*t; w=c.arbeit; mv=ruhe(t,r); blinz(t,r,.3,.75)
    if w=='haemmern':
        u=(t*2)%1; h=key(u,[(0,0),(.42,1),(.54,1),(.66,-.55),(.76,-.30),(.84,-.50),(1,0)]); r('upper_arm.R',X,-58*h); r('forearm.R',X,-32*h); r('hand.R',X,-22*h); r('spine',X,-5*h+4); r('chest',Z,-9*h); r('head',X,7-5*h); r('upper_arm.L',X,-24); r('forearm.L',X,-36)
    elif w=='laute': z=sin(8*p); r('forearm.R',X,9*z); r('forearm.R',Z,5*z); r('hand.R',X,13*sin(8*p-.6)); r('hand.L',Y,5*sin(4*p)); r('head',Y,8*sin(2*p)); r('head',X,5+3*sin(4*p)); r('chest',Y,3*sin(2*p)); r('hips',Y,3*sin(2*p)); mv=(.03*sin(2*p),0,-.012*(1-cos(4*p)))
    elif w=='angeln': h=key(t,[(0,0),(.40,0),(.50,1),(.62,.35),(.70,.6),(.85,0),(1,0)]); r('upper_arm.R',X,-13*h+2*sin(p)); r('forearm.R',X,-17*h); r('spine',X,-5*h); r('head',X,4-8*h); r('head',Z,14)
    elif w=='lesen': h=key(t,[(0,0),(.12,1),(.88,1),(1,0)]); r('head',X,20*h); r('neck',X,8*h); r('head',Z,(6+4*sin(6*p))*h); r('forearm.L',X,-16*h); r('upper_arm.L',X,-9*h); b=key(t,[(0,0),(.45,0),(.55,1),(.68,1),(.78,0),(1,0)]); r('upper_arm.R',X,-36*b); r('forearm.R',X,-60*b); r('forearm.R',Z,40*b)
    elif w=='schrauben': z=sin(4*p); h=key(t,[(0,0),(.12,1),(.88,1),(1,0)]); r('upper_arm.R',X,-14*h); r('forearm.R',X,(-14+7*z)*h); r('forearm.R',Z,26*h); r('hand.R',Y,24*z*h); r('upper_arm.L',X,-38*h); r('forearm.L',X,-62*h); r('forearm.L',Z,-38*h); r('head',X,18*h); r('head',Z,-6*h)
    elif w=='muenze': h=key(t,[(0,0),(.15,1),(.85,1),(1,0)]); z=max(0,sin(6*p)); r('upper_arm.L',X,-22*h); r('forearm.L',X,(-46-16*z)*h); r('forearm.L',Z,-20*h); r('hand.L',Y,-60*h); r('head',X,(12-12*z)*h); r('head',Z,14*h); r('ohr.L',Z,-9*z); r('ohr.R',Z,9*z)
    elif w=='prosten': h=key(t,[(0,0),(.25,1),(.42,1),(.55,.75),(.72,.75),(1,0)]); d=key(t,[(0,0),(.50,0),(.60,1),(.74,1),(.86,0),(1,0)]); r('upper_arm.L',X,-26*h); r('forearm.L',X,-12*h-8*d); r('forearm.L',Z,-44*d); r('hand.L',X,26*h-52*d); r('head',X,-10*d); r('head',Z,14*d); r('chest',X,-4*h)
    elif w=='leuchten': h=key(t,[(0,0),(.22,1),(.78,1),(1,0)]); r('upper_arm.L',X,-46*h); r('forearm.L',X,-14*h); r('hand.L',X,58*h); r('head',Z,h*24*sin(p*1.5)); r('chest',Z,h*9*sin(p*1.5)); r('spine',X,5*h)
    elif w=='kratzen': h=key(t,[(0,0),(.22,1),(.78,1),(1,0)]); z=sin(12*p)*h; r('upper_arm.L',Y,-62*h); r('upper_arm.L',X,-34*h); r('forearm.L',Y,-122*h+7*z); r('hand.L',Y,-12*z); r('head',Y,13*h); r('head',X,6*h)
    elif w=='spaehen': h=key(t,[(0,0),(.20,1),(.82,1),(1,0)]); r('upper_arm.R',Y,52*h); r('upper_arm.R',X,-52*h); r('forearm.R',Y,96*h); r('forearm.R',Z,46*h); r('chest',Z,h*13*sin(1.5*p)); r('head',Z,h*18*sin(1.5*p)); r('head',X,-3*h)
    elif w=='winken': h=key(t,[(0,0),(.2,1),(.8,1),(1,0)]); r('upper_arm.R',Y,38*h); r('upper_arm.R',X,-34*h); r('forearm.R',X,-60*h); r('forearm.R',Y,(24+20*sin(6*p))*h); r('forearm.L',X,-7*h); r('head',Z,12*h*sin(p)); r('head',X,-5*h)
    elif w=='drehen': r('root',Z,360*ss(.15,.85,t)); r('upper_arm.L',Y,-44*sin(pi*t)); r('upper_arm.R',Y,44*sin(pi*t)); r('head',X,-9*sin(pi*t)); mv=(0,0,.16*sin(pi*t))
    return mv
anim('Idle',5,idle,3); anim('Walk',WS,walk,1); anim('Reden',4,reden,3); anim('Gruss',2,gruss,2); anim('Arbeit',4 if c.arbeit!='haemmern' else 2.4,arbeit,2); print('gang %.2f'%(2*STEP/.6/WS))
# ---- export
def export(o,f):
    o.data.validate(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ar.select_set(True); bpy.context.view_layer.objects.active=ar
    for t in ar.animation_data.nla_tracks: t.mute=False
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_image_format='WEBP',export_image_quality=86,export_tangents=False,export_skins=True,export_influence_nb=4,export_yup=True,export_optimize_animation_size=True)
    print(name,'gang %.2f'%(2*STEP/.6/WS),'Dreiecke',tris(o),'MB %.2f'%(os.path.getsize(f)/1e6),'%.0f s'%(time.time()-T00))
export(ob,f'{OUT}/{name}.glb')
from klein import klein; klein(f'{OUT}/{name}.glb')
