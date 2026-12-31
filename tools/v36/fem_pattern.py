# the pattern the leggings are cut from, as sports leggings are: 80 % of the body around, 95 % along the legs, and the part over the hips shorter still (more in front than behind), so that the cloth is stretched when standing and has no spare length to buckle when the hip bends.
# fem_pattern.py <P> [front] [back] ; run in work/F -> out/rest_shorts.npy (run2.py rs=1)
import sys,numpy as np
P=sys.argv[1];fr,bk=[float(v) for v in (sys.argv[2:4] or (.78,.88))];O=P+'/dl/root/out/';c=np.load(O+'cloth0.npz');X=c['X'][:int(c['n0'])].astype(float);T=c['T'][:int(c['nt0'])]
sm=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1));lo,hi,top=.70,.78,1.02;ys=np.linspace(0,1.2,1201);ys_=.5*(ys[1:]+ys[:-1])
def along(k):f=.95+(k-.95)*sm((ys_-lo)/(hi-lo))*(1-sm((ys_-top+.05)/.05));y=np.r_[0,np.cumsum(f*np.diff(ys))];return lambda q:np.interp(q,ys,y)-np.interp(lo,ys,y)
z0=np.median(X[(X[:,1]>.8)&(X[:,1]<1.),2]);u=sm((X[:,2]-z0+.06)/.12);y=along(fr)(X[:,1])*u+along(bk)(X[:,1])*(1-u);Y=np.c_[X[:,0]*.8,y,X[:,2]*.8]
e=np.r_[T[:,:2],T[:,1:],T[:,[2,0]]];L=lambda Z:np.linalg.norm(Z[e[:,0]]-Z[e[:,1]],axis=1);r=L(X)/L(Y);print('stretch it starts with p0/5/50/95/100',np.round(np.quantile(r,[0,.05,.5,.95,1]),2));np.save(O+'rest_shorts.npy',Y)
