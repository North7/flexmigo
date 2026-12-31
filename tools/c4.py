# blender: picture of a sim. args: dir motion out.png frames(a,b) angles(deg,deg) sim1[:garm] sim2...   zoom via y0,y1
import bpy,numpy as np,sys
from mathutils import Matrix,Vector
a=sys.argv[sys.argv.index('--')+1:];D=a[0]+'/v9/';mo,out=a[1:3];fr=[int(q) for q in a[3].split(',')];an=[float(q) for q in a[4].split(',')];y0,y1=[float(q) for q in a[5].split(',')];sims=a[6:]
z=np.load(D+'body.npz');V,F,J,W=[z[k] for k in'VFJW'];M=np.load(D+'track_%s.npz'%mo)['M']
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x=int(420);sc.render.resolution_y=int(420*(y1-y0)/.72);sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0];bg.inputs[0].default_value=(.62,.64,.68,1);bg.inputs[1].default_value=.55
def sun(d,e):
    l=bpy.data.lights.new('l','SUN');l.energy=e;l.angle=.12;o=bpy.data.objects.new('l',l);o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(o)
sun((.7,.9,.5),3.0);sun((-.8,.3,-.4),.8)
def mat(c):
    m=bpy.data.materials.new('m');m.use_nodes=True;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.85;return m
MS=mat((.6,.36,.25));MT=mat((.62,.60,.56));MH=mat((.12,.15,.2))
def obj(v,f,m,off):
    me=bpy.data.meshes.new('x');me.from_pydata((v+off).tolist(),[],[[int(i) for i in q if i>=0] for q in f]);me.materials.append(m);me.shade_smooth();sc.collection.objects.link(bpy.data.objects.new('x',me))
c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co
col=0;cells=[]
for si,s in enumerate(sims):
    for f in fr:
        off=np.array([3.*col,0,0]);col+=1;m=M[f];b=np.einsum('vk,vkij->vij',W,m[J]);obj(np.einsum('vij,vj->vi',b[:,:,:3],V)+b[:,:,3],F,MS,off)
        if ':' not in s:
            q=np.load(D+'cloth.npz');k_=len(q['X'])*3;h_=np.memmap(D+s+'.out','<f4','r');X=h_[:len(h_)//k_*k_].reshape(-1,k_//3,3);x=X[min(f,len(X)-1)].astype(float);n0,nt=int(q['n0']),int(q['nt0']);obj(x[:n0],q['T'][:nt],MH,off);obj(x[n0:],q['T'][nt:]-n0,MT,off);cells.append(off);continue
        for q in s.split('+'):
            n,g=q.split(':');X=np.load(D+n+'.npz')['X'];obj(X[min(f,len(X)-1)].astype(float),np.load(D+g+'.npz')['F'],MT if g=='Tee' else MH,off)
        cells.append(off)
i=0
for off in cells:
    for A in an:
        r=np.radians(A);d=Vector((np.sin(r),.12,np.cos(r))).normalized();t=Vector((off[0],(y0+y1)/2,0));x=Vector((0,1,0)).cross(d).normalized();y=d.cross(x);co.matrix_world=Matrix.Translation(t+d*1.4)@Matrix((x,y,d)).transposed().to_4x4();c.ortho_scale=max(.72,y1-y0);c.clip_end=3
        sc.render.filepath=D+'cell_%s_%02d.png'%(out,i);i+=1;bpy.ops.render.render(write_still=True)
