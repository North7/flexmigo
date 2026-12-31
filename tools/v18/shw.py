# new bend weights for the shell: from the muscles one can see from outside, then nudged where a muscle still comes out. python v18/shw.py rounds
import sys;sys.path[:0]=['v18','v17','v13','v11'];R_n=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 1;sys.argv=['x'];from seen import *;from lib import _l;import scipy.sparse as sp
N_=len(P);z=np.load('v17/shell.npz');V,F,sN=z['V'].astype(float),z['F'].astype(int),z['N']
G=sp.coo_matrix((np.ones(len(F)*3),(F.ravel(),np.roll(F,1,1).ravel())),(len(V),)*2).tocsr();G=((G+G.T)>0).astype(float);G=sp.diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
FW=np.zeros((N_,25));[np.add.at(FW,(np.arange(N_),J[:,s]),W[:,s]) for s in range(4)];FW/=FW.sum(1,keepdims=True)
def outer():
    vis=np.zeros(N_,bool);X=P.astype(float)
    for d in D:
        B=basis(d);x=X@B.T;lo=x[tri.ravel()].min(0)-np.array([.02,.02,0]);w,h=((x[tri.ravel()].max(0)-lo+.02)[:2]/.0012).astype(int);Z=np.empty(w*h,'f4');O=np.empty(w*h,'i4');q=np.ascontiguousarray(((x-lo)/np.array([.0012,.0012,1])).astype('f4'));_l.ras(q,np.ascontiguousarray(tri),len(tri),int(w),int(h),Z,O);vis[tri[np.unique(O[O>=0])].ravel()]=1
    return vis
def pack(WW):
    o=np.argsort(-WW,1)[:,:4];w=np.take_along_axis(WW,o,1);w/=w.sum(1,keepdims=True);q=np.floor(w*255+.5).astype(int);q[:,0]+=255-q.sum(1);return o.astype('u1'),q.astype('u1')
def poke(a):   # which muscle points stand outside, and how far
    m,sj,sw=a;Fm=frames(m);hh=MV.index(m)>=12;acc={};tot=[]
    for t in(0,.25,.5):
        M=mats(K,Fm,t);X=kp.posed(M,P,J,W,hh);Y=kp.posed(M,V,sj,sw,hh);s=0
        for d in D:
            B=basis(d);x,y=X@B.T,Y@B.T;lo=np.minimum(x[tri.ravel()].min(0),y.min(0))-np.array([.02,.02,0]);hi=np.maximum(x[tri.ravel()].max(0),y.max(0))+.02;w,h=((hi-lo)[:2]/mm).astype(int);Zm,Om=ras(x,np.ascontiguousarray(tri),lo,int(w),int(h));Zs,Os=ras(y,np.ascontiguousarray(F.astype('i4')),lo,int(w),int(h));b=(Om>=0)&((Os<0)|(Zm>Zs+.0015));s+=b.sum()*mm*mm*1e4/len(D);u,c=np.unique(tri[Om[b]][:,0],return_counts=True)
            for i,k in zip(u,c):acc[i]=acc.get(i,0)+int(k)
        tot.append(s)
    return m,max(tot),acc
if __name__=='__main__':
    vis=outer()&(P[:,1]<1.5);print('outer points',vis.sum(),'of',N_,flush=True);ok=np.where(vis)[0];side=np.sign(V[:,0]);d,i=cKDTree(P[ok]).query(V,k=10,workers=-1);w=1/(d+.004)**2;nr=N0=None
    old=np.zeros((len(V),25));[np.add.at(old,(np.arange(len(V)),z['J'][:,s].astype(int)),z['W'][:,s]/255.) for s in range(4)]
    w/=w.sum(1,keepdims=True);WW=np.einsum('vk,vkb->vb',w,FW[ok[i]]);fin=((V[:,1]<.93)&(abs(V[:,0])>.2))|(V[:,1]>1.40)
    WW[fin]=old[fin]
    for _ in range(3):WW=np.where(fin[:,None],WW,.5*WW+.5*(G@WW))
    kv=cKDTree(V);best=None
    with ProcessPoolExecutor(6) as ex:
        for r in range(R_n+1):
            j,q=pack(WW);sw=q/255.;res=list(ex.map(poke,[(m,j.astype(int),sw) for m in MV]));t={m:a for m,a,_ in res};mean=np.mean(list(t.values()));print(r,'mean',mean.round(1),'worst',[(m,round(t[m],1)) for m in sorted(t,key=lambda k:-t[k])[:7]],flush=True)
            if best is None or mean<best[0]:best=(mean,j,q)
            if r==R_n:break
            hit=np.zeros(N_)
            for _,_,a in res:
                for k,c in a.items():hit[k]+=c
            p=np.where(hit>0)[0];dd,ii=kv.query(P[p],k=4);num=np.zeros((len(V),25));den=np.zeros(len(V));g=np.minimum(hit[p],40.)
            for c in range(4):
                a_=g/(dd[:,c]+.003);np.add.at(num,ii[:,c],a_[:,None]*FW[p]);np.add.at(den,ii[:,c],a_)
            e=den>0;a=np.zeros(len(V));a[e]=.7;tgt=WW.copy();tgt[e]=num[e]/den[e][:,None]
            for _ in range(2):a=np.maximum(a,.8*(G@a))
            for _ in range(3):tgt=np.where(e[:,None],tgt,G@tgt)
            WW=WW*(1-a[:,None])+tgt*a[:,None]
            for _ in range(2):WW=np.where(fin[:,None],WW,.6*WW+.4*(G@WW))
    np.savez('v18/shell.npz',V=z['V'],N=z['N'],F=z['F'],J=best[1],W=best[2]);print('saved',round(best[0],1))
