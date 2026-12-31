import sys;sys.path.insert(0,'v18');from vis import *;from functools import partial;from concurrent.futures import ProcessPoolExecutor
MS=(('thrust',0),('dip',.45),('ohext',.05),('row',.5),('facepull',.45),('pushup',.45),('curl',.3),('ohp',0))
def gen(arm,s,t,r0,h,H,d,f,c,i,A,L,TW,W0=(-.004,.040),E0=.024,E1=.006,ew=(0,.036),lat=0.,p=3.,xs=0.,tan=1.2,plane=0,noLim=0):
    T=np.tan(min(t,2.5)*.5);far=1-(ss(.075,.165,H) if arm else ss(.095,.205,H));w=ss(W0[0],W0[1],r0)*ss(.12,.60,t)*far
    x=np.maximum(r0-xs,0)*min(T,tan if arm else .95);g=(H**p+x**p)**(1/p);k=ss(.5,1.7,t);g=H+(g-H)*far
    r=r0+(.0022 if arm else .0030)*k*np.exp(-((g-x-.012)/.012)**2);lim=g/max(T,1e-3);r2=-np.log(np.exp(-r*260)+np.exp(-lim*260))/260;m=(T>=1)*ss(1,1.25,T);r=r+(r2-r)*m*(1-noLim)
    o=c+(d-np.outer(r0,f)-np.c_[0*h,h,0*h])+np.outer(r,f)+np.c_[0*h,np.where(h<0,-g,g),0*h]
    Lm=np.repeat(L[None],len(h),0)
    if arm:
        q=(W[i]*(J[i]==9+9*s)).sum(1);e=(W[i]*(J[i]==10+9*s)).sum(1);a=np.where(q+e>.004,e/np.maximum(q+e,.3)*TW[s],0);x_=FA*([-1,1,1] if s else 1);R=rot(x_,a);Lm[:,:,:3]=np.einsum('ij,vjk->vik',L[:,:3],R);Lm[:,:,3]=np.einsum('ij,vj->vi',L[:,:3],c-np.einsum('vij,j->vi',R,c))+L[:,3]
    e=E0+(E1-E0)*ss(ew[0],ew[1],r0);k=ss(-1,1,h/e)[:,None,None];return w,o,Lm+(A[None]-Lm)*k
PRS={'now':cur,'gen=now':gen,'W wide':partial(gen,W0=(-.02,.03)),'W early':partial(gen,W0=(-.02,.012)),'W late':partial(gen,W0=(.0,.03)),'E thin early':partial(gen,ew=(0,.015)),'E .012':partial(gen,E1=.012),'E .003':partial(gen,E1=.003),'tan1':partial(gen,tan=1.),'tan1.5':partial(gen,tan=1.5),'tan2.5':partial(gen,tan=2.5),'nolim':partial(gen,noLim=1),'p2':partial(gen,p=2.),'p5':partial(gen,p=5.)}
def one(a):
    k,m,t=a;P=PRS[k];o,i,q,n,fl=bad(mats(K,frames(m),t),P,ret=True);return k,m,seen(o,q,'arm',1)[0]
if __name__=='__main__':
    jobs=[(k,m,t) for k in PRS for m,t in MS];res={}
    with ProcessPoolExecutor(6) as ex:
        for k,m,v in ex.map(one,jobs,chunksize=2):res[k,m]=v
    print('%-14s'%'',*['%8s'%m for m,_ in MS])
    for k in PRS:print('%-14s'%k,*['%8.1f'%res[k,m] for m,_ in MS],' mean %.1f'%np.mean([res[k,m] for m,_ in MS]))
