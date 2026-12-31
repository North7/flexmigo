# rounds off corners of the shirt's hems (the neckline had two of 45-66 degrees behind the shoulders): the edge is eased along itself, the cloth beside it follows. hem.py <P>
import sys,numpy as np;from scipy.sparse import coo_matrix,diags
O=sys.argv[1]+'/dl/root/out/';z=dict(np.load(O+'cloth0.npz'));X,T,n0,nt=z['X'].astype(float),z['T'],int(z['n0']),int(z['nt0']);n=len(X);t=T[nt:];e=np.sort(np.r_[t[:,:2],t[:,1:],t[:,[0,2]]],1);u,k=np.unique(e,axis=0,return_counts=True);b=u[k==1]
def op(u):A=coo_matrix((np.ones(2*len(u)),(np.r_[u[:,0],u[:,1]],np.r_[u[:,1],u[:,0]])),(n,n)).tocsr();return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def kink(X):
    A=coo_matrix((np.ones(2*len(b)),(np.r_[b[:,0],b[:,1]],np.r_[b[:,1],b[:,0]])),(n,n)).tocsr();v=np.unique(b);r=np.zeros(n)
    for i in v:
        q=A.indices[A.indptr[i]:A.indptr[i+1]]
        if len(q)==2:a,d=X[q[0]]-X[i],X[q[1]]-X[i];r[i]=np.degrees(np.arccos(np.clip(-(a@d)/np.linalg.norm(a)/np.linalg.norm(d),-1,1)))
    return r
E,G=op(b),op(u);k0=kink(X);w=(k0>18).astype(float);x=X.copy()
for _ in range(6):w=np.maximum(w,.9*(E@w)*1.6).clip(0,1)
for _ in range(40):x+=(.5*w)[:,None]*(E@x-x)
D=x-X;edge=np.zeros(n,bool);edge[np.unique(b)]=1;d=D.copy()
for _ in range(60):d=np.where(edge[:,None],D,.98*(G@d))
d[:n0]=0;x=X+d
# back out of the skin it was eased into: 3 mm clear, the push shared with the cloth beside it, corner kept round
import os;sys.argv[1:]=[sys.argv[1]];sys.path.insert(0,os.path.dirname(__file__));from cloth0 import near;from cross import hits,edges;q=np.load(sys.argv[1]+'/b/solid.npz');V,S=q['X'],q['S'];ed=np.unique(b);i=np.where((X[:,1]>1.40)&(np.arange(n)>=n0))[0]
for it in range(60):
    s_,_,nn=near(x[i],V,S);o=s_<.003
    if not o.any() and it>8:break
    u_=np.zeros_like(x);u_[i[o]]=nn[o]*(.0033-s_[o])[:,None];m=np.linalg.norm(u_,axis=1)
    for _ in range(3):
        v=G@u_;mv=np.linalg.norm(v,axis=1);t_=mv>m;u_[t_]=v[t_];m=np.maximum(m,mv)
    x+=u_
    if it<45:x+=(.25*w*edge)[:,None]*(E@x-x)
x[:n0]=X[:n0];tt=T[nt:]-n0;h1=len(hits(x[n0:],edges(tt),V,S,False)),len(hits(V,edges(S),x[n0:],tt,False)),len(hits(x[n0:],edges(tt),x[n0:],tt,True));k1=kink(x);z['X']=x;print('rounds',it+1,'hem corner deg before',k0.max().round(),'after',k1.max().round(),'moved mm',round(np.linalg.norm(x-X,axis=1).max()*1e3,1),'crossings with body, itself',h1);np.savez(O+'cloth0.npz',**z)
