import sys;sys.path.insert(0,'v18');import try_ as T_;from try_ import *
g=lambda **k:partial(gen,**k);MK=(('squat',.5),('bsquat',.5),('legcurl',.5),('situp',.0),('lunge',.5),('press',0),('hipadd',0),('climber',.2))
Q={'now':g(E1=.0105),'elbow way':g(E1=.001,ew=(0,.015),p=2.,W0=(-.004,.055)),'E.001 p3':g(E1=.001,ew=(0,.02)),'p2 W.04':g(E1=.001,ew=(0,.015),p=2.),'p2 W.07':g(E1=.001,ew=(0,.02),p=2.,W0=(-.004,.07)),'E.004 p2 W.055':g(E1=.004,ew=(0,.02),p=2.,W0=(-.004,.055))}
def one(a):
    k,m,t=a;o,i,q,n,fl=bad(mats(K,frames(m),t),Q[k],'leg',ret=True);return k,m,seen(o,q,'leg',1)[0],np.degrees(i[0][0])
if __name__=='__main__':
    res={};be={}
    with ProcessPoolExecutor(6) as ex:
        for k,m,v,b in ex.map(one,[(k,m,t) for k in Q for m,t in MK]):res[k,m]=v;be[m]=b
    print(' '*14,*['%8s'%m for m,_ in MK]);print('bend'+' '*10,*['%8.0f'%be[m] for m,_ in MK])
    for k in Q:print('%-14s'%k,*['%8.1f'%res[k,m] for m,_ in MK])
