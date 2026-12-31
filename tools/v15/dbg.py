import sys;sys.argv=['x'];sys.path.insert(0,'v15')
import mech as m,json,numpy as np
Q=m.full(json.load(open('v15/before/squat.json'))['frames']);M=m.mats(Q[:,60])
for g,b in(('da','humL'),('dm','humL'),('ers','thorax'),('obl','thorax')):
    p=Q[m.ix[b],60,4:7]
    N=[m.length(m.turn(M,b,p,np.array([1.,0,0]),h)) for h in(2e-3,-2e-3)];ar=-(N[0]-N[1])/4e-3;P=m.path(M)
    for i,r in enumerate(m.ST):
        if r['side']=='L' and r['g']==g:
            k=[(m.BN[h[:,3].argmax()][:4],*[float(v) for v in (q-p).round(3)]) for h,q in zip(r['H'],P[i])];print(r['name'],r['c'],'arm',ar[i].round(3),'F',round(r['F']),k if g!='obl' else (k[0],k[-1]))
