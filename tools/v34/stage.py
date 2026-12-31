# at which step does the cloth go into the shoulder: simulated, ironed, packed. python v34/stage.py move N lead [t...]
import sys,numpy as np;sys.path[:0]=['v11','v13'];from kp import posed;from scipy.spatial import cKDTree
mv,N,lead=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);ts=[float(v) for v in sys.argv[4:]]or[.1,.15,.2,.25,.3,.5,.7,.75,.8,.85,.9]
h=np.load('v19/hang.npz');X0=h['X'];T=h['T'];n0=int(h['n0']);z=np.load('v11/body.npz');V,J,W,F=z['V'],z['J'].astype(int),z['W'],z['F']
aw=(W*np.isin(J,[8,17])).sum(1);use=(V[:,1]>1.15)&(np.abs(V[:,0])>.09)&((W*np.isin(J,[10,11,19,20])).sum(1)<.2)
def sn(s):
    c=np.cross(s[F[:,1]]-s[F[:,0]],s[F[:,2]]-s[F[:,0]]);o=np.zeros_like(s);[np.add.at(o,F[:,k],c) for k in range(3)];return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
def cnt(x,M):
    s=posed(M,V,J,W);q=sn(s);r=[]
    for part in(aw>.45,aw<=.55):
        i=np.where(use&part)[0];d,j=cKDTree(s[i]).query(x,k=3);j=i[j];g=((x[:,None]-s[j])*q[j]).sum(2);r.append((g.max(1)<-.0005)&(d[:,0]<.03));dep=g.max(1)
    b=r[0]|r[1];return int(r[0].sum()),int(r[1].sum())
Mt=np.load('v19/sim/track_%s.npz'%mv)['M'];R=[np.memmap('v19/sim/%s.%s'%(mv,e),'<f4','r').reshape(-1,len(X0),3) for e in('raw','out')];a=np.load('v19/sim/%s.xs.npz'%mv)
sh=(X0[:,1]>1.15)&(np.arange(len(X0))>=n0)&(np.abs(X0[:,0])>.09)
cy=(len(R[0])-lead-1)//N;st=lead+(cy-1)*N;X=a['X'];n1=len(X)
b2=None
for t in ts:
    f=int(st+t*N);k=int(round(t*n1))%n1;print('t %.2f frame %d'%(t,f),'(cloth in arm, in trunk) sim',cnt(np.asarray(R[0][f][sh]).astype(float),Mt[f]),'ironed',cnt(np.asarray(R[1][f][sh]).astype(float),Mt[f]),'packed(all shirt)',cnt(X[k][-20000:].astype(float),a['M'][k]))
