# where the cloth is knotted (folded back through itself) draw it smooth instead. python v18/iron.py in.out out.out
import sys,numpy as np,scipy.sparse as sp
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
h=np.load('v18/hang.npz');X0=h['X'];n=len(X0);T=h['T'];Q=np.array(np.memmap(sys.argv[1],'<f4','r').reshape(-1,n,3))
G=sp.coo_matrix((np.ones(len(T)*3),(T.ravel(),np.roll(T,1,1).ravel())),(n,n)).tocsr();G=((G+G.T)>0).astype('f4');A=sp.diags(1/np.asarray(G.sum(1)).ravel())@G;rim=h['rim']<.004;n0=int(h['n0'])
def nr(x):
    c=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]);o=np.stack([sum(np.bincount(T[:,k],c[:,j],n) for k in range(3)) for j in range(3)],1);return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
arm=np.zeros(n,bool);arm[n0:]=(np.abs(X0[n0:,0])>.11)&(X0[n0:,1]>1.20)&(np.abs(X0[n0:,0])<.30)
H=np.zeros((len(Q),n),'f4')
for f,x in enumerate(Q):
    a=nr(x);s=a.copy()
    for _ in range(12):s=A@s
    s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9;k=(((a*s).sum(1)<.45)&arm).astype('f4')
    k=(A@k>.2).astype('f4')
    for _ in range(5):k=np.maximum(k,(A@k>.12))
    H[f]=k
H=gaussian_filter1d(maximum_filter1d(H,25,axis=0),6,axis=0);print('knotted points per frame',H.sum(1)[::60].round())
for f in range(len(Q)):
    w=H[f][:,None].copy()
    for _ in range(4):w=.5*w+.5*(A@w)
    w=np.clip(w*1.3,0,1)*np.where(rim,.0,1.)[:,None]
    if w.max()<.02:continue
    y=Q[f].copy()
    for _ in range(70):y=y+w*(A@y-y)
    Q[f]=y
Q.astype('<f4').tofile(sys.argv[2])
