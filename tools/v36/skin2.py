# the fine skin of the product laid on the surface worked out by the solver: each skin point keeps its place on the surface and turns with the patch around it
# skin2.py <P> <move> <body npy> <out> <every>
import sys;sys.path[:0]=['v11'];import numpy as np;from kp import posed,C as JC;from scipy.spatial import cKDTree
P,m,bn,out,ev=sys.argv[1:6];every=int(ev);O=P+'/dl/root/out/';z=np.load(O+m+'_drive.npz');X,S,keys=z['X'],z['S'],z['fr'];V0=np.load(P+'/b/body0.npz')['V'];q=np.load('v11/body.npz');V,J,W=q['V'].astype(float),q['J'].astype(int),q['W'].astype(float);B=np.load(O+bn).astype(float)
u=np.unique(S);r=-np.ones(len(X),int);r[u]=np.arange(len(u));F=r[S];Q=X[u]
# nearest place on the surface
def closest(p,a,b,c):
    e,f,g=b-a,c-a,p-a;d1,d2=(e*g).sum(-1),(f*g).sum(-1);ee,ff,ef=(e*e).sum(-1),(f*f).sum(-1),(e*f).sum(-1);D=ee*ff-ef**2+1e-20;v=(ff*d1-ef*d2)/D;w=(ee*d2-ef*d1)/D
    k=np.stack([1-v-w,v,w],-1);k=np.maximum(k,0);k/=k.sum(-1,keepdims=True);return k   # clamped: near enough on a mesh of one centimetre
_,c=cKDTree(Q[F].mean(1)).query(V0,k=12);t=F[c];k=closest(V0[:,None],Q[t[:,:,0]],Q[t[:,:,1]],Q[t[:,:,2]]);p=(k[...,None]*Q[t]).sum(2);d=np.linalg.norm(p-V0[:,None],axis=2);j=d.argmin(1);a=np.arange(len(V0));t=t[a,j];k=k[a,j];off=V0-p[a,j];print('skin to surface mm median',np.median(d[a,j])*1e3,'max',d[a,j].max()*1e3)
nn=cKDTree(Q).query(Q,k=24)[1];q0=Q[nn]-Q[nn].mean(1,keepdims=True)
hand=(W*np.isin(J,[11,20])).sum(1);st=lambda v,a_,b_:(lambda q:q*q*(3-2*q))(np.clip((v-a_)/(b_-a_),0,1));K=np.maximum.reduce([st(hand,.86,.98),st(V[:,1],1.47,1.50),st(-V[:,1],-.07,-.05)])
def rot(H):
    U,_,Vt=np.linalg.svd(H);s=np.sign(np.linalg.det(U@Vt));U[:,:,2]*=s[:,None];return U@Vt
M=np.load('v19/sim/track_%s.npz'%m)['M'];R=[]
for i in range(len(B)):
    y=B[i][u];b=y[nn];G=rot(np.einsum('nki,nkj->nij',b-b.mean(1,keepdims=True),q0));g=rot((k[:,:,None,None]*G[t]).sum(1));s=(k[:,:,None]*y[t]).sum(1)+np.einsum('nij,nj->ni',g,off)
    kk=keys[min(max(every*i-1,0),len(keys)-1)];R.append(s*(1-K[:,None])+posed(M[kk],V,J,W)*K[:,None])
np.save(O+out,np.array(R,'f4'));print('start off mm',np.abs(R[0]-V0).max()*1e3,'frames',len(R))
