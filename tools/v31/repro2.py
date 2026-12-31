import sys,json,contextlib,io,numpy as np;sys.path[:0]=['v22','v21','v14','v11','.']
W='$WORK/work/v31/ref/'
import importlib
for a in sys.argv[1:]:
    mod,m=a.split(':')
    try:
        with contextlib.redirect_stdout(io.StringIO()):G=importlib.import_module(mod);d,_=getattr(G,m)()
        A=np.array(json.load(open('$FLEXMIGO/walker/%s.json'%m))['frames']);b=np.array(d['frames']);n=min(len(A),len(b));e=np.linalg.norm(A[:n,:,4:]-b[:n,:,4:],axis=2);k=np.unravel_index(e.argmax(),e.shape);print('%-11s bones %d/%d most %.1f mm at bone %d frame %d'%(m,len(A),len(b),1e3*e.max(),k[0],k[1]),flush=True)
    except Exception as x:print(m,'ERR',repr(x)[:120],flush=True)
