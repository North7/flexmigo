# body through body: deepest point of forearm+hand / foot+shank inside trunk, thigh or the other side, mm, per movement
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp,rest
from rest import BV,BJ,BW,dom,K
from concurrent.futures import ProcessPoolExecutor
G=dict(armL=[10,11],armR=[19,20],trunk=[0,1],thL=[3,4],thR=[12,13],shL=[5,6],shR=[14,15])
S={k:np.isin(dom,v) for k,v in G.items()}
T_=np.load('v11/body.npz')['F'].astype(int)
def nrm(X,T):
    n=np.zeros_like(X);f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);[np.add.at(n,T[:,i],f) for i in range(3)];return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
PR=[('armL','trunk'),('armR','trunk'),('armL','thL'),('armR','thR'),('armL','thR'),('armR','thL'),('armL','armR'),('thL','thR'),('shL','shR'),('shL','thR'),('shR','thL'),('armL','shL'),('armR','shR')]
def run(m):
    F=frames(m);w={}
    for t in np.arange(12)/12:
        X=kp.posed(mats(K,F,t),BV,BJ,BW,MV.index(m)>=12);n=nrm(X,T_)
        for a,b in PR:
            A=X[S[a]];B=X[S[b]];d,q=cKDTree(B).query(A,distance_upper_bound=.05);k=np.isfinite(d)
            if a[:2]==b[:2]=='th':k&=BV[S[a]][:,1]<.74
            if not k.any():continue
            D=((A[k]-B[q[k]])*n[S[b]][q[k]]).sum(1);D=np.where(np.abs(D)>.6*d[k],D,0);v=-D.min()*1e3
            if v>w.get((a,b),(4,))[0]:w[a,b]=(round(v),round(float(t),2))
    return m,w
if __name__=='__main__':
    print([k for k in dir(rest) if k[0]=='B'])
    with ProcessPoolExecutor(6) as e:
        for m,w in e.map(run,sys.argv[1:] or MV):
            if w:print(m,', '.join('%s-%s %d@%s'%(*k,*v) for k,v in sorted(w.items(),key=lambda x:-x[1][0])[:6]))
