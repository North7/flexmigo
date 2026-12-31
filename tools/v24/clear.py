# how far the bar's centre is from the front of the thighs, frame by frame (skin of the page, bones of the move): python v24/clear.py move ...
import sys,os,json,numpy as np;sys.path[:0]=['.','v13','v11']
from lib import rd,RD
from scipy.spatial.transform import Rotation as Ro
K=json.load(open(RD+'walk.json'));C0=np.array(K['c0']).reshape(-1,3)
_b=open(RD+'skin.bin','rb').read();_L={"count":66125,"p":[0,290849,8],"j":[501424,43712,4],"w":[545136,92619,4]}
V=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J=rd(_b,_L,'j').astype(int);Wt=rd(_b,_L,'w')/255.;Wt/=Wt.sum(1,keepdims=True)
m=(V[:,1]>.10)&(V[:,1]<1.0)&(abs(V[:,0])<.2);V,J,Wt=V[m],J[m],Wt[m]
for mv in sys.argv[1:]:
    src=mv if mv.endswith('.json') else RD+mv+'.json';d=json.load(open(src));F=np.array(d['frames']);B=np.array(d['bar']);o=[]
    for k in range(0,F.shape[1],2):
        nb=F.shape[0];R=Ro.from_quat(F[:,k,:4]).as_matrix();p=F[:,k,4:];X=np.zeros_like(V)
        for c in range(4):j=np.minimum(J[:,c],nb-1);X+=Wt[:,c:c+1]*(np.einsum('vij,vj->vi',R[j],V-C0[j])+p[j])
        by,bz=B[k];s=(abs(abs(X[:,0])-.10)<.06) if not os.environ.get('XALL') else (abs(X[:,0])>.02);dd=np.hypot(X[s,1]-by,X[s,2]-bz);o.append((dd.min()-.014)*1e3)
    o=np.array(o);print(mv.split('/')[-1],'gap between bar and leg skin, mm, every 2nd frame:',np.round(o).astype(int).tolist(),'| least %.0f'%o.min())
