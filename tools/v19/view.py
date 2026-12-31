# quick shaded look at simulated frames with the body. python v19/view.py out <file.out>:<move>:<frame>:<x,y,z dir>:<yc>[:<half>] ...
import sys;sys.path[:0]=['v18','v11'];from look import *;from kp import posed
h=np.load('v19/hang.npz');T=h['T'];n=len(h['X']);n0,nt0=int(h['n0']),int(h['nt0']);V,F,J,W=z['V'],z['F'],z['J'].astype(int),z['W'];I=[]
for a in sys.argv[2:]:
    p=a.split(':');Q=np.memmap('v19/sim/'+p[0],'<f4','r').reshape(-1,n,3);f=int(p[2]);x=np.asarray(Q[f]).astype(float);M=np.load('v19/sim/track_%s.npz'%p[1])['M'][f];d=np.array([float(v) for v in p[3].split(',')]);d/=np.linalg.norm(d);B=basis(d);hw=float(p[5]) if len(p)>5 else .3
    b=1 if p[4]!='h' else 0;c=(M[1][:,:3]@np.array([0,float(p[4]),0])+M[1][:,3])@B.T if float(p[4])>1.05 else (M[0][:,:3]@np.array([0,float(p[4]),0])+M[0][:,3])@B.T
    I.append(pic([(posed(M,V,J,W),F,.42),(x[:n0],T[:nt0],.62),(x[n0:],T[nt0:]-n0,1.)],[d],hw/210*1000,c[:2]-hw,c[:2]+hw))
k=4;H=min(i.shape[0] for i in I);w=min(i.shape[1] for i in I);I=[i[:H,:w] for i in I]
while len(I)%k:I.append(I[0]*0+18)
save(np.concatenate([np.concatenate(I[r:r+k],1) for r in range(0,len(I),k)],0),'../shots/%s.pgm'%sys.argv[1])
