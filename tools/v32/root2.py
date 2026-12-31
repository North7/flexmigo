import sys;m=sys.argv[1];sys.argv=['x'];sys.path[:0]=['v31','v11'];from seen import *
from scipy.spatial import cKDTree as KT
G=np.load('v19/hang.npz');x0=G['X'];GW=G['GW'];T0=G['T'];n0a=int(G['n0']);row=[l.split() for l in open('v19/moves.txt') if l.split()[0]==m][0];N,lead=int(row[1]),int(row[3]);K=dict(a.split('=') for a in row[5:] if not a.startswith('sim:'))
bn=np.zeros_like(x0);c=np.cross(x0[T0[:,1]]-x0[T0[:,0]],x0[T0[:,2]]-x0[T0[:,0]]);[np.add.at(bn,T0[:,j],c) for j in range(3)];bn/=np.linalg.norm(bn,axis=1,keepdims=True)+1e-12
arm=GW[:,[8,9,10,11,17,18,19,20]].sum(1);i=np.arange(nA);pin=np.zeros(nA,bool)
if 'back' in K:pin|=(bn[:,2]<-.45)&(np.abs(x0[:,0])<.17)&(x0[:,1]>.80)&(x0[:,1]<1.42)&(arm<.5)&(i>=n0a)
if K.get('ride')=='2':pin|=(x0[:,1]<1.)&(x0[:,2]>0)&(arm<.5)
if 'front' in K:pin|=(bn[:,2]>.5)&(np.abs(x0[:,0])<.19)&(x0[:,1]>.6)&(x0[:,1]<1.36)&(arm<.5)&(i>=n0a)
X=np.memmap('v19/sim/%s.raw'%m,'<f4','r').reshape(-1,nA,3);M=np.load('v19/sim/track_%s.npz'%m)['M'];sh=np.arange(n0a,nA)
trunk=np.where(saw<.5)[0]
for k in(lead,lead+N//2):
    y=posed(M[k],SV,SJ,SW);sn=nrm(y);xx=np.array(X[k][sh],float);d,j=KT(y[trunk]).query(xx);j=trunk[j];s=((xx-y[j])*sn[j]).sum(1);bad=(d<.05)&(s<-.003)&(arm[sh]<.5)
    q_=sh[bad];r=G['GR'][q_];print('%-10s t=%.1f'%(m,(k-lead)/N),'shirt inside trunk %d worst %.0f mm | held to body %d free %d'%(bad.sum(),s[bad].min()*1e3 if bad.any() else 0,pin[q_].sum(),(~pin[q_]).sum()),'free centre',r[~pin[q_]].mean(0).round(2) if (~pin[q_]).any() else '-')
