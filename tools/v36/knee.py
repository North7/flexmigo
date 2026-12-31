import numpy as np,sys;P='../ppf';O=P+'/dl/root/out/';from scipy.spatial import cKDTree
s=np.load(P+'/b/solid.npz');X,T,S,R=s['X'],s['T'],s['S'],s['R'];sf=np.unique(S);Q=np.load(O+'old_bsquat_body.npy')[2].astype(float);F=np.load(O+'tri_old.npy');n=np.zeros_like(Q);fn=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]])
for a in range(3):np.add.at(n,F[:,a],fn)
n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;i=sf[(R[sf,1]>.38)&(R[sf,1]<.56)];tr=cKDTree(Q);v=lambda Y:np.linalg.det(np.stack([Y[T[:,k]]-Y[T[:,0]] for k in(1,2,3)],2))/6*1e3;nb=cKDTree(X[i]).query(X[i],k=14)[1]
for t in sys.argv[1:]:
    B=np.load(O+t+'_body.npy').astype(float)[21];d,j=tr.query(B[i]);h=((B[i]-Q[j])*n[j]).sum(1)*1e3;print(t,'litres %.1f'%v(B).sum(),'inside out',(v(B)<0).sum(),'knee stands out mm 95%% %.0f max %.0f, hollow %.0f, bumpiness %.1f'%(np.percentile(h,95),h.max(),np.percentile(h,2),np.abs(h-h[nb].mean(1)).mean()))
