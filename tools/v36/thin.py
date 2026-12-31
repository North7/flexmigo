# the clothes with fewer points for the solver, each piece on its own
import bpy,numpy as np,sys
i,o,r=sys.argv[-3:];z=np.load(i);x,T,n0,nt0=z['X'],z['T'],int(z['n0']),int(z['nt0']);bpy.ops.wm.read_factory_settings(use_empty=True);X=[];F=[];n=0
for a,t in((x[:n0],T[:nt0]),(x[n0:],T[nt0:]-n0)):
    me=bpy.data.meshes.new('m');me.from_pydata(a.tolist(),[],t.tolist());ob=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(ob);m=ob.modifiers.new('d','DECIMATE');m.ratio=float(r);m.use_collapse_triangulate=True
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=np.array([q.co[:] for q in e.vertices]);f=np.array([q.vertices[:] for q in e.polygons]);X.append(v);F.append(f+n);n+=len(v)
L=np.linalg.norm(np.concatenate(X)[np.concatenate(F)[:,0]]-np.concatenate(X)[np.concatenate(F)[:,1]],axis=1)*1e3;print('thin',[len(v) for v in X],[len(f) for f in F],'edge mm',np.percentile(L,[1,50,99]).round(1))
np.savez(o,X=np.concatenate(X),T=np.concatenate(F),n0=len(X[0]),nt0=len(F[0]))
