# front squat arms: elbow spacing, height, direction. fsarm.py <label>=<folder> ...
import sys,json,os,numpy as np;sys.path.insert(0,'../ppf/t');from scipy.spatial.transform import Rotation as Ro;from fem_pose import her
un=lambda v:v/np.linalg.norm(v)
for a in sys.argv[1:]:
    tag,wk=a.split('=');F=np.array(json.load(open(wk+'/frontsquat.json'))['frames'],float);lf=json.load(open(wk+'/fem.json'))['lift'];L=lf.get('frontsquat') or [0];up=lf.get('frontsquatUp',0)
    for who in('him','her'):
        for k in(0,F.shape[1]//2):
            R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy()
            if who=='her':R,P,_=her(R,P,L[0]*1e-3,up,1,0)
            u=un(P[9]-P[8]);f=un(P[11]-P[9]);v=R[1]@[0,1,0];tu=R[1].T@u
            print(tag,who,'格%d'%k,'半寬 cm 肩%.1f 肘%.1f 腕%.1f'%(P[8][0]*100,P[9][0]*100,P[11][0]*100),'| 上臂比水平 %.0f° 對胸廓 %.0f° 朝內 %.0f°'%(np.degrees(np.arcsin(u[1])),np.degrees(np.arcsin(tu[1])),np.degrees(np.arctan2(-u[0],u[2]))),'| 前臂往外張 %.0f°'%np.degrees(np.arctan2(f[0],np.hypot(f[1],f[2]))),'| 肘彎 %.0f'%np.degrees(np.arccos(u@f)),'| 前傾 %.0f'%np.degrees(np.arctan2(v[2],v[1])))
