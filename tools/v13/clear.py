# every frame: distance from bar (or its sleeve) to skin without the hands, and from the arms to trunk and thighs
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp,rest
from rest import BV,BJ,BW,dom,K
A=np.isin(dom,[9,18])|(np.isin(dom,[10,11,19,20])&(BV[:,1]>.9));H=np.isin(dom,[11,20]);body=np.isin(dom,[0,1,3,12,4,13]);nh=~np.isin(dom,[10,11,19,20])
m=sys.argv[1];F=json.load(open(RD+m+'.json'));B=np.array(F['bar']);r,xm=(.046,.20) if m=='thrust' else (.014,.9);out=[];arm=[]
for i in range(0,120,2):
    X=kp.lbs(mats(K,F['frames'],i/120),BV,BJ,BW)
    k=nh&(np.abs(X[:,0])<xm);out.append((np.hypot(X[k,1]-B[i,0],X[k,2]-B[i,1]).min()-r)*1e3)
    k=nh;out2=(np.hypot(X[k,1]-B[i,0],X[k,2]-B[i,1]).min()-.014)*1e3;arm.append((out2,(cKDTree(X[body&(np.abs(BV[:,0])<.2)]).query(X[np.isin(dom,[10,19])][::3])[0].min())*1e3))
arm=np.array(arm);print(m,'bar/sleeve to skin mm min %.1f max %.1f'%(min(out),max(out)),'| steel to skin min %.1f'%arm[:,0].min(),'| forearm to body min %.1f'%arm[:,1].min())
