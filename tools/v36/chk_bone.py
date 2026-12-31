import sys;sys.path[:0]=['v11'];import numpy as np
from kp import C as JC
P,t,mv,key=sys.argv[1:5];key=int(key);z=np.load(P+'/b/solid.npz');X0,bb,kind=z['X'],z['bb'],z['kind'];o=P+'/dl/root/out/';d=np.load(o+mv+'_drive.npz');B=np.load(o+mv+'_bar.npz')['Y'][key];M=np.load('v19/sim/track_%s.npz'%mv)['M'][d['fr'][key]];M0=np.load(P+'/b/body0.npz')['M0'];ip=d['ip'];Y=d['Y'][key];X=d['X'][ip];ax=np.array([B[:,1].mean(),B[:,2].mean()])
at=lambda A,j,k:A[j][:,:3]@JC[k]+A[j][:,3]
print(t,'bar',ax.round(3))
for h,e in((8,9),(17,18)):
    r0,r1=at(M0,h,h),at(M0,h,e);u=(r1-r0)/np.linalg.norm(r1-r0);al=(X-r0)@u;rad=np.linalg.norm(X-r0-al[:,None]*u,axis=1)*1e3;k=(bb[ip]==h)&(kind[ip]==2)
    s,E=at(M,h,h),at(M,h,e);l=np.linalg.norm(E-s);v=(E-s)/l;ts=np.linspace(-.03,l,500);pt=s+ts[:,None]*v;dd=np.hypot(pt[:,1]-ax[0],pt[:,2]-ax[1]);j=dd.argmin()
    print(' hum',h,'len %.3f'%l,'shoulder',s.round(3),'bar axis to bone axis %.0f mm, at %.0f mm along'%(dd[j]*1e3,ts[j]*1e3),'pinned',k.sum(),'bone radius by 30 mm:',[int(rad[k&(al>=a)&(al<a+.03)].max()) if (k&(al>=a)&(al<a+.03)).any() else 0 for a in np.arange(-.03,.27,.03)])
