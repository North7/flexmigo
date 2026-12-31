# look at the finished cloth before packing. python v19/vx.py out half <move>:<k>:<dir>:<y> ...
import sys;sys.path[:0]=['v18','v11'];from look import *;from kp import posed
h=np.load('v19/hang.npz');T=h['T'];n0,nt0=int(h['n0']),int(h['nt0']);V,F,J,W=z['V'],z['F'],z['J'].astype(int),z['W'];I=[];hw=float(sys.argv[2]);U=np.unique(T);mp=-np.ones(len(h['X']),int);mp[U]=range(len(U));T=mp[T];n0=int((U<n0).sum())
for a in sys.argv[3:]:
    m,k,d,y=a.split(':');q=np.load('v19/sim/%s.xs.npz'%m);x=q['X'][int(k)].astype(float);M=q['M'][int(k)];d=np.array([float(v) for v in d.split(',')]);d/=np.linalg.norm(d);B=basis(d);b=1 if float(y)>1.05 else 0;c=(M[b][:,:3]@np.array([0,float(y),0])+M[b][:,3])@B.T;I.append(pic([(posed(M,V,J,W),F,.42),(x[:n0],T[:nt0],.62),(x[n0:],T[nt0:]-n0,1.)],[d],hw/210*1000,c[:2]-hw,c[:2]+hw))
k=4;H=min(i.shape[0] for i in I);w=min(i.shape[1] for i in I);I=[i[:H,:w] for i in I]
while len(I)%k:I.append(I[0]*0+18)
save(np.concatenate([np.concatenate(I[r:r+k],1) for r in range(0,len(I),k)],0),'../shots/%s.pgm'%sys.argv[1])
