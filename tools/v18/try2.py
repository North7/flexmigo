import sys;sys.path.insert(0,'v18');import try_ as T_;from try_ import *
g=lambda **k:partial(gen,**k)
T_.PRS.clear();T_.PRS.update({'E.0015':g(E1=.0015),'E.0005':g(E1=.0005),'.0015 early':g(E1=.0015,ew=(0,.015)),'.0005 early':g(E1=.0005,ew=(0,.015)),'.0005 e.008':g(E1=.0005,ew=(-.004,.008)),
'.001 e p2':g(E1=.001,ew=(0,.015),p=2.),'.001 e t1':g(E1=.001,ew=(0,.015),tan=1.),'.001 e t1 p2':g(E1=.001,ew=(0,.015),tan=1.,p=2.),'.001 e t.9 p2':g(E1=.001,ew=(0,.015),tan=.9,p=2.),'.001 e t1.5 p2':g(E1=.001,ew=(0,.015),tan=1.5,p=2.),'.001 e W late':g(E1=.001,ew=(0,.015),W0=(0,.03)),'.001 e W wide':g(E1=.001,ew=(0,.015),W0=(-.02,.03)),'.001 e W tight':g(E1=.001,ew=(0,.012),W0=(-.004,.02))})
if __name__=='__main__':
    jobs=[(k,m,t) for k in T_.PRS for m,t in MS];res={}
    with ProcessPoolExecutor(6) as ex:
        for k,m,v in ex.map(one,jobs,chunksize=2):res[k,m]=v
    print('%-14s'%'',*['%8s'%m for m,_ in MS])
    for k in T_.PRS:print('%-14s'%k,*['%8.1f'%res[k,m] for m,_ in MS],' mean %.1f'%np.mean([res[k,m] for m,_ in MS]))
