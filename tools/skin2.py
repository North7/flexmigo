# phi -> mesh (surface nets) -> smooth -> simplify -> skin weights
import json,numpy as np,time,ctypes,meshoptimizer as mo
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy import ndimage as nd
P=np.load('v8/phi.npy');h=.002;lo=np.array([-.36,-.02,-.20]);S=P<0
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
G=adj(F,len(V));hand=((V[:,1]<.93)&(abs(V[:,0])>.2))|(V[:,1]<.03)
for i in range(16):
    for l in(.5,-.52):V=V+(np.where(hand,.35,1.)*l)[:,None]*(G@V-V)
vv=np.ascontiguousarray(V,np.float32);ff=F.astype(np.uint32).ravel();dst=np.zeros_like(ff)
k=mo.simplify(dst,ff,vv,target_index_count=34000*3,target_error=.004,options=mo.SIMPLIFY_ERROR_ABSOLUTE);k=k[0] if isinstance(k,tuple) else k
f=dst[:k].astype(int);u,first=np.unique(f,return_index=True);u=u[np.argsort(first)];rm=np.zeros(len(V),int);rm[u]=np.arange(len(u));F=rm[f].reshape(-1,3);V=V[u]
g=np.stack(np.gradient(nd.gaussian_filter(P,1.0),h),0) if 0 else None
def nrm(V,F):
    a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for i in range(3):np.add.at(N,F[:,i],a)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
N=nrm(V,F);vol=(V[F[:,0]]*np.cross(V[F[:,1]],V[F[:,2]])).sum()/6;print('verts',len(V),'tris',len(F),'volume L',vol*1000)
if vol<0:F=F[:,::-1];N=-N
# normals from the smooth field itself: thin leftover triangles can no longer give a broken one
Pg=nd.gaussian_filter(P,1.0);g=np.stack([nd.map_coordinates(np.gradient(Pg,axis=a_),((V-lo)/h).T,order=1,mode='nearest') for a_ in range(3)],1);gl=np.linalg.norm(g,axis=1,keepdims=True);g/=np.maximum(gl,1e-9)
bad_=(np.linalg.norm(N,axis=1)<.5)|((N*g).sum(1)<.25);print('normals replaced',bad_.sum());w_=np.where(bad_[:,None],1.,.35)*(gl>1e-5);N=N*(1-w_)+g*w_;N/=np.linalg.norm(N,axis=1,keepdims=True)
fn_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(fn_*N[F].sum(1)).sum(1)<0;print('flipped faces',fl.sum(),'nan',np.isnan(N).sum())
z=np.load('rig.npz');RV,RJ,RW=z['V'],z['J'],z['W']/255.;K=json.load(open('m.json'))
dom=RJ[np.arange(len(RV)),RW.argmax(1)];pr=np.select([dom<3,dom<8,dom<12,dom<17],[0,1,3,2],4)
skel=np.zeros(len(RV),bool)
for m in K:
    if m['layer']=='skeleton':skel[m['v0']:m['v1']]=1
ph=np.load('v8/part.npy');vp=ph[tuple(np.round((V-lo)/h).astype(int).T)];vp[V[:,1]>1.5]=0
use=~skel|((RV[:,1]>.42)&(RV[:,1]<.53)&(RV[:,2]>.0))|(RV[:,1]<.1)|((RV[:,1]<.93)&(abs(RV[:,0])>.2))|(RV[:,1]>1.3)
WW=np.zeros((len(V),21))
for p in range(5):
    q=np.where(vp==p)[0];ok=np.where(use&((pr==p)|((pr==0)|(p==0))))[0]
    if p in(1,2):ok=ok[(pr[ok]!=3)&(pr[ok]!=4)]
    d,i=cKDTree(RV[ok]).query(V[q],k=24,workers=-1);w=1/(d+.006)**2.5;w/=w.sum(1,keepdims=True);i=ok[i]
    for j in range(24):
        for s in range(4):np.add.at(WW,(q,RJ[i[:,j],s]),w[:,j]*RW[i[:,j],s])
hd=V[:,1]>1.56;WW[hd]=0;WW[hd,2]=1
WW/=WW.sum(1,keepdims=True)
G=adj(F,len(V));fin=((V[:,1]<.93)&(abs(V[:,0])>.2));
for i in range(7):WW=np.where(fin[:,None],.8*WW+.2*(G@WW),.5*WW+.5*(G@WW))
o=np.argsort(-WW,1)[:,:4];w4=np.take_along_axis(WW,o,1);w4/=w4.sum(1,keepdims=True);qw=np.floor(w4*255+.5).astype(int);qw[:,0]+=255-qw.sum(1)
np.savez('v8/skin.npz',V=V,N=N,F=F,J=o.astype('u1'),W=qw.astype('u1'));print('bounds',V.min(0),V.max(0))
