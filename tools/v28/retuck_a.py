# 2026-12-31, after v28/swap.py: same as v13/cover.py, reading the new body and writing under v28/
# how open to the outside each point is on the standing body, counting only its own body part as cover → v13/cover.npz
import sys;sys.path[:0]=['v13'];from lib import *
K,buf,P,ID,J,W,N,T,cn=load();nm=[x[0].lower() if x else '' for x in K['names']];nI=max(ID.max()+1,len(nm))
F=np.zeros((len(P),25));[np.add.at(F,(np.arange(len(P)),J[:,k]),W[:,k]) for k in range(4)]
bn=K['bones'];print(bn);cnt=np.bincount(ID,minlength=nI);mean=lambda c:np.bincount(ID,F[:,c].sum(1),nI)/np.maximum(cnt,1)
aL,aR,lL,lR=[[i for i,b in enumerate(bn) if b in s] for s in(('humL','ulnaL','radL','handL'),('humR','ulnaR','radR','handR'),('thighL','shankL','patL','footL','toeL'),('thighR','shankR','patR','footR','toeR'))]
reg=np.zeros(nI,int)
for r,c in((1,aL),(2,aR),(3,lL),(4,lR)):reg[mean(c)>.5]=r
de=np.array([bool(re.search('deltoid|pectoralis|latissimus|teres|supraspin|infraspin|subscap|coraco',x)) for x in nm+['']*(nI-len(nm))]);gl=np.array([bool(re.search('glute|tensor|sartor|iliac|psoas|rectus fem|oblique',x)) for x in nm+['']*(nI-len(nm))])
G=np.random.default_rng(1);k=np.arange(90)+.5;ph=np.arccos(1-2*k/90);th=np.pi*(1+5**.5)*k;V=np.c_[np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)]
e=np.zeros(len(P))
for r in range(5):
    occ=(reg==r)|(de if r<3 else False)|(gl if r in(0,3,4) else False);tt=T[occ[ID[T[:,0]]]];use=np.unique(tt);mp=np.full(len(P),-1,'i4');mp[use]=np.arange(len(use),dtype='i4');X=P[use];t2=mp[tt].astype('i4');n=N[use];s=np.zeros(len(use));c=np.zeros(len(use))
    for d in V:
        q,Z,O=view(X,t2,d,1.2);cs=n@basis(d)[2];x=np.round(q[:,:2]).astype(int);see=(cs>.12)&(q[:,2]>=Z[x[:,1],x[:,0]]-.0022);s+=see*cs;c+=np.maximum(cs,0)
    m=reg[ID[use]]==r;e[use[m]]=(s/np.maximum(c,1e-6))[m];print(r,m.sum(),(e[use[m]]<.02).mean().round(3),flush=True)
np.savez('v28/cover.npz',e=e,reg=reg)
