# phi -> mesh (surface nets) -> smooth -> simplify -> skin weights
import json,numpy as np,time,ctypes,meshoptimizer as mo
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy import ndimage as nd
import sys
nme=sys.argv[1];q_=np.load('v8/'+nme+'.npz');P=q_['P'];h=.002;lo=np.array([-.36,-.02+h*int(q_['y0']),-.20]);S=P<0
lab,n=nd.label(S);c=np.bincount(lab.ravel());c[0]=0;print('pieces',n,sorted(c)[-4:]);P=np.where(S&(lab!=c.argmax()),.01,P);S=P<0
cs=np.zeros(np.array(S.shape)-1,'u1')
for i in range(8):cs+=S[(i&1):S.shape[0]-1+(i&1),(i>>1&1):S.shape[1]-1+(i>>1&1),(i>>2):S.shape[2]-1+(i>>2)]
C=np.argwhere((cs>0)&(cs<8));idx=np.full(cs.shape,-1,'i4');idx[tuple(C.T)]=np.arange(len(C))
acc=np.zeros((len(C),3));cnt=np.zeros(len(C))
co=np.array([[i&1,i>>1&1,i>>2] for i in range(8)]);val=np.stack([P[tuple((C+o).T)] for o in co],1)
for a in range(8):
    for ax in range(3):
        b=a|(1<<ax)
        if b==a:continue
        m=(val[:,a]<0)!=(val[:,b]<0);t=val[m,a]/(val[m,a]-val[m,b]);acc[m]+=co[a]+(co[b]-co[a])*t[:,None];cnt[m]+=1
V=(C+acc/cnt[:,None])*h+lo
F=[]
for ax in range(3):
    s0=[slice(None)]*3;s1=[slice(None)]*3;s0[ax]=slice(0,-1);s1[ax]=slice(1,None);e=S[tuple(s0)]!=S[tuple(s1)];q=np.argwhere(e);u,w=(ax+1)%3,(ax+2)%3
    q=q[(q[:,u]>0)&(q[:,w]>0)];du=np.eye(3,dtype=int)[u];dw=np.eye(3,dtype=int)[w]
    A=[idx[tuple((q-x).T)] for x in(du+dw,dw,0*du,du)];f=S[tuple(q.T)];Q=np.stack(A,1);Q[~f]=Q[~f][:,::-1];F+=[Q[:,[0,1,2]],Q[:,[0,2,3]]]
F=np.concatenate(F);assert F.min()>=0
def adj(F,n):
    G=sp.coo_matrix((np.ones(len(F)*3),(F.ravel(),np.roll(F,1,1).ravel())),(n,n)).tocsr();G=((G+G.T)>0).astype(float);return sp.diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
G=adj(F,len(V));hand=np.zeros(len(V),bool)
for i in range(24):
    for l in(.5,-.52):V=V+(np.where(hand,.35,1.)*l)[:,None]*(G@V-V)
vv=np.ascontiguousarray(V,np.float32);ff=F.astype(np.uint32).ravel();dst=np.zeros_like(ff)
k=mo.simplify(dst,ff,vv,target_index_count=12000*3,target_error=.004,options=mo.SIMPLIFY_ERROR_ABSOLUTE);k=k[0] if isinstance(k,tuple) else k
f=dst[:k].astype(int);u,first=np.unique(f,return_index=True);u=u[np.argsort(first)];rm=np.zeros(len(V),int);rm[u]=np.arange(len(u));F=rm[f].reshape(-1,3);V=V[u]
g=np.stack(np.gradient(nd.gaussian_filter(P,1.0),h),0) if 0 else None
def nrm(V,F):
    a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for i in range(3):np.add.at(N,F[:,i],a)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
N=nrm(V,F);vol=(V[F[:,0]]*np.cross(V[F[:,1]],V[F[:,2]])).sum()/6;print(nme,'verts',len(V),'tris',len(F),'volume L',vol*1000)
if vol<0:F=F[:,::-1];N=-N
k=np.load('v8/skin.npz');from scipy.spatial import cKDTree
SW=np.zeros((len(k['V']),21));
for s in range(4):np.add.at(SW,(np.arange(len(SW)),k['J'][:,s]),k['W'][:,s]/255.)
arm=SW[:,[8,9,10,11,17,18,19,20]].sum(1)
use=np.ones(len(SW),bool) if nme=='tee' else arm<.05
ok=np.where(use)[0];d,i=cKDTree(k['V'][ok]).query(V,k=20,workers=-1);w=1/(d+.012)**2;w/=w.sum(1,keepdims=True);WW=np.einsum('vk,vkb->vb',w,SW[ok[i]])
if nme=='shorts':
    lx=np.clip(.5+V[:,0]/.012,0,1)  # no cross talk between the two legs
    for a_,b_,m_ in((3,8,lx),(12,17,1-lx)):
        WW[:,a_:b_]*=np.where(V[:,1]<.80,m_,1)[:,None]
WW/=WW.sum(1,keepdims=True);G=adj(F,len(V))
for _ in range(5):WW=.5*WW+.5*(G@WW)
o=np.argsort(-WW,1)[:,:4];w4=np.take_along_axis(WW,o,1);w4/=w4.sum(1,keepdims=True);qw=np.floor(w4*255+.5).astype(int);qw[:,0]+=255-qw.sum(1)
np.savez('v8/'+nme+'_m.npz',V=V,N=N,F=F,J=o.astype('u1'),W=qw.astype('u1'));print('bounds',V.min(0),V.max(0))
