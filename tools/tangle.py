import numpy as np,sys
q=np.load('v9/cloth.npz');T=q['T'];nt0=int(q['nt0']);nA=len(q['X']);T=T[nt0:]
E=np.r_[T[:,:2],T[:,1:],T[:,[2,0]]];f=np.tile(np.arange(len(T)),3);k=np.sort(E,1);o=np.lexsort((k[:,1],k[:,0]));k=k[o];f=f[o];s=(k[1:]==k[:-1]).all(1);A,B=f[:-1][s],f[1:][s]
for n in sys.argv[1:]:
    m=np.memmap('v9/%s.out'%n,'<f4','r');X=m[:len(m)//(3*nA)*3*nA].reshape(-1,nA,3);r=[]
    for i in range(306,len(X),6):
        x=X[i];c=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]);c/=np.linalg.norm(c,axis=1,keepdims=True)+1e-12;r.append(((c[A]*c[B]).sum(1)<-.3).sum())   # edges folded back on themselves
    print(n,len(X),'folded edges mean %.0f max %d'%(np.mean(r),max(r)) if r else '',r)
