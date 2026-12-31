# why.py move frame rowname [axis] : what pulls on this joint
import sys,numpy as np,io,contextlib;sys.path[:0]=['v16']
with contextlib.redirect_stdout(io.StringIO()):import mech as m
z=np.load('v16/out/%s.npz'%sys.argv[1]);k=int(sys.argv[2])
for i,r in enumerate(z['rows']):
    if r in sys.argv[3:]:
        t=z['arm'][k,i]*(z['cap'][k]*z['A'][k]+z['pas'][k]);o=np.argsort(-abs(t))[:9];print(r,'need %.0f slack %.0f'%(z['need'][k,i],z['slack'][k,i]),[(m.ST[q]['name'][:18],round(z['arm'][k,i,q]*100,1),round(float(t[q])),round(float(z['A'][k,q]),2)) for q in o])
