# the skin mesh the page draws (finer than body.npz): where each of its points sits on the body.npz surface. -> ../web/pageskin.npz
import numpy as np,meshoptimizer as mo;from scipy.spatial import cKDTree
w='$FLEXMIGO/walker/';B=open(w+'skin.bin','rb').read();L={"count":66125,"p":[0,290849,8],"j":[501424,44753,4],"w":[546180,95188,4],"i":[641368,346486,396234]};n=L['count']
def dec(k):
    a,l,st=L[k];x=mo.decode_vertex_buffer(n,st,B[a:a+l]);return np.frombuffer(np.ascontiguousarray(x).tobytes(),'u1').reshape(n,st).copy()
p=dec('p').view('<i2')[:,:3]/1e4;J=dec('j').astype(int);W=dec('w').astype(int);a,l,m=L['i'];ix=np.frombuffer(np.ascontiguousarray(mo.decode_index_buffer(m,4,B[a:a+l])).tobytes(),'<u4').reshape(-1,3)
z=np.load('v11/body.npz');V,F=z['V'].astype(float),z['F']
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);vn=np.zeros_like(V);[np.add.at(vn,F[:,k],fn) for k in range(3)];vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-15
def nrm(P,T):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);v=np.zeros_like(P);[np.add.at(v,T[:,k],f) for k in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-15)
pn=nrm(p,ix)
_,c=cKDTree(V[F].mean(1)).query(p,k=16);best=np.full(n,1e9);bt=np.zeros(n,int);bk=np.zeros((n,3))
for q in range(16):
    f=F[c[:,q]];a_,b_,c_=V[f[:,0]],V[f[:,1]],V[f[:,2]];e,f_,g=b_-a_,c_-a_,p-a_;dt=lambda u,v:(u*v).sum(1);ee,ff,ef=dt(e,e),dt(f_,f_),dt(e,f_);d1,d2=dt(e,g),dt(f_,g);D=ee*ff-ef**2+1e-20;v=(ff*d1-ef*d2)/D;u=(ee*d2-ef*d1)/D;k=np.stack([1-v-u,v,u],1)
    k=np.maximum(k,0);k/=k.sum(1,keepdims=True);r=np.linalg.norm((k[:,:,None]*V[f]).sum(1)-p,axis=1);r+=.01*((k[:,:,None]*vn[f]).sum(1)*pn).sum(1).clip(-1,0)*-1;m_=r<best;best[m_]=r[m_];bt[m_]=c[m_,q];bk[m_]=k[m_]
s=(bk[:,:,None]*V[F[bt]]).sum(1);d=np.linalg.norm(p-s,axis=1);print('page skin point to body surface mm',np.quantile(d*1e3,[.5,.9,.99,1]).round(2),'worst at',p[d.argmax()].round(3));hd=(W*np.isin(J,[11,20])).sum(1)>128;print('hands only',np.quantile(d[hd]*1e3,[.5,.99,1]).round(2))
np.savez('../web/pageskin.npz',p=p,J=J,W=W,ix=ix,f=F[bt],k=bk,F=F)
