# crumpled skin: triangles turned against the skin around them. flips.py <check npz>
import sys,numpy as np;from scipy.sparse import coo_matrix,diags
def graph(ix,n):
    e=np.r_[ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]];A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def turned(X,ix,A,rounds=6,lim=.0):
    c=np.cross(X[ix[:,1]]-X[ix[:,0]],X[ix[:,2]]-X[ix[:,0]]);v=np.zeros_like(X);[np.add.at(v,ix[:,q],c) for q in range(3)]
    for _ in range(rounds):v=.5*v+.5*(A@v)
    v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-15;c/=np.linalg.norm(c,axis=1,keepdims=True)+1e-15;return (c*v[ix].mean(1)).sum(1)<lim
def iron(X,ix,A,rounds=8,keep=None):   # smooth only where it is crumpled (and a little around), until nothing is turned
    for r in range(rounds):
        t=turned(X,ix,A,lim=.4)
        if not t.any():break
        w=np.zeros(len(X));w[ix[t].ravel()]=1
        for _ in range(3):w=np.maximum(w,.7*(A@w))
        w=np.clip(w,0,1)[:,None]*(1 if keep is None else 1-keep[:,None])
        for _ in range(4):X=X+w*.5*(A@X-X)
    return X
def part(X,ix,A,rest,rounds=8,gap=.0004,keep=None):   # two sides of a fold touch and do not pass through each other: where they do, each side gives half
    from scipy.spatial import cKDTree
    X=X.copy();act=None
    for r in range(rounds):
        c=np.cross(X[ix[:,1]]-X[ix[:,0]],X[ix[:,2]]-X[ix[:,0]]);n=np.zeros_like(X);[np.add.at(n,ix[:,q],c) for q in range(3)]
        for _ in range(2):n=.5*n+.5*(A@n)
        n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15;I=np.arange(len(X)) if act is None else act;t=cKDTree(X[I]);d,j=t.query(X[I],k=40,distance_upper_bound=.012);ok=j<len(I);j=I[np.where(ok,j,0)];ok&=(np.linalg.norm(rest[j]-rest[I][:,None],axis=2)>.012)&((n[j]*n[I][:,None]).sum(2)<-.2)
        d=np.where(ok,d,9);q=d.argmin(1);h=d[np.arange(len(I)),q]<9
        if act is None:act=np.where(A@(A@(np.bincount(I[h],minlength=len(X)).astype(float)))>0)[0]
        i,o=I[h],j[np.arange(len(I)),q][h];dep=gap-((X[i]-X[o])*n[o]).sum(1);dep=np.clip(dep,0,.004);w=np.zeros(len(X));w[i]=dep*.5
        if (dep>gap*.5).sum()==0:break
        w=np.maximum(w,A@w);w=.5*w+.5*(A@w)
        if keep is not None:w*=1-keep
        X-=w[:,None]*n
    return X
def settle(a):   # a = skin of one moment ; only the folds and a margin around them are worked on
    from scipy.spatial import cKDTree
    X,ix,A,rest,keep=a;n=np.zeros_like(X);c=np.cross(X[ix[:,1]]-X[ix[:,0]],X[ix[:,2]]-X[ix[:,0]]);[np.add.at(n,ix[:,q],c) for q in range(3)];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15
    d,j=cKDTree(X).query(X,k=24,distance_upper_bound=.008);ok=j<len(X);j=np.where(ok,j,0);m=(ok&(np.linalg.norm(rest[j]-rest[:,None],axis=2)>.012)&((n[j]*n[:,None]).sum(2)<-.2)).any(1).astype(float);m[ix[turned(X,ix,A,lim=.4)].ravel()]=1;m*=keep<.99
    for _ in range(7):m=np.maximum(m,(A@m>0)*1.)
    t=(m[ix]>0).all(1)
    if not t.any():return X
    u,f=np.unique(ix[t],return_inverse=True);f=f.reshape(-1,3);B=graph(f,len(u));e=np.sort(np.r_[f[:,:2],f[:,1:],f[:,[0,2]]],1);e,c=np.unique(e,axis=0,return_counts=True);kp=keep[u].copy();rim=np.zeros(len(u));rim[e[c==1].ravel()]=1;kp=np.maximum(kp,rim);Y=X[u]
    for _ in range(3):Y=part(iron(Y,f,B,8,kp),f,B,rest[u],keep=kp)
    X=X.copy();X[u]=Y;return X
def settle_all(Ys,ix,rest,keep,n=3):
    import multiprocessing as mp
    A=graph(ix,len(rest))
    with mp.get_context('fork').Pool(n) as q:return q.map(settle,[(y,ix,A,rest,keep) for y in Ys],chunksize=4)
if __name__=='__main__':
    z=np.load(sys.argv[1]);ix=z['ix'];p=z['p'];A=graph(ix,len(p))
    for nm in('skin','skinp'):
        for i in(0,7):
            X=z[nm][i].astype(float);t=turned(X,ix,A);c=p[ix[t]].mean(1);r=np.abs(c);lab={'hand':(r[:,0]>.24)&(r[:,1]<.95),'elbow':(r[:,0]>.15)&(r[:,1]>.95)&(r[:,1]<1.25),'armpit':(r[:,1]>1.25)&(r[:,1]<1.45),'hip':(r[:,1]>.7)&(r[:,1]<1.05)&(r[:,0]<.2),'knee':(r[:,1]<.6)&(r[:,1]>.35),'head':r[:,1]>1.45}
            Y=iron(X,ix,A);print(nm,'t %.2f'%z['tk'][i],'turned',t.sum(),{k:int(v.sum()) for k,v in lab.items()},'after',turned(Y,ix,A).sum(),'moved most mm %.1f'%(np.linalg.norm(Y-X,axis=1).max()*1e3))
    X=z['p'].astype(float);print('at rest',turned(X,ix,A).sum())
