# bar on the back: how near its surface comes to trunk and upper arms, him and her:  python v32/backgap.py bsquat goodmorning
import json,sys;sys.path.insert(0,'v31');from fsq import *
from scipy.spatial.transform import Rotation as Ro
al=np.ones(len(XM),bool);hw=(w_*np.isin(J,[ix(n+s) for s in'LR' for n in('ulna','rad','hand')])).sum(1);TR=(hw<.2)&(XM[:,1]>.9)&(XM[:,1]<1.55)
for m in sys.argv[1:]:
    d=json.load(open(WK+m+'.json'));F=np.array(d['frames']);bar=np.array(d['bar'])
    for k in(0,30,60):
        R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy()
        while len(R)<25:R=np.r_[R,R[1:2]];i=len(P);P=np.r_[P,(P[1]+R[1]@(C0[i]-C0[1]))[None]]
        H=her(R,P);db=np.zeros(3)
        for h,g in((11,V3(.26,.812,.0805)),(20,V3(-.26,.812,.0805))):db+=.5*(R[h]@((g-C0[h])*(SF[h]-1))+H[h]-P[h])
        for nm,X,C_,Q,b in(('him',XM,C0,P,bar[k]),('her',XF,C1,H,bar[k]+db[1:])):
            q=skinp(R,Q,X,C_,TR);r=(np.hypot(q[:,1]-b[0],q[:,2]-b[1])-.0145)*1e3;o=[]
            for a in(0,.05,.10,.13,.16,.20,.24):
                z=np.abs(np.abs(q[:,0])-a)<.012;o.append('%4.0f'%r[z].min())
            t=q-P[1] if 0 else None;print(m,k,nm,'bar surface to skin mm at x=0,5,10,13,16,20,24 cm:',' '.join(o),'bar y %.3f z %.3f'%tuple(b))
