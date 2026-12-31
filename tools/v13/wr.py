# twist of the hand against the radius, and of the radius against the ulna/humerus, every movement
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as R
W=sys.argv[1]+'/';bn=json.load(open(W+'walk.json'))['bones'];ix=bn.index
def tw(q,ax):   # twist part about ax, degrees, and the rest
    v=q.as_quat();t=v[:,:3]@ax;tw=2*np.degrees(np.arctan2(t,v[:,3]));tw=(tw+180)%360-180;return tw,np.degrees(2*np.arccos(np.clip(np.hypot(t,v[:,3]),0,1)))
for m in sys.argv[2:]:
    try:F=json.load(open(W+m+'.json'));F=F.get('frames',F)
    except Exception as e:print(m,e);continue
    g=lambda b:R.from_quat(np.array([x[:4] for x in F[ix(b)]]));out=[]
    for S in 'LR':
        for a,b in(('rad','hand'),('ulna','rad')):
            t,r=tw(g(a+S).inv()*g(b+S),np.array([0,1.,0]));out.append('%s%s twist %d..%d bend %d..%d'%(b,S,t.min(),t.max(),r.min(),r.max()))
    print('%-9s'%m,' | '.join(out))
