# joint angles of the left arm in a movement, read from the page's frames: python v25/armang.py move ... (frame 0, a quarter and half way)
# upper arm against the chest: how far it is lifted, toward where, and how far it is turned about its own length (0 = as in the resting body); elbow bend; forearm turn (0 palm-forward resting, 170 fully turned over); wrist bend, side bend and twist
import sys,json,numpy as np
from scipy.spatial.transform import Rotation as Ro
RD='$FLEXMIGO'
K=json.load(open(RD+'walk.json'));BN=K['bones'];C=np.array(K['c0']);ix=BN.index;un=lambda v:v/np.linalg.norm(v)
r0=un(C[ix('ulnaL')]-C[ix('humL')]);f0=un(C[ix('handL')]-C[ix('ulnaL')]);FA=un(C[ix('handL')]-C[ix('ulnaL')])
def twist(R,ax):q=Ro.from_matrix(R).as_quat();a=2*np.arctan2(q[:3]@ax,q[3]);return np.degrees((a+np.pi)%(2*np.pi)-np.pi)
def angles(F,k):
    R=lambda n:Ro.from_quat(F[ix(n),k,:4]).as_matrix()
    T=R('thorax');H=T.T@R('humL');d=H@r0;lift=np.degrees(np.arccos(np.clip(d@r0,-1,1)));plane=np.degrees(np.arctan2(d[2],d[0]))   # direction of the upper arm in the chest's frame: +x out to the side, +z forward
    ax=np.cross(r0,d);n=np.linalg.norm(ax);S=Ro.from_rotvec(ax/n*np.arctan2(n,r0@d)).as_matrix() if n>1e-8 else np.eye(3);tw=twist(S.T@H,r0)
    U=R('ulnaL');el=np.degrees(np.arccos(np.clip((R('humL')@r0)@(U@f0),-1,1)));pr=twist(U.T@R('radL'),FA);pr=pr+360 if pr<-60 else pr
    w=Ro.from_matrix(R('radL').T@R('handL')).as_rotvec(degrees=True)
    return dict(lift=lift,toward=plane,turn=tw,elbow=el,forearm=pr,wrist_bend=w[0],wrist_twist=w[1],wrist_side=w[2],down=d[1])
if __name__=='__main__':
    for m in sys.argv[1:]:
        F=np.array(json.load(open(RD+m+'.json'))['frames'])
        if F.shape[0]<25:print(m,'has',F.shape[0],'bones: no collar bone or shoulder blade of its own');
        for k in(0,30,60):
            a=angles(F,k);print('%-11s frame %3d: upper arm lifted %3.0f toward %4.0f (0 side, 90 front, -90 back), turned %4.0f | elbow %3.0f | forearm %4.0f | wrist bend %4.0f side %4.0f twist %4.0f'%(m,k,a['lift'],a['toward'],a['turn'],a['elbow'],a['forearm'],a['wrist_bend'],a['wrist_side'],a['wrist_twist']))
