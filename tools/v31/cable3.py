# how near the cable runs to the skin (not counting the hands), for places of the pulley.  python v31/cable.py <walker>
import sys,json,numpy as np;sys.path.insert(0,'v11')
from kp import posed;from scipy.spatial.transform import Rotation as R
W=sys.argv[1]+'/';z=np.load('v11/body.npz');V,J,Wt=z['V'],z['J'].astype(int),z['W'];wk=json.load(open(W+'walk.json'));C=np.array(wk['c0'])
F=np.array(json.load(open(W+(sys.argv[2] if len(sys.argv)>2 else 'cablefly')+'.json'))['frames']);nb=len(F)
hw=(Wt*np.isin(J,[11,20])).sum(1);k=np.where((hw<.3)&(V[:,1]>.6))[0][::2]
S=[]
for f in range(0,62,5):
    Q=R.from_quat(F[:,f,:4]).as_matrix();M=np.concatenate([Q,(F[:,f,4:]-np.einsum('bij,bj->bi',Q,C[:nb]))[:,:,None]],2);p=posed(M,V[k],J[k],Wt[k]);h=M[11][:,:3]@np.array([.26,.812,.0805])+M[11][:,3];fa=F[9,f,4:]-F[11,f,4:];fa=fa/np.linalg.norm(fa);S.append((p,h,fa))
TH=.72
def near(P):   # with the ring of the handle as the page draws it
    o=[]
    for p,h,fa in S:
        u=P-h;u=u/np.linalg.norm(u);un=u;th=np.arccos(np.clip(u@fa,-1,1))
        if th<TH:ax=np.cross(fa,u);ax/=np.linalg.norm(ax);un=R.from_rotvec(ax*TH).apply(fa)
        k0=h+un*.125;c=P-k0;L=np.linalg.norm(c);c/=L;t=np.clip((p-k0)@c,0,L);o.append(np.linalg.norm(p-k0-t[:,None]*c,axis=1).min()*1e3)
    return np.array(o)
for y in(1.35,1.45,1.6,1.8,2.085):
    for zz in(-.35,-.2,-.05,.1):print(y,zz,near(np.array([1.1,y,zz])).round().astype(int).tolist())
