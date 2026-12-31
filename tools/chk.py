import numpy as np,sys
q=np.load('v9/cloth.npz');n=len(q['X']);T=q['T'];n0=int(q['nt0'])
for f in sys.argv[1:]:
    X=np.fromfile('v9/'+f+'.out','<f4');X=X[:len(X)//(3*n)*3*n].reshape(-1,n,3);e=np.r_[T[:,:2],T[:,1:]];L=np.linalg.norm(X[0][e[:,0]]-X[0][e[:,1]],axis=1);l=np.linalg.norm(X[-1][e[:,0]]-X[-1][e[:,1]],axis=1);print(f,len(X),'max move/frame mm',(np.abs(np.diff(X[-3:],axis=0)).max()*1000).round(1),'stretch',np.quantile(l/L,[.001,.05,.5,.95,.999]).round(3),X[-1].min(0).round(2),X[-1].max(0).round(2))
