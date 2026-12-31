# her top and leggings as even cloth: the page's own shapes, cut along their pattern curves, then remeshed to L. -> F/v19/hang.npz (same fields as his)   run in work/ : fem_wear.py [L mm]
import sys,json,numpy as np;from scipy.spatial import cKDTree;from collections import defaultdict
L=float(sys.argv[1])*1e-3 if len(sys.argv)>1 else .008;wk='$FLEXMIGO/walker/';fj=json.load(open(wk+'fem.json'));C1=np.array(fj['c1']);S=np.array(fj['s']);C0=np.array(json.load(open('v11/web/walk.json'))['c0']);g=np.load('../web/pageskin.npz');p,J,W=g['p'],g['J'],g['W']/255.;W/=W.sum(1,keepdims=True);raw=np.fromfile(wk+'fem.bin','<i2')[:len(p)*3].reshape(-1,3)*1e-4;arm=np.fromfile('F/dump/arm.u1','u1').reshape(-1,4)[:,1]/255.
sb=(W*S[J]).sum(1);tb=np.einsum('vk,vkc->vc',W,C1[J]-S[J][:,:,None]*C0[J]);D25=np.zeros((len(p),25));[np.add.at(D25,(np.arange(len(p)),J[:,q]),W[:,q]) for q in range(4)]
u=1.0833;FW=dict(sh=np.array([.123,1.279,-.004])*u,dir=np.array([.1705,-.9845,-.0194]),SL=.135*u,nf=1.262*u,nb=1.298*u,wf=.060*u,wb_=.056*u,nr=.07*u,lo=.992*u,wb=1.012*u,hem=.165*u);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def tee(q,ar):
    ax=np.abs(q[:,0]);k=ss(-.035*u,.015*u,q[:,2]);yn=FW['nb']+(FW['nf']-FW['nb'])*k;wn=FW['wb_']+(FW['wf']-FW['wb_'])*k;d=np.maximum(ax-wn,yn+FW['nr']*np.minimum(ax/wn,1)**2-q[:,1]);sl=FW['SL']-((ax-FW['sh'][0])*FW['dir'][0]+(q[:,1]-FW['sh'][1])*FW['dir'][1]+(q[:,2]-FW['sh'][2])*FW['dir'][2]);return np.where(ar>.5,np.minimum(d,sl),np.minimum(d,q[:,1]-FW['lo']))
leg=lambda q,ar:np.where(ar>.5,-1.,np.minimum(q[:,1]-FW['hem'],FW['wb']-q[:,1]))
def cut(X,T,d,A):   # keep d>0, new points where it crosses
    m=(d[T]>0).any(1);T=T[m];X=list(X);A=list(A);new={};out=[]
    def mid(a,b):
        k=(a,b) if a<b else (b,a)
        if k not in new:t=np.clip(d[a]/(d[a]-d[b]),.02,.98);new[k]=len(X);X.append(X[a]*(1-t)+X[b]*t);A.append(A[a]*(1-t)+A[b]*t)
        return new[k]
    for t in T.tolist():
        k=[d[i]>0 for i in t];n=sum(k)
        if n==3:out.append(t)
        elif n==1:i=k.index(True);a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];out.append([a,mid(a,b),mid(a,c)])
        else:i=k.index(False);a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];q,r=mid(a,b),mid(a,c);out+=[[q,b,c],[q,c,r]]
    T=np.array(out);X,A=np.array(X),np.array(A)
    # one piece only
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    n,l=connected_components(coo_matrix((np.ones(len(T)*3),(T.ravel(),np.roll(T,1,1).ravel())),(len(X),)*2),directed=False);b=np.bincount(l[T[:,0]]).argmax();T=T[l[T[:,0]]==b];us=np.unique(T);r=-np.ones(len(X),int);r[us]=np.arange(len(us));return X[us],r[T],A[us]
fn=lambda X,T:np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])
def vnr(X,T):
    c=fn(X,T);v=np.zeros_like(X);[np.add.at(v,T[:,q],c) for q in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-15)
class Proj:
    def __init__(s,X,T,A):s.X,s.T,s.A=X,T,A;s.n=vnr(X,T);s.t=cKDTree(X[T].mean(1))
    def __call__(s,q,nq,K=24):
        _,c=s.t.query(q,k=K);best=np.full(len(q),1e9);bt=np.zeros((len(q),3),int);bk=np.zeros((len(q),3));dt=lambda u,v:(u*v).sum(1);X=s.X
        for i in range(K):
            t=s.T[c[:,i]];a,b,d=X[t[:,0]],X[t[:,1]],X[t[:,2]];e,f,w=b-a,d-a,q-a;ee,ff,ef=dt(e,e),dt(f,f),dt(e,f);d1,d2=dt(e,w),dt(f,w);D=ee*ff-ef**2+1e-20;v=(ff*d1-ef*d2)/D;u_=(ee*d2-ef*d1)/D;k=np.maximum(np.stack([1-v-u_,v,u_],1),0);k/=k.sum(1,keepdims=True)
            r=np.linalg.norm((k[:,:,None]*X[t]).sum(1)-q,axis=1)+.03*np.maximum(.3-dt(s.n[t[:,0]],nq),0);m=r<best;best[m]=r[m];bt[m]=t[m];bk[m]=k[m]
        return (bk[:,:,None]*X[bt]).sum(1),(bk[:,:,None]*s.A[bt]).sum(1)
