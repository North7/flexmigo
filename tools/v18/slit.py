import sys;sys.path.insert(0,'v18');from vis import *;from functools import partial;from concurrent.futures import ProcessPoolExecutor
MS=(('thrust',0),('dip',.45),('ohext',.05),('row',.5),('facepull',.45),('pushup',.45),('curl',.3),('ohp',0),('chinup',.5),('bench',.4))
def P_(arm,s,t,r0,h,H,d,f,c,i,A,L,TW,KK=260,cap=1.2,E1=.001,ew=.015,W1=.055,lo=1.,hi=1.25,W00=-.004,push=0.):
    T=np.tan(min(t,2.5)*.5);far=1-ss(.075,.165,H);w=ss(W00,W1,r0)*ss(.12,.60,t)*far
    x=np.maximum(r0,0)*min(T,cap);g=np.hypot(H,x);k=ss(.5,1.7,t);g=H+(g-H)*far
    r=r0+.0022*k*np.exp(-((g-x-.012)/.012)**2);lim=g/max(T,1e-3)+push;a=-np.logaddexp(-r*KK,-lim*KK)/KK;r=r+(a-r)*(T>=lo)*ss(lo,hi,T)
    o=c+(d-np.outer(r0,f)-np.c_[0*h,h,0*h])+np.outer(r,f)+np.c_[0*h,np.where(h<0,-g,g),0*h];Lm=np.repeat(L[None],len(h),0)
    q=(W[i]*(J[i]==9+9*s)).sum(1);e=(W[i]*(J[i]==10+9*s)).sum(1);a=np.where(q+e>.004,e/np.maximum(q+e,.3)*TW[s],0);x_=FA*([-1,1,1] if s else 1);R=rot(x_,a);Lm[:,:,:3]=np.einsum('ij,vjk->vik',L[:,:3],R);Lm[:,:,3]=np.einsum('ij,vj->vi',L[:,:3],c-np.einsum('vij,j->vi',R,c))+L[:,3]
    e=.024+(E1-.024)*ss(0,ew,r0);k=ss(-1,1,h/e)[:,None,None];return w,o,Lm+(A[None]-Lm)*k
def P_leg(arm,s,t,r0,h,H,d,f,c,i,A,L,TW,KK=260,cap=.95,E1=.0105,ew=.036,W1=.04,p=3.,push=0.,W00=-.004):
    T=np.tan(min(t,2.5)*.5);far=1-ss(.095,.205,H);w=ss(W00,W1,r0)*ss(.12,.60,t)*far;x=np.maximum(r0,0)*min(T,cap);g=(H**p+x**p)**(1/p);k=ss(.5,1.7,t);g=H+(g-H)*far
    r=r0+.0030*k*np.exp(-((g-x-.012)/.012)**2);lim=g/max(T,1e-3)+push;a=-np.logaddexp(-r*KK,-lim*KK)/KK;r=r+(a-r)*(T>=1)*ss(1,1.25,T)
    o=c+(d-np.outer(r0,f)-np.c_[0*h,h,0*h])+np.outer(r,f)+np.c_[0*h,np.where(h<0,-g,g),0*h];Lm=np.repeat(L[None],len(h),0);e=.024+(E1-.024)*ss(0,ew,r0);k=ss(-1,1,h/e)[:,None,None];return w,o,Lm+(A[None]-Lm)*k
g=lambda **k:partial(P_,**k);gl=lambda **k:partial(P_leg,**k)
QA={'page now':g(KK=420,push=.001),'online~':cur,'KK260':g(),'W.07':g(W1=.07),'W.045':g(W1=.045),'E.0003':g(E1=.0003),'E.002':g(E1=.002),'ew.008':g(ew=.008),'ew.025':g(ew=.025),'W-.01':g(W00=-.01),'W0':g(W00=.002),'cap1':g(cap=1.),'W-.01 ew.008':g(W00=-.01,ew=.008)}
QL={'page now':gl(),'as elbow':gl(E1=.001,ew=.015,p=2.,W1=.055),'E.001 p3':gl(E1=.001,ew=.02),'E.001 p2 W.07':gl(E1=.001,ew=.02,p=2.,W1=.07),'E.003 p2':gl(E1=.003,ew=.02,p=2.,W1=.055)}
ML=(('squat',.5),('bsquat',.5),('legcurl',.5),('situp',.0),('press',0),('hipadd',0),('climber',.2),('crunch',0),('row',0))
def one(a):
    part,k,m,t=a;M=mats(K,frames(m),t);P=(QA if part=='arm' else QL)[k];o,i,q,n,fl=bad(M,P,part,ret=True);tot,w,r=seen(o,q,part,1);return part,k,m,tot
if __name__=='__main__':
    res={}
    with ProcessPoolExecutor(6) as ex:
        for p,k,m,a in ex.map(one,[('arm',k,m,t) for k in QA for m,t in MS]+[('leg',k,m,t) for k in QL for m,t in ML],chunksize=3):res[p,k,m]=a
    for p,Q,X in(('arm',QA,MS),('leg',QL,ML)):
        print(p+' '*12,*['%8s'%m for m,_ in X])
        for k in Q:print('%-15s'%k,*['%8.1f'%res[p,k,m] for m,_ in X],' mean %.1f'%np.mean([res[p,k,m] for m,_ in X]))
