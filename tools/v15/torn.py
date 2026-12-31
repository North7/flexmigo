# torn sheets: cm2 where an inner muscle is drawn although the outer one lies right there (within 3 cm behind it). before / after, every movement
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
from concurrent.futures import ProcessPoolExecutor
K,buf,P,ID,J,W,N,T,cn=load();nm=[x[0].lower() if x else '' for x in K['names']];A,B=np.load('v13/tuck.npz')['h'],np.load('v15/tuck.npz')['h'];TI=ID[T[:,0]]
PA=[('trapezius','latissimus|thoracolumbar|rhomboid'),('latissimus','thoracolumbar|serratus posterior|iliocostalis|longissimus|serratus anterior'),('external oblique','internal oblique|transversus abd'),('gluteus maximus','gluteus medius|gluteus minimus|piriformis'),('pectoralis major','pectoralis minor')]
sel=lambda p:np.array([bool(re.search(p,x)) for x in nm]+[False]*60)
def run(m):
    F=frames(m);r=np.zeros((2,len(PA)))
    for t in(0,.25,.45,.75):
        X=kp.posed(mats(K,F,t),P,J,W,MV.index(m)>=12);R=[mats(K,F,t)[b][:,:3] for b in(0,1)]
        for i,(o,q) in enumerate(PA):
            f=R[0] if i in(2,3) else R[1];a0={0:np.pi,1:np.pi,2:0,3:np.pi,4:0}[i];To=np.ascontiguousarray(T[sel(o)[TI]]);Ti=np.ascontiguousarray(T[(sel(o)|sel(q))[TI]]);isq=sel(q)
            for da in(-.6,0,.6):
                d=f@np.array([np.sin(a0+da),0,np.cos(a0+da)])
                for k,h in enumerate((A,B)):
                    Y=X-(h*.045)[:,None]*d;lo=np.array([-1.5,-1.5,-3.]);_,Zo,Oo=view(Y,To,d,2.5,lo=lo);_,Z,O=view(Y,Ti,d,2.5,lo=lo);s=tuple(min(x,y) for x,y in zip(O.shape,Oo.shape));O=O[:s[0],:s[1]];Oo=Oo[:s[0],:s[1]];Z=Z[:s[0],:s[1]];Zo=Zo[:s[0],:s[1]]
                    r[k,i]=max(r[k,i],((O>=0)&isq[ID[Ti[O.clip(0),0]]]&(Oo>=0)&(Z-Zo<.03)).sum()*.0625)
    return m,r
if __name__=='__main__':
    S=0
    with ProcessPoolExecutor(6) as ex:
        for m,r in ex.map(run,sys.argv[1:] or MV):S=S+r;print(m,' | '.join('%.0f→%.0f'%(a,b) for a,b in r.T),flush=True)
    print('ALL',' | '.join('%s %.0f→%.0f'%(p[0],a,b) for p,(a,b) in zip(PA,S.T)))
