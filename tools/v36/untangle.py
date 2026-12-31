# start clothes free of crossings: where cloth passes through itself or the skin, that patch is eased flat and set 3 mm clear of the skin again. untangle.py <P>
import sys,os,numpy as np;from scipy.sparse import coo_matrix,diags;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
P=sys.argv[1];sys.argv=sys.argv[:2]
from cloth0 import near;from cross import hits,edges
O=P+'/dl/root/out/';z=dict(np.load(O+'cloth0.npz'));q=np.load(P+'/b/solid.npz');V,S=q['X'],q['S'];X=z['X'].astype(float);T=z['T'];n0,nt=int(z['n0']),int(z['nt0']);n=len(X);E=edges(T);A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();G=diags(1/np.asarray(A.sum(1)).ravel())@A;BE=edges(S);x=X.copy()
def bad(x):
    m=np.zeros(n);c=[]
    h=hits(x,E,x,T,True);c.append(len(h));m[E[h[:,0]].ravel()]=1;m[T[h[:,1]].ravel()]=1
    h=hits(x,E,V,S,False);c.append(len(h));m[E[h[:,0]].ravel()]=1
    h=hits(V,BE,x,T,False);c.append(len(h));m[T[h[:,1]].ravel()]=1
    return m,c
for r in range(25):
    m,c=bad(x);print(r,c,end=' | ')
    if not sum(c):break
    for _ in range(2+r//4):m=np.minimum(m+G@m*2,1)
    for _ in range(6):x+=(.6*m)[:,None]*(G@x-x)
    i=np.where(m>0)[0]
    for _ in range(12):
        s,_q,nn=near(x[i],V,S);o=(s<.003)&(s>-.03)
        if not o.any():break
        x[i[o]]+=nn[o]*(.0032-s[o])[:,None]
print('\nmoved mm',np.linalg.norm(x-X,axis=1).max().round(4)*1e3,'points',(np.linalg.norm(x-X,axis=1)>1e-4).sum());z['X']=x;np.savez(O+'cloth0.npz',**z)
