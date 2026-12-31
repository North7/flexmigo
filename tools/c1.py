# body in an A pose + the posed body for every frame of each motion, for the cloth simulation
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
S=sys.argv[1];z=np.load('v8/skin.npz');V,F,J,W=z['V'],z['F'],z['J'].astype(int),z['W']/255.;W=W/W.sum(1,keepdims=True)
K=json.load(open(S+'/walk.json'));C=np.array(K['c0']);MO={'walk':np.array(K['frames']),'squat':np.array(json.load(open(S+'/squat.json'))['frames'])}
FPS=60;CYC={'walk':66,'squat':216}
ARM=[[8,9,10,11],[17,18,19,20]];LEG=[[3,4,5,6,7],[12,13,14,15,16]]
def rest(a,l):   # arms out by a, legs out by l (radians), as (rot 21x3x3, joint position 21x3)
    Q=np.tile(np.eye(3),(21,1,1));P=C.copy()
    for ch,ang in((ARM[0],a),(ARM[1],-a),(LEG[0],l),(LEG[1],-l)):
        M=R.from_rotvec([0,0,ang]).as_matrix();o=C[ch[0]]
        for b in ch:Q[b]=M;P[b]=o+M@(C[b]-o)
    return Q,P
def at(m,p):
    X=MO[m];x=(p%1)*120;i=int(x)%120;j=(i+1)%120;f=x-int(x);A=X[:,i];Z=X[:,j];qa=A[:,:4].copy();qz=Z[:,:4]*np.sign((A[:,:4]*Z[:,:4]).sum(1))[:,None];q=qa*(1-f)+qz*f
    return R.from_quat(q).as_matrix(),A[:,4:]*(1-f)+Z[:,4:]*f
def mix(a,b,e):
    if e>=1:return b
    ra=R.from_matrix(a[0]);d=(R.from_matrix(b[0])*ra.inv()).as_rotvec();return (R.from_rotvec(d*e)*ra).as_matrix(),a[1]*(1-e)+b[1]*e
def mats(Q,P):   # 21x3x4 taking rest points to the pose
    return np.concatenate([Q,(P-np.einsum('bij,bj->bi',Q,C))[:,:,None]],2)
def skin(M,V,J,W):
    B=np.einsum('vk,vkij->vij',W,M[J]);return np.einsum('vij,vj->vi',B[:,:,:3],V)+B[:,:,3]
A0=rest(np.radians(38),np.radians(9))
def track(m,cycles):
    T=[];N=CYC[m];lead=70 if m=='walk' else 90
    s0=0. if m=='squat' else .25
    for k in range(lead):
        e=min(1,k/(lead-20));e=e*e*(3-2*e);T.append((mix(A0,at(m,s0),e),None))
    for k in range(cycles*N+1):T.append((at(m,s0+k/N),(s0+k/N)))
    return T
if __name__=='__main__':
    np.savez('v9/body.npz',V=V,F=F,J=J,W=W,A=skin(mats(*A0),V,J,W),MA=mats(*A0))
    for m,c in(('walk',3),('squat',2)):
        T=track(m,c);np.savez('v9/track_%s.npz'%m,M=np.array([mats(*t[0]) for t in T]),p=np.array([-1 if t[1] is None else t[1] for t in T]));print(m,len(T))
