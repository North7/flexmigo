# how deep the shoulder cloth lies inside the body, through the simulated frames. args: moves
import numpy as np,sys;sys.path.insert(0,'v11');from kp import posed
from scipy.spatial import cKDTree
z=np.load('v11/body.npz');SV,SJ,SW,SF=z['V'],z['J'].astype(int),z['W'],z['F']
for mv in sys.argv[1:]:
    q=np.load('v11/sim/%s_cloth.npz'%mv);nA=len(q['X']);X=q['X'];sel=np.where((np.arange(nA)>=int(q['n0']))&(X[:,1]>1.25)&np.isfinite(X).all(1))[0]
    m=np.memmap('v11/sim/%s.out'%mv,'<f4','r');Z=m[:len(m)//(3*nA)*3*nA].reshape(-1,nA,3);M=np.load('v11/sim/track_%s.npz'%mv)['M'];print(mv,len(Z),len(sel))
    for f in range(0,len(Z),max(1,len(Z)//16)):
        s=posed(M[f],SV,SJ,SW);c=np.cross(s[SF[:,1]]-s[SF[:,0]],s[SF[:,2]]-s[SF[:,0]]);n=np.zeros_like(s);[np.add.at(n,SF[:,k],c) for k in range(3)];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        x=np.asarray(Z[f][sel]);d,j=cKDTree(s).query(x,k=4);g=np.einsum('vki,vki->vk',x[:,None]-s[j],n[j]).max(1);b=g<-.004;print(f,'inside',b.sum(),'left/right',(b&(x[:,0]>0)).sum(),(b&(x[:,0]<0)).sum(),'deepest mm %.0f'%(-g.min()*1000),'mean rest pos',X[sel][b].mean(0).round(2) if b.any() else '')
