# Her breast, larger .
# A breast is fat lying on the chest muscle: only what is outside the muscle grows - the skin and the see-through shell. Ribs and muscles are not touched.
# The shape is MakeHuman's own: the difference between her body and the same body with the smallest breasts (v24 fem2 - femflat), added K more times.
# python v30/bust.py <fem.bin as it was> <walker (for fem.json)> <out fem.bin> K
import sys,json,numpy as np
from scipy.spatial import cKDTree
src,D,out,K=sys.argv[1],sys.argv[2].rstrip('/')+'/',sys.argv[3],float(sys.argv[4]);PU,PL=(float(sys.argv[5]),float(sys.argv[6])) if len(sys.argv)>6 else (1.15,2.8);FJ=json.load(open(D+'fem.json'));FR=np.frombuffer(open(src,'rb').read(),'<i2').reshape(-1,3).copy();fo=np.r_[0,np.cumsum(FJ['n'])];assert fo[-1]==len(FR);up=FJ['up']
A=np.load('v24/fem2_full.npz')['PA']*up;F=np.load('v24/femflat_full.npz')['PA']*up;B=A-F
# evened out over 1 cm by distance, so a larger breast stays round and the nipple does not turn into a point
near=np.linalg.norm(B,axis=1)>1e-4;T=cKDTree(A);ix=np.where((A[:,1]>1.12)&(A[:,1]<1.42)&(A[:,2]>-.02)&(np.abs(A[:,0])<.19))[0];Bs=np.zeros_like(B)
Tc=cKDTree(A[ix])
# area weight per point: the mesh is much denser at the nipple
d9=Tc.query(A[ix],k=7)[0][:,1:].mean(1);aw=d9**2
for a,nb in zip(ix,Tc.query_ball_point(A[ix],.03)):
    nb=np.array(nb);w=np.exp(-.5*(np.linalg.norm(A[ix][nb]-A[a],axis=1)/.010)**2)*aw[nb];Bs[a]=(w[:,None]*B[ix][nb]).sum(0)/w.sum()
# scaled up as it is, the difference is a cone. A breast is a mound of fat hanging from the chest wall: full and round below, a long easy slope above. The height at the tip stays, the sides are filled out
mg=np.linalg.norm(Bs[ix],axis=1);top=mg.max();tip=np.median(A[ix][mg>.93*top][:,1]);print('tip at y %.3f'%tip)
r=np.clip(mg/top,0,1);yy=A[ix][:,1];lo=np.clip((tip+.015-yy)/.045,0,1);lo=lo*lo*(3-2*lo);p=PU+(PL-PU)*lo;g=(1-(1-r)**p)/np.maximum(r,1e-6);Bs[ix]*=g[:,None]
for _ in range(2):   # and evened out once more, so the slope has no kink
    B2=Bs.copy()
    for a,nb in zip(ix,Tc.query_ball_point(A[ix],.022)):
        nb=np.array(nb);w=np.exp(-.5*(np.linalg.norm(A[ix][nb]-A[a],axis=1)/.0085)**2)*aw[nb];B2[a]=(w[:,None]*Bs[ix][nb]).sum(0)/w.sum()
    Bs=B2
Bs*=top/np.linalg.norm(Bs,axis=1).max()
for q,nm in((0,'skin'),(4,'shell')):
    X=FR[fo[q]:fo[q+1]]*1e-4;m=(X[:,1]>1.12)&(X[:,1]<1.42)&(X[:,2]>-.02)&(np.abs(X[:,0])<.165);d,j=Tc.query(X[m],k=8);w=np.exp(-.5*(d/.006)**2)*aw[j]+1e-12;s=(w[:,:,None]*Bs[ix][j]).sum(1)/w.sum(1)[:,None];s*=np.clip((.03-d[:,0])/.015,0,1)[:,None]
    X[m]+=K*s;FR[fo[q]:fo[q+1]]=np.round(X*1e4).astype('<i2');print('%s: %d points moved over 1 mm, most %.1f mm (she had %.1f)'%(nm,(np.linalg.norm(K*s,axis=1)>.001).sum(),1e3*np.linalg.norm(K*s,axis=1).max(),1e3*np.linalg.norm(s,axis=1).max()))
open(out,'wb').write(FR.tobytes())
