# Her breast, larger .
# A breast is fat lying on the chest muscle: only what is outside the muscle grows - the skin and the see-through shell. Ribs and muscles are not touched.
# The shape is MakeHuman's own: the difference between her body and the same body with the smallest breasts (v24 fem2 - femflat), added K more times.
# python v30/bust.py <fem.bin as it was> <walker (for fem.json)> <out fem.bin> K
import sys,json,numpy as np
from scipy.spatial import cKDTree
src,D,out,K=sys.argv[1],sys.argv[2].rstrip('/')+'/',sys.argv[3],float(sys.argv[4]);FJ=json.load(open(D+'fem.json'));FR=np.frombuffer(open(src,'rb').read(),'<i2').reshape(-1,3).copy();fo=np.r_[0,np.cumsum(FJ['n'])];assert fo[-1]==len(FR);up=FJ['up']
A=np.load('v24/fem2_full.npz')['PA']*up;F=np.load('v24/femflat_full.npz')['PA']*up;B=A-F
# evened out over 1 cm by distance, so a larger breast stays round and the nipple does not turn into a point
near=np.linalg.norm(B,axis=1)>1e-4;T=cKDTree(A);ix=np.where((A[:,1]>1.12)&(A[:,1]<1.42)&(A[:,2]>-.02)&(np.abs(A[:,0])<.19))[0];Bs=np.zeros_like(B)
Tc=cKDTree(A[ix])
# area weight per point: the mesh is much denser at the nipple
d9=Tc.query(A[ix],k=7)[0][:,1:].mean(1);aw=d9**2
for a,nb in zip(ix,Tc.query_ball_point(A[ix],.03)):
    nb=np.array(nb);w=np.exp(-.5*(np.linalg.norm(A[ix][nb]-A[a],axis=1)/.010)**2)*aw[nb];Bs[a]=(w[:,None]*B[ix][nb]).sum(0)/w.sum()
for q,nm in((0,'skin'),(4,'shell')):
    X=FR[fo[q]:fo[q+1]]*1e-4;m=(X[:,1]>1.12)&(X[:,1]<1.42)&(X[:,2]>-.02)&(np.abs(X[:,0])<.165);d,j=Tc.query(X[m],k=8);w=np.exp(-.5*(d/.006)**2)*aw[j]+1e-12;s=(w[:,:,None]*Bs[ix][j]).sum(1)/w.sum(1)[:,None];s*=np.clip((.03-d[:,0])/.015,0,1)[:,None]
    X[m]+=K*s;FR[fo[q]:fo[q+1]]=np.round(X*1e4).astype('<i2');print('%s: %d points moved over 1 mm, most %.1f mm (she had %.1f)'%(nm,(np.linalg.norm(K*s,axis=1)>.001).sum(),1e3*np.linalg.norm(K*s,axis=1).max(),1e3*np.linalg.norm(s,axis=1).max()))
open(out,'wb').write(FR.tobytes())