def remesh(X,T,A,L,rounds=12):
    pj=Proj(X,T,A);X=X.copy();e=np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1);uq,c=np.unique(e,axis=0,return_counts=True);Bd=uq[c==1];curve=X[Bd];cm=curve.mean(1);ct=cKDTree(cm)
    def onto(q):   # nearest place on the original edge curve
        i=ct.query(q,k=8)[1];a=curve[i,0];b=curve[i,1]-a;t=np.clip(((q[:,None]-a)*b).sum(2)/((b*b).sum(2)+1e-20),0,1);r=a+t[:,:,None]*b;d=np.linalg.norm(r-q[:,None],axis=2);return r[np.arange(len(q)),d.argmin(1)]
    X=[x for x in X];F={i:tuple(t) for i,t in enumerate(T.tolist())};nf=len(F)
    for rd in range(rounds):
        def table():
            E=defaultdict(list)
            for i,(a,b,c) in F.items():
                for q,r in((a,b),(b,c),(c,a)):E[(q,r) if q<r else (r,q)].append(i)
            return E
        # split
        for _ in range(6):
            E=table();P=np.array(X);ks=np.array(list(E));l=np.linalg.norm(P[ks[:,0]]-P[ks[:,1]],axis=1);o=np.argsort(-l);o=o[l[o]>4/3*L];used=set();n=0
            for i in o:
                k=(int(ks[i,0]),int(ks[i,1]));fs=E[k]
                if any(f in used for f in fs):continue
                m=len(X);X.append((X[k[0]]+X[k[1]])/2);n+=1
                for f in fs:
                    used.add(f);a,b,c=F[f]
                    while {a,b}!={k[0],k[1]}:a,b,c=b,c,a
                    F[f]=(a,m,c);F[nf]=(m,b,c);used.add(nf);nf+=1
            if n==0:break
        # collapse
        for _ in range(4):
            E=table();P=np.array(X);V2F=defaultdict(set);nb=defaultdict(set);bdv=set()
            for i,t in F.items():
                for v in t:V2F[v].add(i);nb[v].update(t)
            for k,fs in E.items():
                if len(fs)==1:bdv.update(k)
            ks=np.array(list(E));l=np.linalg.norm(P[ks[:,0]]-P[ks[:,1]],axis=1);o=np.argsort(l);o=o[l[o]<.8*L];lock=set();n=0
            for i in o:
                a,b=int(ks[i,0]),int(ks[i,1]);fs=E[(a,b)];ea=len(fs)==1
                if a in lock or b in lock:continue
                if a in bdv and b in bdv and not ea:continue
                if len((nb[a]&nb[b])-{a,b})!=len(fs):continue
                if b in bdv and a not in bdv:a,b=b,a
                q=X[a] if (a in bdv and b not in bdv) else (X[a]+X[b])/2;bad=False
                for w in(a,b):
                    for f in V2F[w]:
                        if f in fs:continue
                        t=F[f];n0=np.cross(X[t[1]]-X[t[0]],X[t[2]]-X[t[0]]);y=[q if v in(a,b) else X[v] for v in t];n1=np.cross(y[1]-y[0],y[2]-y[0])
                        if n0@n1<.2*np.linalg.norm(n0)*np.linalg.norm(n1) or max(np.linalg.norm(y[0]-y[1]),np.linalg.norm(y[1]-y[2]),np.linalg.norm(y[2]-y[0]))>1.4*L:bad=True;break
                    if bad:break
                if bad:continue
                lock|=nb[a]|nb[b];X[a]=q;n+=1
                for f in fs:del F[f]
                for f in V2F[b]:
                    if f in F:F[f]=tuple(a if v==b else v for v in F[f])
            if n==0:break
        # flip towards six neighbours
        for _ in range(3):
            E=table();val=defaultdict(int);bdv=set()
            for k,fs in E.items():
                val[k[0]]+=1;val[k[1]]+=1
                if len(fs)==1:bdv.update(k)
            used=set();n=0
            for k,fs in list(E.items()):
                if len(fs)!=2 or fs[0] in used or fs[1] in used:continue
                a,b=k;t0,t1=F[fs[0]],F[fs[1]]
                x,y,c=t0
                while {x,y}!={a,b}:x,y,c=y,c,x
                d=[v for v in t1 if v not in k][0];kk=(c,d) if c<d else (d,c)
                if kk in E:continue
                w=lambda v,dv:(val[v]+dv-(4 if v in bdv else 6))**2
                if w(a,-1)+w(b,-1)+w(c,1)+w(d,1)>=w(a,0)+w(b,0)+w(c,0)+w(d,0):continue
                n0=np.cross(X[y]-X[x],X[c]-X[x]);A1=np.cross(X[d]-X[x],X[c]-X[x]);A2=np.cross(X[y]-X[d],X[c]-X[d])
                if min(A1@n0,A2@n0)<.3*(n0@n0)*.5:continue
                F[fs[0]]=(x,d,c);F[fs[1]]=(d,y,c);used|=set(fs);n+=1;val[a]-=1;val[b]-=1;val[c]+=1;val[d]+=1;E[kk]=[-1,-1]
            if n==0:break
        # even out along the surface, stay on it
        T_=np.array(list(F.values()));us=np.unique(T_);r=-np.ones(len(X),int);r[us]=np.arange(len(us));T_=r[T_];P=np.array(X)[us];e=np.sort(np.r_[T_[:,:2],T_[:,1:],T_[:,[0,2]]],1);uq,c=np.unique(e,axis=0,return_counts=True);bd=uq[c==1];isb=np.zeros(len(P),bool);isb[bd.ravel()]=1
        for _ in range(5):
            N=vnr(P,T_);s=np.zeros_like(P);cn=np.zeros(len(P))
            for a,b in((uq[:,0],uq[:,1]),(uq[:,1],uq[:,0])):np.add.at(s,a,P[b]);np.add.at(cn,a,1)
            sbd=np.zeros_like(P)
            for a,b in((bd[:,0],bd[:,1]),(bd[:,1],bd[:,0])):np.add.at(sbd,a,P[b])
            dq=s/cn[:,None]-P;dq-=(dq*N).sum(1,keepdims=True)*N;Q=P+.6*dq;Q[isb]=onto(P[isb]*.4+.6*sbd[isb]/2);q,_=pj(Q[~isb],N[~isb]);Q[~isb]=q;P=Q
        X=[x for x in P];F={i:tuple(t) for i,t in enumerate(T_.tolist())};nf=len(F)
    _,A2=pj(P,vnr(P,T_));return P,T_,A2
