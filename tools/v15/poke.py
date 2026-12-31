# area of normally hidden tissue that shows, cm2, worst view: python v13/poke.py [walkerdir|-] move...
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
from concurrent.futures import ProcessPoolExecutor
D=RD if len(sys.argv)<2 or sys.argv[1]=='-' else sys.argv[1]
K,buf,P,ID,J,W,N,T,cn=load(D);nm=[x[0] if x else '' for x in K['names']];c=np.load('v13/cover.npz');hid=c['e']<.012;TH=hid[T].all(1);TI=ID[T[:,0]];TR=c['reg'][TI]==0
import os
BI=float(os.environ.get('BI','0'));ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));bias=BI*np.load(os.environ.get('TK','v13/tuck.npz'))['h']
arm=lambda m:MV.index(m)>=12
def run(m):
    F=frames(m);tot={}
    for t in np.arange(8)/8:
        X=kp.posed(mats(K,F,t),P,J,W,arm(m))
        for a in np.arange(12)*np.pi/6:
            for el in(.05,.6):
                d=[np.sin(a)*np.cos(el),np.sin(el),np.cos(a)*np.cos(el)];q,Z,O=view(X-bias[:,None]*np.array(d)/np.linalg.norm(d),T,d,2.5);o=O[O>=0];o=o[TH[o]&TR[o]];n=np.bincount(TI[o],minlength=len(nm))*.0625
                for i in np.where(n>.4)[0]:
                    if n[i]>tot.get(i,(0,))[0]:tot[i]=(n[i],t,round(a,2),el)
    return m,tot
if __name__=='__main__':
    ms=sys.argv[2:] or MV
    with ProcessPoolExecutor(6) as ex:
        for m,t in ex.map(run,ms):
            r=sorted(t.items(),key=lambda x:-x[1][0]);print(m,'sum %.0f'%sum(v[0] for v in t.values()),'|',', '.join('%s %.0f@%.2f/%.1f'%(re.sub(r'(muscle|part of|head of) ?','',nm[i]) if i<len(nm) else i,v[0],v[1],v[2]) for i,v in r[:9]),flush=True)
