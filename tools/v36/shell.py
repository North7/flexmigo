# closed even hull of the skin (rest pose), drawn in by 1.5 mm
import bpy,bmesh,numpy as np,sys
W,O=sys.argv[-2:]
z=np.load(W);V,F=z['V'],z['F'];bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new('b');me.from_pydata(V.tolist(),[],F.tolist());ob=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(ob)
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);bm.to_mesh(me);print('open',sum(e.is_boundary for e in bm.edges))
m=ob.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.005
m=ob.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=4
m=ob.modifiers.new('r2','REMESH');m.mode='VOXEL';m.voxel_size=.0105
m=ob.modifiers.new('s2','SMOOTH');m.factor=.4;m.iterations=2
m=ob.modifiers.new('t','TRIANGULATE')
e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();n=len(e.vertices);v=np.empty(n*3,'f4');e.vertices.foreach_get('co',v);f=np.empty(len(e.polygons)*3,'i4');e.polygons.foreach_get('vertices',f)
np.savez(O,V=v.reshape(-1,3).astype(float),F=f.reshape(-1,3));print('hull',n,len(f)//3)
