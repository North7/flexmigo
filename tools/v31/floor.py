import json,sys;from fsq import *
from scipy.spatial.transform import Rotation as Ro
al=np.ones(len(XM),bool)
for m in sys.argv[1:]:
    d=json.load(open(WK+m+'.json'));F=np.array(d['frames'])
    for k in(0,60):
        R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy()
        while len(R)<25:R=np.r_[R,R[1:2]];i=len(P);P=np.r_[P,(P[1]+R[1]@(C0[i]-C0[1]))[None]]
        H=her(R,P);Ym=skinp(R,P,XM,C0,al);Yh=skinp(R,H,XF,C1,al);D=(P[6]-H[6]+P[15]-H[15])/2
        g=lambda b:(w_*np.isin(J,b)).sum(1)>.6
        for n,Y in(('him',Ym),('her',Yh+D)):print(m,k,n,'lowest mm: toes %.0f foot %.0f shin %.0f thigh %.0f pelvis %.0f hands %.0f trunk %.0f'%tuple(1e3*Y[g(b),1].min() for b in([7,16],[6,15],[5,14],[3,12],[0],[11,20],[1])))
