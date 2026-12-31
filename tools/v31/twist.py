# how far the upper arm is turned about its own length against the shoulder blade, over every movement (degrees, + = same sense on both sides), with the arm's elevation
import json,glob,os,sys;import numpy as np;from scipy.spatial.transform import Rotation as Ro
WK='$FLEXMIGO/walker/';C0=np.array(json.load(open(WK+'walk.json'))['c0']).reshape(-1,3)
def tw(F,s):
    h,g=(8,1) if s==0 else (17,1);Rh=Ro.from_quat(F[h,:,:4]);Rg=Ro.from_quat(F[g,:,:4]);q=(Rg.inv()*Rh);v=C0[h+1]-C0[h];v/=np.linalg.norm(v);Q=q.as_quat();Q*=np.where(Q[:,3:]<0,-1,1)
    t=np.degrees(2*np.arctan2(Q[:,:3]@v,Q[:,3]));t=(t+180)%360-180;d=q.apply(v);el=np.degrees(np.arccos(np.clip(-d[:,1],-1,1)));return t*(1 if s==0 else -1),el
if __name__=='__main__':
    for p in sorted(glob.glob(WK+'*.json')):
        m=os.path.basename(p)[:-5]
        try:F=np.array(json.load(open(p))['frames'],float)
        except Exception:continue
        if F.ndim!=3:continue
        t,e=tw(F,0);t2,e2=tw(F,1);lo=e<60;print('%-11s twist %5.0f..%4.0f  R %5.0f..%4.0f | elev %3.0f..%3.0f | arm low: %s'%(m,t.min(),t.max(),t2.min(),t2.max(),e.min(),e.max(),('%4.0f..%4.0f'%(t[lo].min(),t[lo].max()) if lo.any() else '-')))
