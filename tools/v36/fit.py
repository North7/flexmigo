# how the leggings sit: gap to the skin and stretch against the start, by height. fit.py <P> tag:frame ...
import sys,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
P=sys.argv[1];A=sys.argv[2:];sys.argv=sys.argv[:2];from cloth0 import near
O=P+'/dl/root/out/';q=np.load(P+'/b/solid.npz');S=q['S'];T=np.load(O+'tri_shorts.npy');E=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0)
for a in A:
    t,f=a.split(':');f=int(f);x=np.load(O+t+'_shorts.npy')[[0,f]].astype(float);b=np.load(O+t+'_body.npy')[f].astype(float);s,_,_=near(x[1],b,S);l=[np.linalg.norm(y[E[:,0]]-y[E[:,1]],axis=1) for y in x];r=l[1]/l[0];d=np.abs((x[0][E[:,0]]-x[0][E[:,1]])[:,1])/l[0];y0=x[0][:,1];ym=y0[E].mean(1);print(a)
    for lo,hi in((.15,.35),(.35,.5),(.5,.65),(.65,.75),(.75,.85),(.85,1.1)):
        k=(y0>lo)&(y0<=hi);e=(ym>lo)&(ym<=hi);print('  start height %.2f-%.2f gap mm p5/50/95/max'%(lo,hi),np.quantile(s[k]*1e3,[.05,.5,.95,1]).round(1),'length now/start: across',np.quantile(r[e&(d<.3)],[.1,.5,.9]).round(2),'along',np.quantile(r[e&(d>.9)],[.1,.5,.9]).round(2))
