import json;from fsq import *
p=sys.argv[1];d=json.load(open(p));F=np.array(d['frames']);bar=np.array(d['bar']);R0=Ro.from_quat
for k in(0,30,58):
    R=np.array([R0(F[i,k,:4]).as_matrix() for i in range(len(BNK))]);P=F[:,k,4:].copy();H=her(R,P)
    db=np.zeros(3)
    for h,g in((11,V3(.26,.812,.0805)),(20,V3(-.26,.812,.0805))):db+=.5*(R[h]@((g-C0[h])*(SF[h]-1))+H[h]-P[h])
    for nm,X,C_,Q,b in(('him',XM,C0,P,bar[k]),('her',XF,C1,H,bar[k]+db[1:])):
        q=skinp(R,Q,X,C_,UP);r=np.hypot(q[:,1]-b[0],q[:,2]-b[1]);i=np.argsort(r)[:4000:900];print(k,nm,'bar surface to skin mm %.1f'%((r.min()-.0145)*1e3),'at x',q[i,0].round(2),'bar moves for her' if nm=='her' else '',(db*1e3).round().tolist() if nm=='her' else '')
