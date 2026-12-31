import numpy as np,osim3 as z
def ok(R):return [g for g,v in R.items() if v[0]>=.8 and v[1]<=.1 and v[4]],[g for g,v in R.items() if v[0]>=.8 and v[1]<=.1 and v[4] is None]
for name in('raj','g2392'):
    D=np.load(name+'_dyn.npz')
    for lab,kw in(('base',{}),('cubic',dict(p=3)),('no passive',dict(passive=False)),('out',dict(side=.05)),('in',dict(side=-.05))):
        A,_=z.solve(D,**kw);R,e=z.score(z.curves(D,A,name),False);print(name,lab,'%.3f'%e,ok(R))
    o=np.load('off_'+name+'.npz');R,e=z.score({g:o[g] for g in o.files},False);print(name,'official','%.3f'%e,ok(R))
