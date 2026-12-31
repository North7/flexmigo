# blender: build a loose tee and shorts around the body in its A pose
import bpy,bmesh,numpy as np,sys
D='v9/';z=np.load(D+'body.npz');A=z['A'];V=z['V'];F=z['F'];J=z['J'];W=z['W'];MA=z['MA']
def w(ids):return (W*np.isin(J,ids)).sum(1)
arm=[w([8,9,10,11]),w([17,18,19,20])];leg=[w([3,4,5,6,7]),w([12,13,14,15,16])];head=w([2])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def obj(n,v,f):
    m=bpy.data.meshes.new(n);m.from_pydata(v.tolist(),[],[list(map(int,q)) for q in f]);m.update();o=bpy.data.objects.new(n,m);sc.collection.objects.link(o);return o
def hull(v,grow=0):
    b=bmesh.new();[b.verts.new(p) for p in v];r=bmesh.ops.convex_hull(b,input=b.verts);bmesh.ops.delete(b,geom=[g for g in b.verts if not g.link_faces],context='VERTS');m=bpy.data.meshes.new('h');b.to_mesh(m);b.free();o=bpy.data.objects.new('h',m);sc.collection.objects.link(o)
    if grow:
        v=np.array([p.co for p in m.vertices]);c=v.mean(0);
        for p in m.vertices:p.co=p.co+p.normal*grow
    return o
def closed():
    o=obj('s',A,F);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=0);bmesh.ops.recalc_face_normals(b,faces=b.faces);print('open edges left',sum(e.is_boundary for e in b.edges),'volume',b.calc_volume());b.to_mesh(o.data);b.free();return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def fuse(parts,vox,out,smooth):
    act(parts[0]);[p.select_set(True) for p in parts];bpy.ops.object.join();o=parts[0]
    for t,k in(('REMESH',dict(mode='VOXEL',voxel_size=.005)),('SMOOTH',dict(factor=.5,iterations=smooth)),('DISPLACE',dict(strength=out,mid_level=0)),('REMESH',dict(mode='VOXEL',voxel_size=vox)),('SMOOTH',dict(factor=.5,iterations=12))):
        m=o.modifiers.new(t,t);[setattr(m,a,b) for a,b in k.items()]
        bpy.ops.object.modifier_apply(modifier=m.name)
    return o
def cut(o,fn,vox,name):   # keep fn>0, settle the rim on fn=0, relax along the surface
    b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table();f=fn(np.array([v.co for v in b.verts]))
    bmesh.ops.delete(b,geom=[v for v,q in zip(list(b.verts),f) if q<-vox*.35],context='VERTS')
    # largest piece only
    b.verts.ensure_lookup_table();seen=set();best=[]
    for v in b.verts:
        if v in seen:continue
        st=[v];seen.add(v);c=[v]
        while st:
            for e in st.pop().link_edges:
                for u in e.verts:
                    if u not in seen:seen.add(u);st.append(u);c.append(u)
        if len(c)>len(best):best=c
    best=set(best);bmesh.ops.delete(b,geom=[v for v in b.verts if v not in best],context='VERTS')
    for _ in range(3):
        d=[v for v in b.verts if len(v.link_faces)<2]
        bmesh.ops.delete(b,geom=d,context='VERTS')
    for it in range(14):
        b.verts.ensure_lookup_table();P=np.array([v.co for v in b.verts]);b.normal_update()
        Q=P.copy()
        for i,v in enumerate(b.verts):
            v.index=i
        for i,v in enumerate(b.verts):
            rim=v.is_boundary;nb=[u for e in v.link_edges if (e.is_boundary if rim else True) for u in e.verts if u is not v]
            if nb:Q[i]=P[i]+.5*(np.mean([P[u.index] for u in nb],0)-P[i])
        rim=np.array([v.is_boundary for v in b.verts]);q=Q[rim];e=1e-4;g=np.stack([(fn(q+np.eye(3)[k]*e)-fn(q-np.eye(3)[k]*e))/(2*e) for k in range(3)],1);Q[rim]=q-g*(fn(q)/np.maximum((g*g).sum(1),1e-3))[:,None]
        for v,p in zip(b.verts,Q):v.co=p
    m=bpy.data.meshes.new(name);b.to_mesh(m);b.free();v=np.array([p.co for p in m.vertices]);f=[list(p.vertices) for p in m.polygons]
    L=np.array([np.linalg.norm(v[e.vertices[0]]-v[e.vertices[1]]) for e in m.edges]);print(name,len(v),len(f),'edge mm',(np.quantile(L,[0,.05,.5,.95,1])*1000).round(1));bpy.data.objects.remove(o);return obj(name,v,f)
