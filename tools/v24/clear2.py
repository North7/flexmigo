# like clear.py, for a few frames: where the bar is, where the knee is, and which skin point is nearest (to see which part of the leg the bar still touches)
import sys,json,numpy as np;sys.path[:0]=['.','v13','v11']
from lib import rd,RD
from scipy.spatial.transform import Rotation as Ro
K=json.load(open(RD+'walk.json'));C0=np.array(K['c0']).reshape(-1,3);BN=K['bones']
_b=open(RD+'skin.bin','rb').read();_L={"count":66125,"p":[0,290849,8],"j":[501424,43712,4],"w":[545136,92619,4]}
V=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J=rd(_b,_L,'j').astype(int);Wt=rd(_b,_L,'w')/255.;Wt/=Wt.sum(1,keepdims=True)
m=(V[:,1]>.10)&(V[:,1]<1.0)&(abs(V[:,0])<.2);V,J,Wt=V[m],J[m],Wt[m]
d=json.load(open(sys.argv[1]));F=np.array(d['frames']);B=np.array(d['bar']);kn=[i for i,n in enumerate(BN) if 'shank' in n.lower() or 'tibia' in n.lower()][:1]
print('knee bone',[BN[i] for i in kn],'rest',C0[kn[0]].round(3))
for k in [int(x) for x in sys.argv[2:]]:
    nb=F.shape[0];R=Ro.from_quat(F[:,k,:4]).as_matrix();p=F[:,k,4:];X=np.zeros_like(V)
    for c in range(4):j=np.minimum(J[:,c],nb-1);X+=Wt[:,c:c+1]*(np.einsum('vij,vj->vi',R[j],V-C0[j])+p[j])
    by,bz=B[k];s=(abs(abs(X[:,0])-.10)<.06);dd=np.hypot(X[s,1]-by,X[s,2]-bz);q=dd.argmin();kp=R[kn[0]]@(C0[kn[0]]-C0[kn[0]])+p[kn[0]]
    print('frame %3d bar y %.3f z %.3f | knee y %.3f z %.3f | bar above knee %+.0f mm | gap %+.0f mm | nearest skin: rest y %.3f (rest knee y %.3f), now y %.3f z %.3f x %.3f'%(k,by,bz,kp[1],kp[2],(by-kp[1])*1e3,(dd.min()-.014)*1e3,V[s][q,1],C0[kn[0]][1],X[s][q,1],X[s][q,2],X[s][q,0]))
