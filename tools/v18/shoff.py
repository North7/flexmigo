# how far each shell point has to give way at 8 moments of every movement so that no muscle stands outside. python v18/shoff.py a b (movement range) → v18/off/<move>.npy (u1, 0.25 mm)
import sys,os;sys.path[:0]=['v18','v17','v13','v11'];TEST=[x for x in sys.argv[1:] if x[0].isalpha()];AR=[int(x) for x in sys.argv[1:3] if x.isdigit()];sys.argv=['x'];from seen import *;from lib import _l;import scipy.sparse as sp
z=np.load('v18/shell.npz');V,F=z['V'].astype(float),z['F'].astype(int);sj=z['J'].astype(int);sw=z['W']/255.;f4=np.ascontiguousarray(F.astype('i4'));t4=np.ascontiguousarray(tri);NP=8;LAM=float(os.environ.get('LAM','.93'))
G=sp.coo_matrix((np.ones(len(F)*3),(F.ravel(),np.roll(F,1,1).ravel())),(len(V),)*2).tocsr();G=((G+G.T)>0).astype(float);deg=np.asarray(G.sum(1)).ravel();A=sp.diags(1/np.maximum(deg,1))@G
vmax=lambda x:np.maximum(x,np.asarray(G.multiply(x[None,:]).max(1).todense()).ravel())
wn=lambda Y:(lambda n:n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12))(sum(np.stack([np.bincount(F[:,k],c,len(V)) for c in np.cross(Y[F[:,1]]-Y[F[:,0]],Y[F[:,2]]-Y[F[:,0]]).T],1) for k in range(3)))
use=np.unique(tri)
def solve(m):
    Fm=frames(m);hh=MV.index(m)>=12;out=[];log=[]
    for ph in range(NP):
        M=mats(K,Fm,ph/NP);X=np.zeros((len(P),3));X[use]=kp.posed(M,P[use],J[use],W[use],hh);Y0=kp.posed(M,V,sj,sw,hh);Rn=np.einsum('vk,vkij,vj->vi',sw,M[sj][:,:,:,:3],z['N'].astype(float));n=Rn/(np.linalg.norm(Rn,axis=1,keepdims=True)+1e-12);off=np.zeros(len(V));need=off.copy();a=[]
        pre=[]
        for d in D:
            B=basis(d);x=X[use]@B.T;y=Y0@B.T;lo=np.minimum(x.min(0),y.min(0))-np.array([.05,.05,0]);w,h=((np.maximum(x.max(0),y.max(0))-lo+.05)[:2]/mm).astype(int);pre.append((B,lo,int(w),int(h))+ras(X@B.T,t4,lo,int(w),int(h)))
        for it in range(8):
            Y=Y0+n*off[:,None];Q=[];s=0
            for B,lo,w,h,Zm,Om in pre:
                Zs,Os=ras(Y@B.T,f4,lo,w,h);b=np.where((Om>=0)&((Os<0)|(Zm>Zs+.0005)))[0];s+=((Os[b]<0)|(Zm[b]>Zs[b]+.0015)).sum()*mm*mm*1e4/len(D);Q.append((np.c_[b%w,b//w,np.zeros(len(b))]*np.array([mm,mm,1])+np.c_[0*b,0*b,Zm[b]]*1.+lo*np.array([1,1,zadd]))@B)
            a.append(s)
            if it==7 or not sum(map(len,Q)):break
            q=np.concatenate(Q);dd,i=cKDTree(Y).query(q,k=6);v=q[:,None]-Y[i];e=(v*n[i]).sum(2);lat=np.sqrt(np.maximum((v**2).sum(2)-e*e,0));sc=np.where(e>0,lat+.15*e,9);c=sc.argmin(1);r=np.arange(len(q));ok=(sc[r,c]<.022)&(e[r,c]<.04);add=np.zeros(len(V));np.maximum.at(add,i[r,c][ok],e[r,c][ok]+.0015);add=vmax(add)
            add=np.minimum(add,.012);need=np.where(add>0,np.maximum(need,np.minimum(off+add,.045)),need);off=need.copy()
            for _ in range(30):off=np.maximum(need,(A@off)*LAM)
        for _ in range(6):off=.4*off+.6*(A@off)
        out.append(np.clip(np.round(off/.00025),0,255).astype('u1'))
        Y=Y0+n*off[:,None];s=0
        for B,lo,w,h,Zm,Om in pre:Zs,Os=ras(Y@B.T,f4,lo,w,h);s+=((Om>=0)&((Os<0)|(Zm>Zs+.0015))).sum()*mm*mm*1e4/len(D)
        log.append((a[0],s))
    np.save('v18/off/%s.npy'%m,np.array(out));return m,np.round(np.max(log,0),1),np.percentile(np.array(out)*.25,[50,95,99.9])
# does ras add lo to depth?
_X=np.array([[0,0,5.],[.05,0,5],[0,.05,5]]);_Z,_O=ras(_X,np.array([[0,1,2]],'i4'),np.array([-.01,-.01,2.]),40,40);zadd=1. if abs(_Z[_O>=0][0]-3)<.01 else 0.
if __name__=='__main__':
    os.makedirs('v18/off',exist_ok=True);print('zadd',zadd,_Z[_O>=0][:1])
    with ProcessPoolExecutor(6) as ex:
        for m,a,o in ex.map(solve,TEST or MV[slice(*AR)]):print('%-10s outside cm2 %6.1f → %5.1f   push mm median %.1f p95 %.1f max %.1f'%(m,*a,*o),flush=True)
