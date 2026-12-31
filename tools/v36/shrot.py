# true shoulder angles in the chest's frame: elevation of the upper arm (0 hangs, 90 level), its plane (0 side, 90 front), turn about its own length (0 = forearm forward, + = forearm turned down/in). shrot.py <WK> move...
import sys,json,numpy as np;from scipy.spatial.transform import Rotation as Ro;sys.path.insert(0,'../ppf/t');un=lambda v:v/np.linalg.norm(v)
import os;os.environ['WK']=sys.argv[1]
from fem_pose import her,fj
for mv in sys.argv[2:]:
    d=json.load(open(sys.argv[1]+'/'+mv+'.json'));F=np.array(d['frames'],float);n=F.shape[1];L=fj['lift'].get(mv) or [0];up=fj['lift'].get(mv+'Up',0) or 0;gx=(fj.get('grip')or{}).get(mv,0)
    for who in('him','her'):
        o=[]
        for k in range(0,n,max(1,n//12)):
            R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy()
            if who=='her':R,P,_=her(R,P,L[int(k/n*len(L))%len(L)]*1e-3,up,1,gx,mv in('deadlift','sumo'))
            T=R[1];u=un(P[9]-P[8]);f=P[11]-P[9];tu,tf=T.T@u,T.T@f
            el=np.degrees(np.arccos(-tu[1]));pl=np.degrees(np.arctan2(tu[2],tu[0]));eb=np.degrees(np.arccos(np.clip(u@un(f),-1,1)))
            q=un(tf-tu*(tf@tu));zr=un(np.cross(tu,[0,1.,0])*(-1));zr=zr if zr[2]>0 or tu[0]<0 else -zr   # level direction square to the arm, forward
            dn=un(np.cross(zr,tu));dn=dn if dn[1]<0 else -dn;ro=np.degrees(np.arctan2(q@dn,q@zr));o.append((k,round(el),round(pl),round(ro),round(eb),round((P[9,1]-P[8,1])*100,1),round((P[11,1]-P[8,1])*100,1)))
        print(mv,who,'grip half %.3f'%P[11][0]);print('  frame, elevation, plane, turn in, elbow, elbow above shoulder cm, wrist above shoulder cm');[print('  ',x) for x in o]
