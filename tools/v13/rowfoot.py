# seated row: tip the feet up so that the soles lie flat on 45 degree plates → v13/row.json ; prints where the plates go
import sys;sys.path[:0]=['v13','v11'];from lib import *
import os,shutil
if not os.path.exists('v13/before/row.json'):shutil.copy(RD+'row.json','v13/before/row.json')
from scipy.spatial.transform import Rotation as Ro
j=json.load(open('v13/before/row.json'));F=j['frames'];K=json.load(open('v11/web/walk.json'));bn=K['bones'];b=np.load('v11/body.npz');V,J,W=b['V'],b['J'].astype(int),b['W'];ix=bn.index
def sole(F,i=0):
    M=mats(K,F,i/120);import kp
    k=(V[:,1]<.012)&(V[:,0]>0);X=kp.lbs(M,V[k],J[k],W[k]);R=V[k];h=X[R[:,2]<-.02].mean(0);t=X[(R[:,2]>.08)&(R[:,2]<.14)].mean(0);return X,h,t
X,h,t=sole(F);a0=np.degrees(np.arctan2(t[1]-h[1],t[2]-h[2]));print('sole tilt now',a0.round(1));s=np.array(F[ix('shankL')][0][4:7])-np.array(F[ix('footL')][0][4:7]);print('shank from floor',np.degrees(np.arctan2(s[1],-s[2])).round(1))
D=Ro.from_rotvec([-np.radians(45-a0),0,0])
for S in 'LR':
    for i in range(len(F[0])):
        f=F[ix('foot'+S)][i];o=F[ix('toe'+S)][i];p=np.array(f[4:7]);f[:4]=(D*Ro.from_quat(f[:4])).as_quat().round(5).tolist();o[4:7]=(p+D.apply(np.array(o[4:7])-p)).round(5).tolist();o[:4]=(D*Ro.from_quat(o[:4])).as_quat().round(5).tolist()
X,h,t=sole(F);n=np.array([0,-1,1])/2**.5;u=np.array([0,1,1])/2**.5;d=X@n;print('now',np.degrees(np.arctan2(t[1]-h[1],t[2]-h[2])).round(1),'along normal',np.quantile(d,[.02,.5,.9,.98,1]).round(3),'along sole',(X@u).min().round(3),(X@u).max().round(3),'x',X[:,0].min().round(3),X[:,0].max().round(3))
c=n*(np.quantile(d,.95)+.009)+u*((X@u).min()+(X@u).max())/2;print('plate centre y z',c[1].round(4),(c[2]-0).round(4),'lift .004 to add back');mv=[np.ptp(np.array([x[4:7] for x in F[ix('footL')]]),axis=0).max()];print('foot moves',mv);json.dump(j,open('v13/row.json','w'),separators=(',',':'))
