# body in an A pose + the posed body for every frame of each motion, for the cloth simulation
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
S='v11/web';z=np.load('v8/skin.npz');V,F,J,W=z['V'],z['F'],z['J'].astype(int),z['W']/255.;W=W/W.sum(1,keepdims=True)
K=json.load(open(S+'/walk.json'));C=np.array(K['c0']);MO={}
FPS=60;CYC={'walk':66,'squat':216}
ARM=[[8,9,10,11],[17,18,19,20]];LEG=[[3,4,5,6,7],[12,13,14,15,16]]
def rest(a,l):   # arms out by a, legs out by l (radians), as (rot 21x3x3, joint position 21x3)
    Q=np.tile(np.eye(3),(25,1,1));P=C.copy()
    for ch,ang in((ARM[0],a),(ARM[1],-a),(LEG[0],l),(LEG[1],-l)):
        M=R.from_rotvec([0,0,ang]).as_matrix();o=C[ch[0]]
        for b in ch:Q[b]=M;P[b]=o+M@(C[b]-o)
    return Q,P
def at(m,p):
    X=MO[m];x=(p%1)*120;i=int(x)%120;j=(i+1)%120;f=x-int(x);A=X[:,i];Z=X[:,j];qa=A[:,:4].copy();qz=Z[:,:4]*np.sign((A[:,:4]*Z[:,:4]).sum(1))[:,None];q=qa*(1-f)+qz*f
    return R.from_quat(q).as_matrix(),A[:,4:]*(1-f)+Z[:,4:]*f
PAR={1:0,2:1,3:0,5:3,4:5,6:5,7:6,21:1,22:21,8:22,9:8,10:9,11:10,12:0,14:12,13:14,15:14,16:15,23:1,24:23,17:24,18:17,19:18,20:19}
def mix(a,b,e):   # joints stay together: every bone turns from its parent, and hangs on it
    if e>=1:return b
    Q=a[0].copy();P=a[1].copy();w=lambda x,y:R.from_rotvec((R.from_matrix(y)*R.from_matrix(x).inv()).as_rotvec()*e).as_matrix()@x
    Q[0]=w(a[0][0],b[0][0]);P[0]=a[1][0]*(1-e)+b[1][0]*e
    for k,p in PAR.items():
        l=lambda q,i:(q[0][p].T@q[0][k],q[0][p].T@(q[1][k]-q[1][p]));la,lb=l(a,0),l(b,0)
        Q[k]=w(a[0][k],b[0][k]) if k in(8,17) else Q[p]@w(la[0],lb[0]);P[k]=P[p]+Q[p]@(la[1]*(1-e)+lb[1]*e)
    return Q,P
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

SET=dict(rdl=(4.4,140),thrust=(3.8,200))
def full25(F):   # the old movements carry no shoulder girdle: it stands still on the chest
    F=[list(b) for b in F]
    if len(F)<25:
        for i in range(len(F),25):F.append([x[:4]+list(np.array(x[4:7])+R.from_quat(x[:4]).as_matrix()@(C[i]-C[1])) for x in F[1]])
    return np.array(F)
for m in sys.argv[1:]:
    T,lead=SET[m];d=json.load(open('v13/mov/%s.json'%m));MO[m]=full25(d['frames']);BR=np.array(d['bar']);N=round(T*60);t=[];rod=[]
    ab=lambda p:(lambda x,i:BR[i%120]*(1-(x-i))+BR[(i+1)%120]*(x-i))((p%1)*120,int((p%1)*120))
    for k in range(lead):e=min(1,k/(lead-25));e=e*e*(3-2*e);t.append(mix(A0,at(m,0),e));u=np.clip((k-(lead-60))/45,0,1);u=u*u*(3-2*u);rod.append(ab(0)+(1-u)*(np.array([.5,0]) if m=='thrust' else np.array([0,.5])))
    for k in range(int(1.3*N)+1):t.append(at(m,k/N));rod.append(ab(k/N))
    np.savez('v11/sim/track_%s.npz'%m,M=np.array([mats(*q) for q in t]));np.array(rod,'<f4').tofile('v11/sim/%s.rod'%m);print(m,len(t),N,lead)