body=obj('Body',A,F)
def sub(mask):
    k=np.where(mask)[0];ix=-np.ones(len(A),int);ix[k]=np.arange(len(k));f=ix[F];f=f[(f>=0).all(1)];return obj('s',A[k],f)
VT,VS=.0072,.0072
# --- tee
torso=(arm[0]+arm[1]<.25)&(V[:,1]>.93)&(V[:,1]<1.44)
parts=[hull(A[torso&(V[:,1]<1.33)],.010),hull(A[torso&(V[:,1]>1.18)],.0),closed(),hull(A[(arm[0]+arm[1]<.01)&(V[:,1]<1.03)&(V[:,1]>.84)],.020)]
for s in(0,1):parts.append(hull(A[(arm[s]>.55)&(V[:,1]>1.13)],.004))
AX=[MA[b][:,:3]@np.array([0,-1,0]) for b in(8,17)];SH=[MA[b]@np.r_[[(.162,-.162)[i],1.393,-.004],1] for i,b in enumerate((8,17))]
def tee(p):
    x,y,zz=p.T;a1=1.478-.45*(zz+.02)-y;a2=np.hypot(x,(zz+.01)*.6)-.086;kk=.05;h=np.clip(.5+.5*(a1-a2)/kk,0,1);d=a2+(a1-a2)*h+kk*h*(1-h)
    for a,o in zip(AX,SH):
        q=p-o;l=q@a;r=np.linalg.norm(q-l[:,None]*a,axis=1);d=np.minimum(d,np.maximum(.180-l,np.where((r<.115)&(np.abs(x)>.19),-1.,1.)))
    return np.minimum(y-.885,d)
T=cut(fuse(parts,VT,.007,22),tee,VT,'Tee')
# --- shorts
hip=(arm[0]+arm[1]<.01)&(V[:,1]<1.03)&(V[:,1]>.80)
parts=[hull(A[hip],.006),closed()]
for s in(0,1):parts.append(hull(A[(leg[s]>.75)&(V[:,1]>.52)&(V[:,1]<.93)&(np.abs(A[:,0])>.012)],.014))
LX=[MA[b][:,:3]@np.array([0,-1,0]) for b in(3,12)];HP=[MA[b]@np.r_[[(.087,-.087)[i],.889,0],1] for i,b in enumerate((3,12))]
def sh(p):
    s=np.where(p[:,0]>0,.315-(p-HP[0])@LX[0],.315-(p-HP[1])@LX[1]);return np.minimum(1.005-p[:,1],s)
H=cut(fuse(parts,VS,.006,22),sh,VS,'Shorts')
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//')+'x.blend' if False else sys.argv[-1]+'/v9/garm.blend')
for o in(T,H):
    m=o.data;np.savez(D+o.name+'.npz',V=np.array([v.co for v in m.vertices]),F=np.array([(list(p.vertices)+[-1])[:4] for p in m.polygons]))
# picture
sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1400;sc.render.resolution_y=900;sc.display.shading.show_cavity=True;sc.display.shading.color_type='OBJECT'
body.color=(.8,.55,.42,1);T.color=(.85,.85,.82,1);H.color=(.25,.3,.42,1)
from mathutils import Matrix,Vector
def shot(n,eye,tgt,fr):
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=fr;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);d=(Vector(eye)-Vector(tgt)).normalized();x=Vector((0,1,0)).cross(d).normalized();y=d.cross(x);o.matrix_world=Matrix.Translation(eye)@Matrix((x,y,d)).transposed().to_4x4();sc.camera=o;sc.render.filepath=sys.argv[-1]+'/v9/'+n+'.png';bpy.ops.render.render(write_still=True)
shot('g1',(0,1.05,3),(0,1.05,0),1.5);shot('g2',(-2,1.3,-2.4),(0,1.05,0),1.5)
