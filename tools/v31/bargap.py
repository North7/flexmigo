# how near the bar comes to the trunk, him and her (her soft tissue counted): python v31/bargap.py
import json;from fsq import *
from scipy.spatial.transform import Rotation as Ro
arm=(w_*np.isin(J,[ix(n+s) for s in'LR' for n in('hum','ulna','rad','hand')])).sum(1);TR=(arm<.3)&(XM[:,1]>.5)&(XM[:,1]<1.6)
for m in 'bench cgbench incline ohp skull bentrow row pulldown uprow bbcurl pushdown sapulldown deadlift sumo rdl thrust frontsquat bsquat goodmorning pallof'.split():
    d=json.load(open(WK+m+'.json'));F=np.array(d['frames']);bar=np.array(d['bar']);nf=len(bar);o={'him':(9,),'her':(9,)}
    if bar.ndim!=2 or bar.shape[1]!=2:print(m,'bar shape',bar.shape);continue
    for k in range(0,nf,6):
        R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy();H=her(R,P);db=np.zeros(3)
        for h,g in((11,V3(.26,.812,.0805)),(20,V3(-.26,.812,.0805))):db+=.5*(R[h]@((g-C0[h])*(SF[h]-1))+H[h]-P[h])
        for nm,X,C_,Q,b in(('him',XM,C0,P,bar[k]),('her',XF,C1,H,bar[k]+db[1:])):
            q=skinp(R,Q,X,C_,TR);r=np.hypot(q[:,1]-b[0],q[:,2]-b[1]);i=r.argmin();v=(r[i]-.0145)*1e3
            nrmz=R[1][:,2];hs=(q[:,1:]@nrmz[1:]);ax=np.cross(nrmz,[1,0,0]);t=(q-np.r_[0,b])@ax;s=np.abs(t)<.012;dep=(hs[s].max()-(b@nrmz[1:]-.0145))*1e3 if s.any() else -99
            c=(-dep if nm=='her' or 1 else v,k,X[TR][i].round(2).tolist());o[nm]=min(o[nm],(round(float(-dep)),k,round(float(v)),c[2]))
    print(m,o)
