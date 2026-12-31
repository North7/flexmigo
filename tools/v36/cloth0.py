# clothes on the solid at the start pose: every point a set way out from the hull (shorts 3 mm, shirt 3 mm or 6 over the shorts). -> out/cloth0.npz
import sys,numpy as np;from scipy.spatial import cKDTree
P=sys.argv[1];z=np.load(P+'/b/solid.npz');X,S=z['X'],z['S'];H=np.load(P+'/b/cloth_thin.npz') if len(sys.argv)>2 else np.load('v19/hang.npz');x,T,n0,nt0=H['X'].astype(float).copy(),H['T'],int(H['n0']),int(H['nt0'])
def near(p,V,F,N=None):   # signed distance to a triangle surface, with the nearest point
    cen=V[F].mean(1);nr=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-15
    vn=np.zeros_like(V);[np.add.at(vn,F[:,k],nr) for k in range(3)];vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-15
    _,c=cKDTree(cen).query(p,k=10);best=np.full(len(p),1e9);bq=np.zeros_like(p);bn=np.zeros_like(p)
    for k in range(10):
        f=F[c[:,k]];a,b,d=V[f[:,0]],V[f[:,1]],V[f[:,2]];ab,ac,ap=b-a,d-a,p-a;dot=lambda u,v:(u*v).sum(1);d00,d01,d11,d20,d21=dot(ab,ab),dot(ab,ac),dot(ac,ac),dot(ap,ab),dot(ap,ac);de=d00*d11-d01**2+1e-20;v=(d11*d20-d01*d21)/de;w=(d00*d21-d01*d20)/de;u=1-v-w
        B=np.stack([u,v,w],1)
        for (i,j,l) in((0,1,2),(1,2,0),(2,0,1)):   # clamp to the edge across from a negative one
            m=B[:,i]<0;e=(V[f[m,l]]-V[f[m,j]]);t=np.clip(((p[m]-V[f[m,j]])*e).sum(1)/((e*e).sum(1)+1e-20),0,1);B[m,i]=0;B[m,j]=1-t;B[m,l]=t
        q=B[:,:1]*a+B[:,1:2]*b+B[:,2:]*d;r=np.linalg.norm(p-q,axis=1);m=r<best;best[m]=r[m];bq[m]=q[m];nn=(B[m,:1]*vn[f[m,0]]+B[m,1:2]*vn[f[m,1]]+B[m,2:]*vn[f[m,2]]);bn[m]=nn/np.linalg.norm(nn,axis=1,keepdims=True)
    sg=np.sign(((p-bq)*bn).sum(1));return best*sg,bq,bn
if __name__=='__main__':
    G=float(sys.argv[2]) if len(sys.argv)>2 else .003;E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);from scipy.sparse import coo_matrix,diags;A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(x),)*2).tocsr();A=diags(1/np.asarray(A.sum(1)).ravel())@A
    s,q,n=near(x,X,S);print('before, mm',np.percentile(s*1e3,[0,1,5,50]));x0=x.copy()
    for part,V,F,g,idx in(('shorts',X,S,G,np.arange(n0)),('shirt',X,S,G,np.arange(n0,len(x))),('shirt over shorts',None,T[:nt0],G,np.arange(n0,len(x)))):
        for it in range(40):
            VV=x[:n0] if V is None else V;s,q,n=near(x[idx],VV,F);o=(s<g)&(s>-.03)
            if V is None:o&=(np.linalg.norm(x[idx]-q,axis=1)<.03)&(np.abs(((x[idx]-q)*n).sum(1))>.8*np.linalg.norm(x[idx]-q,axis=1))
            if not o.any():break
            u=np.zeros_like(x);u[idx[o]]=n[o]*(g*1.05-s[o])[:,None]
            um=np.maximum(np.linalg.norm(A@(A@u),axis=1),0);x+=np.where(np.linalg.norm(u,axis=1,keepdims=True)>0,u,0)*1.+.0*um[:,None]
            if it<30:
                m=np.zeros(len(x));m[idx[o]]=1;m=np.minimum(A@(A@m),1)[:,None];l=np.zeros_like(x);l[idx]=((A@x)-x)[idx];x+=.35*m*l
        print(part,'rounds',it+1,'left',int(o.sum()))
    s,q,n=near(x,X,S);print('after, mm',np.percentile(s*1e3,[0,1,5,50]),'moved',np.percentile(np.linalg.norm(x-x0,axis=1)*1e3,[50,95,100]));np.savez(P+'/dl/root/out/cloth0.npz',X=x,T=T,n0=n0,nt0=nt0)
