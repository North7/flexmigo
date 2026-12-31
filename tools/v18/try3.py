import sys;sys.path.insert(0,'v18');import try_ as T_;from try_ import *
g=lambda **k:partial(gen,**k)
T_.PRS.clear();T_.PRS.update({'base':g(E1=.001,ew=(0,.015),p=2.),'W-.004,.055':g(E1=.001,ew=(0,.015),p=2.,W0=(-.004,.055)),'W-.004,.07':g(E1=.001,ew=(0,.015),p=2.,W0=(-.004,.07)),'W-.015,.055':g(E1=.001,ew=(0,.015),p=2.,W0=(-.015,.055)),'p1.6':g(E1=.001,ew=(0,.015),p=1.6),'p1.3':g(E1=.001,ew=(0,.015),p=1.3),'p1.6 W.055':g(E1=.001,ew=(0,.015),p=1.6,W0=(-.004,.055)),'E.0003':g(E1=.0003,ew=(0,.015),p=2.),'ew.03':g(E1=.001,ew=(0,.03),p=2.),'ew.02 E0.018':g(E1=.001,E0=.018,ew=(0,.02),p=2.),'nolim':g(E1=.001,ew=(0,.015),p=2.,noLim=1)})
if __name__=='__main__':
    jobs=[(k,m,t) for k in T_.PRS for m,t in MS];res={}
    with ProcessPoolExecutor(6) as ex:
        for k,m,v in ex.map(one,jobs,chunksize=2):res[k,m]=v
    print('%-14s'%'',*['%8s'%m for m,_ in MS])
    for k in T_.PRS:print('%-14s'%k,*['%8.1f'%res[k,m] for m,_ in MS],' mean %.1f'%np.mean([res[k,m] for m,_ in MS]))
