# the skin and the flesh under it as an elastic body (projective dynamics, Bouaziz et al. 2014): every small patch keeps its shape and only turns (as-rigid-as-possible), a spring as soft as the flesh is thick holds it to the bones,
# inertia carries it from step to step (implicit Euler), and two parts of the body may not pass each other, with room for the clothes between them.
# python v35/soft.py <move>... -> v35/fl/<move>.npz
import sys;sys.path[:0]=['v35','v11'];from flesh import *;from scipy.sparse.linalg import splu
Ac=A.tocoo();ei,ej=Ac.row,Ac.col;E0=R[ei]-R[ej];deg=np.asarray(A.sum(1)).ravel()
from scipy.sparse import csr_matrix
ADD=csr_matrix((np.ones(len(ei)),(ei,np.arange(len(ei)))),(n,len(ei)))
KA=np.clip(.30/np.maximum(sf,.15),.25,2.);KA=KA*(1-SHO)+.035*SHO;KA[free]=6.   # hold on the bones; loose round the shoulder, where the bones say little about where skin goes
KM=.6   # inertia and the grip of a contact
LU=splu((diags(2*deg)-2*A+diags(KA+KM)).tocsc())
armL=np.isin(J[I][np.arange(n),W[I].argmax(1)],[8,9,10,11]);armR=np.isin(J[I][np.arange(n),W[I].argmax(1)],[17,18,19,20])
def rot(x):
    e=x[ei]-x[ej];G=(ADD@(e[:,:,None]*E0[:,None,:]).reshape(-1,9)).reshape(-1,3,3)
    n0=NI;return e,G
def turn(G,s):   # nearest rotation; the patch is nearly flat, so the direction out of the skin is given by the normal
    G=G+2e-4*s[:,:,None]*NI[:,None,:]*0+1e-9*np.eye(3);a,_,b=np.linalg.svd(G);d=np.linalg.det(a@b);a[:,:,2]*=np.sign(d)[:,None];return a@b
def run(Ms,keep,it=4,log=None):
    keep=set(keep);U=[];S=[];x=None
    for t,M in enumerate(Ms):
        y,s,B,y0=nodes(M);x=y.copy() if x is None else x
        if t:x=x+(y-yp)   # carried along with the bones, then settles
        yp=y;xt=x.copy()
        Q=turn(rot(x)[1],s);nr=np.einsum('vij,vj->vi',Q,NI)
        d,j=cKDTree(x).query(x,k=24,distance_upper_bound=.018);ok=np.isfinite(d);j=np.where(ok,j,0);ok&=(np.linalg.norm(R[j]-R[:,None],axis=2)>.055)&(dot(nr[j],nr[:,None])<.1)&~free[j]&~free[:,None]
        ok&=~((armL[j]&armL[:,None])|(armR[j]&armR[:,None]))   # inside of a bent elbow: hinge() already does that
        a=np.where(ok.any(1))[0];con=np.zeros(n)
        if len(a):
            jj,oo=j[a],ok[a];nn=nr[jj]-nr[a][:,None];nn/=np.linalg.norm(nn,axis=2,keepdims=True)+1e-9;g=wear[a][:,None]+wear[jj]+.001;sh=(sf[a][:,None]/(sf[a][:,None]+sf[jj]))
        for k in range(it):
            p=xt.copy()
            if len(a):
                q=x[a][:,None]-x[jj];h=dot(q,nn);lat=np.linalg.norm(q-h[...,None]*nn,axis=2);w=oo*np.clip(1-lat/.012,0,1);pen=np.clip(g-h,0,.012)*(w>0);c=(w*(pen>0)).sum(1)+1e-9
                P=((w*pen*sh)[...,None]*nn).sum(1)/c[:,None];hit=pen.max(1)>0;p[a[hit]]=(x[a]+3*P)[hit]
            if k:Q=turn(rot(x)[1],s)
            r=.5*np.einsum('eij,ej->ei',Q[ei]+Q[ej],E0)
            x=LU.solve(2*(ADD@r)+KA[:,None]*y+KM*p)
        if t in keep:
            v=x-y;nr=np.einsum('vij,vj->vi',Q,NI);U.append(np.einsum('vij,vj->vi',np.linalg.inv(B),v+nr*bulge(v,nr)[:,None]));S.append(left(x,nr)+(np.linalg.norm(x-y,axis=1).max(),))
    return np.array(U),np.array(S)
if __name__=='__main__':
    import os,time
    for mv in sys.argv[1:]:
        t=time.time();row=[l.split() for l in open('v19/moves.txt') if l.split()[:1]==[mv]][0];N_,NF,lead=map(int,row[1:4]);Mt=np.load('v19/sim/track_%s.npz'%mv)['M'];kp_=list(range(lead,min(lead+N_,len(Mt)),max(N_//40,1)));ids=sorted(set(range(0,kp_[-1]+1,3))|set(kp_))
        b=np.array([left(*nodes(Mt[k])[:2]) for k in kp_[::4]]);U,S=run(Mt[ids],[ids.index(k) for k in kp_]);np.savez_compressed('v35/fl/%s.npz'%mv,U=U.astype('f4'),k=kp_,M=Mt[kp_]);D=np.linalg.norm(U,axis=2);dt=np.linalg.norm(np.diff(U,axis=0),axis=2)
        print(mv,'steps',len(ids),'| overlapping nodes %d deepest %.0f mm -> %d, %.0f mm'%(b[:,0].max(),b[:,1].max()*1e3,S[:,0].max(),S[:,1].max()*1e3),'| moved furthest %.0f mm, 99%% %.0f'%(S[:,2].max()*1e3,np.quantile(D.max(0),.99)*1e3),'| step between frames, largest %.1f 99.9%% %.1f mm'%(dt.max()*1e3,np.quantile(dt.max(0),.999)*1e3),'%.0f s'%(time.time()-t),flush=True)
