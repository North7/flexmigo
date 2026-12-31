# smallest gap between forearm+hand and thigh/hip/trunk surface; negative = inside
import json,numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
z=np.load('rig.npz');V,N,J,W=z['V'],z['N'].astype(float),z['J'],z['W']/255.;R=json.load(open('rig.json'));B=R['bones'];c0=np.array([R['c0'][b] for b in B])
dom=J[:,0]
def sets(s):
    arm=np.isin(dom,[B.index(x+s) for x in('ulna','rad','hand')])
    body=np.isin(dom,[B.index(x) for x in('pelvis','thorax','thighL','thighR')])
    return np.where(arm)[0][::9],np.where(body)[0][::4]
S={s:sets(s) for s in 'LR'}
def skin(ix,Rm,P):
    M=Rm[J[ix]];T=P[J[ix]]-np.einsum('vbij,vbj->vbi',M,c0[J[ix]])
    p=np.einsum('vb,vbi->vi',W[ix],np.einsum('vbij,vj->vbi',M,V[ix])+T);n=np.einsum('vb,vbij,vj->vi',W[ix],M,N[ix]);return p,n/np.linalg.norm(n,axis=1,keepdims=True)
def gap(Rm,P,s):
    a,b=S[s];pa,_=skin(a,Rm,P);pb,nb=skin(b,Rm,P);d,i=cKDTree(pb).query(pa);sg=((pa-pb[i])*nb[i]).sum(1)
    d=np.where((sg<0)&(d<.05),-d,d);return d.min()
def frames(path,step=6,s='L'):
    F=np.array(json.load(open(path))['frames']);return [gap(Ro.from_quat(F[:,k,:4]).as_matrix(),F[:,k,4:],s) for k in range(0,120,step)]
if __name__=='__main__':
    import sys
    for f in sys.argv[1:]:
        for s in 'LR':print(f,s,'gap mm',(np.array(frames(f,s=s))*1e3).round(0).astype(int))