out=[]
for nm,fld,k in(('shorts',leg,0),('shirt',tee,1)):
    F=np.fromfile('F/dump/wear%d_F.i2'%k,'<i2').reshape(-1,3)*1e-4;T=np.fromfile('F/dump/wear%d_ix.u4'%k,'<u4').reshape(-1,3).astype(int);X=(p+F)*sb[:,None]+tb;d=fld(raw,arm);X,T,A=cut(X,T,d,D25);n=len(X);e=np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1);print(nm,'cut',n,len(T),'edge uses',np.unique(np.unique(e,axis=0,return_counts=True)[1],return_counts=True))
    import time;t0=time.time();X,T,A=remesh(X,T,A,L);e=np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1);uq,c=np.unique(e,axis=0,return_counts=True);l=np.linalg.norm(X[uq[:,0]]-X[uq[:,1]],axis=1)*1e3;ar=np.linalg.norm(fn(X,T),axis=1)/2;a,b,c_=X[T[:,0]],X[T[:,1]],X[T[:,2]];q=4*np.sqrt(3)*ar/(((b-a)**2).sum(1)+((c_-b)**2).sum(1)+((a-c_)**2).sum(1));bd=uq[c==1]
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components;v=np.unique(bd);r=-np.ones(len(X),int);r[v]=np.arange(len(v));nl,_=connected_components(coo_matrix((np.ones(len(bd)),(r[bd[:,0]],r[bd[:,1]])),(len(v),)*2),directed=False)
    print(nm,'pts',len(X),'tris',len(T),'edge mm',np.quantile(l,[.01,.5,.99]).round(1),'quality p0/p1/p50',np.quantile(q,[0,.01,.5]).round(2),'most faces on an edge',c.max(),'hems',nl,'area',ar.sum().round(3),'s',round(time.time()-t0,1));out.append((X,T,A))
(X0,T0,A0),(X1,T1,A1)=out;X=np.r_[X0,X1];T=np.r_[T0,T1+len(X0)];A=np.r_[A0,A1];A/=A.sum(1,keepdims=True)
# distance from the nearest hem, along the cloth
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra;e=np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1);uq,c=np.unique(e,axis=0,return_counts=True);Gd=coo_matrix((np.linalg.norm(X[uq[:,0]]-X[uq[:,1]],axis=1),(uq[:,0],uq[:,1])),(len(X),)*2).tocsr();rim=dijkstra(Gd,directed=False,indices=np.unique(uq[c==1]),min_only=True)
M0=np.load('F/v19/sim/track_bsquat.npz')['M'][0];B=np.einsum('nb,bij->nij',A,M0);Xp=np.einsum('nij,nj->ni',B[:,:,:3],X)+B[:,:,3]
np.savez('F/v19/hang.npz',X=Xp.astype('f4'),T=T,GW=A.astype('f4'),GR=X.astype('f4'),n0=len(X0),nt0=len(T0),rim=rim.astype('f4'));print('saved',X.shape,T.shape)
