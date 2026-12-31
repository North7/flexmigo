# how much inside-out skin can be seen around the bend, from 20 directions
import sys;sys.path.insert(0,'v18');from hp import *
G=[];
for i in range(20):
    y=1-2*(i+.5)/20;r=np.sqrt(1-y*y);a=i*2.39996;G.append((r*np.cos(a),y,r*np.sin(a)))
def seen(o,q,part='arm',side=1,img=None,mm=1.):
    y=V[F].mean(1);z_=(y[:,0]*side>.15)&(y[:,1]>1.04)&(y[:,1]<1.21) if part=='arm' else (y[:,0]*side>0)&(y[:,1]>.38)&(y[:,1]<.56)
    pts=q[np.unique(F[z_])];keep_=np.linalg.norm(q[F].mean(1)-pts.mean(0),axis=1)<.75;Fk=F[keep_];zk=z_[keep_];tot=0;worst=(0,None);R_o=[]
    for d in G:
        B=basis(d);X=(q@B.T);a=np.r_[(pts@B.T).min(0)[:2]-.01,(X[np.unique(Fk)]).min(0)[2]-.01];lo=a
        sel=np.unique(Fk);lo=X[sel].min(0)-.004;Q=((X-lo)/np.array([mm*1e-3,mm*1e-3,1])).astype('f4');w,h=(Q[sel][:,:2].max(0)+3).astype(int);Z=np.empty(w*h,'f4');O=np.empty(w*h,'i4');lib_ras(np.ascontiguousarray(Q),np.ascontiguousarray(Fk.astype('i4')),len(Fk),int(w),int(h),Z,O);O=O.reshape(h,w)
        fn=np.cross(X[Fk[:,1]]-X[Fk[:,0]],X[Fk[:,2]]-X[Fk[:,0]])[:,2];b=(O>=0)&(fn[np.maximum(O,0)]<0)&zk[np.maximum(O,0)];A_=b.sum()*mm*mm;tot+=A_;R_o.append((A_,d,Z.reshape(h,w),b,O))
        if A_>worst[0]:worst=(A_,np.round(d,2))
    return tot/20,worst,R_o
import lib as _L;lib_ras=_L._l.ras
if __name__=='__main__':
    from functools import partial
    MS=(('thrust',0),('dip',.45),('ohext',.05),('row',.5),('facepull',.45),('pushup',.45),('curl',.3),('ohp',0))
    PRS={'now':cur}
    for m,t in MS:
        for nm,P in PRS.items():
            o,i,q,n,fl=bad(mats(K,frames(m),t),P,ret=True);print('%-9s'%m,nm,*['side %d mean %.1f worst %.0f %s'%(s,*seen(o,q,'arm',s)[:2][0:1],*seen(o,q,'arm',s)[1]) for s in(1,-1)],flush=True)
