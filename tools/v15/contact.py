# how deep flesh and skin sink into mats, benches, pads and the floor. python v15/contact.py  -> every movement, worst depth in mm
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
from concurrent.futures import ProcessPoolExecutor
K,buf,P,ID,J,W,N,T,cn=load();nm=[x[0] if x else '' for x in K['names']]
BX=dict(crunch=(-.33,.33,-1.42,.36),situp=(-.33,.33,-1.42,.36),plank=(-.33,.33,-.16,1.78),sideplank=(-.98,.98,-.24,.44),twist=(-.33,.33,-1.02,.40),birddog=(-.33,.33,-.80,.92),deadbug=(-.33,.33,-1.20,.66),climber=(-.33,.33,-.16,1.62),abwheel=(-.33,.33,-.66,.36))
FL=dict(bench=(-.15,.15,-.80,.28,.4475),dbbench=(-.15,.15,-.78,.28,.4475),fly=(-.15,.15,-.80,.28,.4475),dbrow=(-.265,.035,-.27,.86,.4195))
def run(m):
    F=frames(m);w=[]
    for t in np.arange(8)/8:
        X=kp.posed(mats(K,F,t),P,J,W,MV.index(m)>=12);y=X[:,1];top=np.zeros(len(X))
        if m in BX:a=BX[m];top[(X[:,0]>a[0])&(X[:,0]<a[1])&(X[:,2]>a[2])&(X[:,2]<a[3])]=.012
        d=top-y;
        if m in FL:a=FL[m];q=(X[:,0]>a[0])&(X[:,0]<a[1])&(X[:,2]>a[2])&(X[:,2]<a[3])&(y>a[4]-.085);d[q]=a[4]-y[q]
        s=d>.004
        for i in set(ID[s]):
            k=s&(ID==i);w.append((round(d[k].max()*1000),nm[i] if i<len(nm) else str(i),float(t),int(k.sum())))
    b={}
    for x in w:
        if x[0]>b.get(x[1],(0,))[0]:b[x[1]]=x
    return m,sorted(b.values(),reverse=True)
if __name__=='__main__':
    with ProcessPoolExecutor(6) as e:
        for m,b in e.map(run,MV):print(m,'max',b[0][0] if b else 0,'|',', '.join(f'{x[1][:26]} {x[0]}@{x[2]:.2f}' for x in b[:7]))
