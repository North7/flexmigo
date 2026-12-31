import sys,time,numpy as np;from frontend import App
z=np.load(sys.argv[1]);V,F=z['V'],z['F'];app=App.create('tet')
from collections import defaultdict
par=np.arange(len(V))
def find(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
for a,b,c in F:
    r=find(a);par[find(b)]=r;par[find(c)]=r
r=np.array([find(i) for i in range(len(V))]);u,c=np.unique(r,return_counts=True);print('shells',c);k=r==u[c.argmax()];mp=-np.ones(len(V),int);mp[k]=np.arange(k.sum());F=mp[F[k[F].all(1)]];V=V[k]
print('volume L',np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]])).sum()/6*1e3)
t=time.time();m=app.mesh.create.tri(V,F) if hasattr(app.mesh,'create') and hasattr(app.mesh.create,'tri') else app.mesh.create_tri(V,F) if hasattr(app.mesh,'create_tri') else None
if m is None:
    print([x for x in dir(app.mesh) if x[0]!='_']);from frontend._mesh_ import TriMesh;m=TriMesh.create(V,F,app.cache_dir)
q=m.tetrahedralize(backend='tetgen',max_volume=(float(sys.argv[3])**3)/6*1.4);X,S,T=q;print('tet s',round(time.time()-t,1),'pts',len(X),'surface tris',len(S),'tets',len(T),'surface pts',len(np.unique(S)))
a=X[T];vol=np.einsum('ij,ij->i',a[:,1]-a[:,0],np.cross(a[:,2]-a[:,0],a[:,3]-a[:,0]))/6;print('vol cm3 pct',np.percentile(vol*1e6,[0,1,50,100]));np.savez(sys.argv[2],X=X,S=S,T=T)
