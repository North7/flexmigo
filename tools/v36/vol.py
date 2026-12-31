import sys,numpy as np;P,m,tag=sys.argv[1:4];s=np.load(P+'/b/solid.npz');T,X=s['T'],s['X'];R=s['R'][T].mean(1);d=lambda Y:np.linalg.det(np.stack([Y[T[:,k]]-Y[T[:,0]] for k in(1,2,3)],2))/6*1e3
B=np.load(P+'/dl/root/out/%s_body.npy'%tag).astype(float);h=(R[:,1]>.8)&(R[:,1]<1.02)
print(tag,'frames',len(B),'litres',[round(d(b).sum(),1) for b in B[::3]],'last',round(d(B[-1]).sum(),1),'hip',round(d(X)[h].sum(),1),'->',round(d(B[-1])[h].sum(),1),'inside out',(d(B[-1])<0).sum())
