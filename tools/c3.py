# blender: run the cloth. args: dir motion garment out key=value...
import bpy,bmesh,numpy as np,sys,struct,time,os
a=sys.argv[sys.argv.index('--')+1:];D=a[0]+'/v9/';mo,gn,out=a[1:4];K=dict(q.split('=') for q in a[4:]);fl=lambda k,d:float(K.get(k,d))
from mathutils.kdtree import KDTree
z=np.load(D+'body.npz');A,V,F,J,W=[z[k] for k in'AVFJW'];M=np.load(D+'track_%s.npz'%mo)['M'];nf=int(fl('n',len(M)));M=M[:nf]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=60;sc.gravity=(0,-9.81,0);sc.frame_start=1;sc.frame_end=nf
def obj(n,v,f):
    m=bpy.data.meshes.new(n);m.from_pydata(v.tolist(),[],[[int(i) for i in q if i>=0] for q in f]);m.update();o=bpy.data.objects.new(n,m);sc.collection.objects.link(o);return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def apply(o,t,**k):
    m=o.modifiers.new(t,t);[setattr(m,x,y) for x,y in k.items()];act(o);bpy.ops.object.modifier_apply(modifier=m.name)
def pc2(o,seq,name):   # seq frames x verts x 3
    fn=D+name+'.pc2';fh=open(fn,'wb');fh.write(b'POINTCACHE2\0'+struct.pack('<iiffi',1,seq.shape[1],1.,1.,len(seq)));fh.write(seq.astype('<f4').tobytes());fh.close()
    m=o.modifiers.new('mc','MESH_CACHE');m.cache_format='PC2';m.filepath=fn;m.frame_start=1;m.forward_axis='POS_Y';m.up_axis='POS_Z';return m
def lbs(V,J,W):
    B=np.einsum('vk,vkij->vij',W,np.zeros((len(V),4,3,4))) if False else None
    S=[]
    for m in M:
        b=np.einsum('vk,vkij->vij',W,m[J]);S.append(np.einsum('vij,vj->vi',b[:,:,:3],V)+b[:,:,3])
    return np.array(S)
# collider body: only what the clothes can touch
arm=(W*np.isin(J,[9,10,11,18,19,20])).sum(1);keep=(V[:,1]>.40)&(V[:,1]<1.56)&(arm<.9);ix=-np.ones(len(V),int);k=np.where(keep)[0];ix[k]=np.arange(len(k));f=ix[F];f=f[(f>=0).all(1)]
o=obj('Body',A[k],f);apply(o,'DECIMATE',ratio=fl('dec',.35))
kd=KDTree(len(V));[kd.insert(p,i) for i,p in enumerate(A)];kd.balance();sn=np.array([kd.find(v.co)[1] for v in o.data.vertices]);bs=lbs(V[sn],J[sn],W[sn]);pc2(o,bs,'body_'+mo)
def collide(o,out_,fr):
    m=o.modifiers.new('col','COLLISION');s=o.collision;s.thickness_outer=out_;s.thickness_inner=.02 if o.name=='Body' else .004;s.cloth_friction=fr;s.use_culling=True;s.damping=.2
collide(o,.0025,fl('fric',8))
if gn=='Tee':
    s=np.load(D+'sim_%s_Shorts.npz'%mo);g=np.load(D+'Shorts.npz');so=obj('Sh',s['X'][0].astype(float),g['F']);pc2(so,s['X'][:nf].astype(float),'shorts_'+mo);collide(so,.002,3)
g=np.load(D+gn+'.npz');GV,GF=g['V'],g['F'];c=obj(gn,GV,GF)
# weights of the pinned rim come from the nearest skin
kn=np.array([[q[1] for q in kd.find_n(p,6)] for p in GV]);
MA=z['MA']
def unpose(P,n):   # A pose -> rest, with the skin's own matrices
    w=np.zeros((len(P),21))
    for q in range(n.shape[1]):
        for r in range(4):np.add.at(w,(np.arange(len(P)),J[n[:,q],r]),W[n[:,q],r]/n.shape[1])
    b=np.einsum('vb,bij->vij',w,MA);R=np.linalg.inv(b[:,:,:3]);return np.einsum('vij,vj->vi',R,P-b[:,:,3]),w
GR,GW=unpose(GV,kn);seq=np.array([np.einsum('vij,vj->vi',(b:=np.einsum('vb,bij->vij',GW,m))[:,:,:3],GR)+b[:,:,3] for m in M]);pc2(c,seq,gn+'_'+mo)
bm=bmesh.new();bm.from_mesh(c.data);rim=np.array([v.is_boundary for v in bm.verts]);bm.free()
pin=np.zeros(len(GV))
if gn=='Shorts':pin=np.clip((GV[:,1]-.985)/.012,0,1)
else:
    top=GV[rim&(GV[:,1]>1.40)];d=np.sqrt(((GV[:,None]-top[None,::3])**2).sum(2).min(1));pin=np.clip(1-d/.008,0,1)*fl('collar',.25)
vg=c.vertex_groups.new(name='pin');[vg.add([i],float(p),'REPLACE') for i,p in enumerate(pin) if p>0]
m=c.modifiers.new('cloth','CLOTH');s=m.settings;s.quality=int(fl('q',10));s.mass=fl('mass',.003);s.air_damping=fl('air',1)
s.tension_stiffness=s.compression_stiffness=fl('ten',60);s.compression_stiffness=fl('comp',fl('ten',60));s.shear_stiffness=fl('shear',12);s.bending_stiffness=fl('bend',.02);s.tension_damping=s.compression_damping=fl('tdamp',5);s.shear_damping=fl('tdamp',5);s.bending_damping=fl('bdamp',.05)
s.vertex_group_mass='pin';s.pin_stiffness=fl('pin',1);cs=m.collision_settings;cs.collision_quality=int(fl('cq',4));cs.distance_min=fl('dist',.0025);cs.use_self_collision=fl('self',1)>0;cs.self_distance_min=fl('sdist',.002);cs.self_friction=2;cs.impulse_clamp=fl('clamp',0)
m.point_cache.frame_start=1;m.point_cache.frame_end=nf
t0=time.time();X=[]
for fr in range(1,nf+1):
    sc.frame_set(fr);e=c.evaluated_get(bpy.context.evaluated_depsgraph_get());q=np.empty(len(GV)*3,'f4');e.data.vertices.foreach_get('co',q);X.append(q.reshape(-1,3))
    if fr%20==0 or fr==nf:print('f',fr,'%.0fs'%(time.time()-t0),'lo',X[-1].min(0).round(2),'hi',X[-1].max(0).round(2),flush=True)
X=np.array(X);np.savez(D+out+'.npz',X=X);np.save(D+'cbody_%s.npy'%mo,bs[-1])
E0=GV[GF[:,0]]-GV[GF[:,1]];L0=np.linalg.norm(E0,axis=1);L1=np.linalg.norm(X[-1][GF[:,0]]-X[-1][GF[:,1]],axis=1);print('stretch',np.quantile(L1/L0,[.01,.1,.5,.9,.99]).round(3))
