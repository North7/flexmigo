# does the skin fold over itself? triangles whose outside has turned in against the body, by region.  python v32/fold.py <move>...
import sys;A_=sys.argv[1:];sys.argv=['x'];sys.path[:0]=['v31','v11'];from seen import *
c=lambda y:np.cross(y[SF[:,1]]-y[SF[:,0]],y[SF[:,2]]-y[SF[:,0]]);r=SV[SF].mean(1);n0_=c(SV);a0=np.linalg.norm(n0_,axis=1);Wd=np.zeros((len(SV),25));np.add.at(Wd,(np.arange(len(SV))[:,None],SJ),SW);Wt=Wd[SF].mean(1)
R_={'shoulder/armpit':(np.abs(r[:,0])>.07)&(np.abs(r[:,0])<.24)&(r[:,1]>1.25)&(r[:,1]<1.55),'chest/collar':(np.abs(r[:,0])<=.07)&(r[:,1]>1.3)&(r[:,1]<1.52),'hip/groin':(r[:,1]>.75)&(r[:,1]<1.05)}
for m in A_:
    M=np.load('v19/sim/track_%s.npz'%m)['M'];row=[l.split() for l in open('v19/moves.txt') if l.split()[0]==m][0];N,lead=int(row[1]),int(row[3]);best=None
    for t in(0,.25,.5,.75):
        k=min(len(M)-1,lead+int(t*N));y=posed(M[k],SV,SJ,SW);n1=c(y);b=np.einsum('tb,bij->tij',Wt,M[k][:25,:,:3]);e=np.einsum('tij,tj->ti',b,n0_);bad=(n1*e).sum(1)<0
        g={q:(int((bad&z_).sum()),round(float(np.linalg.norm(n1[bad&z_],axis=1).sum()/2*1e4),1)) for q,z_ in R_.items()};s=sum(v[0] for v in g.values())
        if best is None or s>best[0]:best=(s,t,g)
    print('%-11s worst t=%.2f '%(m,best[1]),' '.join('%s %d tri %.1f cm2'%(q,*v) for q,v in best[2].items()))
