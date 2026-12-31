# do the generators, run with their defaults, give the frames that are on the page?  python v31/repro.py
import sys,json,contextlib,io,numpy as np;sys.path[:0]=['v22','v21','v14','v11','.']
with contextlib.redirect_stdout(io.StringIO()):import up22 as G
W='$FLEXMIGO/walker/'
for m in sys.argv[1:]:
    try:
        with contextlib.redirect_stdout(io.StringIO()):d,_=getattr(G,m)()
        a=np.array(json.load(open(W+m+'.json'))['frames']);b=np.array(d['frames']);e=np.linalg.norm(a[:,:,4:]-b[:,:,4:],axis=2);k=np.unravel_index(e.argmax(),e.shape);print('%-11s most %.1f mm at %s frame %d'%(m,1e3*e.max(),G.BN[k[0]],k[1]),flush=True)
    except Exception as x:print(m,'ERR',repr(x)[:120],flush=True)
