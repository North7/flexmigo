import numpy as np,sys,osim3 as z
for name in('raj','g2392'):
    D0=dict(np.load(name+'_dyn.npz'))
    def var(rows=None,cop=0):
        D=dict(D0);D['tau']=D0['tau'].copy();D['tau'][:,4]-=cop*D0['F'][:,1]/2
        if cop:D['tau'][:,3]-=0
        if rows is not None:D['tau']=D['tau'][:,rows];D['arm']=D0['arm'][:,rows]
        return D
    print('=====',name)
    for lab,D in(('all',var()),('no hip rotation',var([0,1,3,4])),('flexion only',var([0,3,4]))):
        A,_=z.solve(D);R,e=z.score(z.curves(D,A,name),False);print('%-16s err %.3f'%(lab,e),{g:(round(float(v[0]),2),round(float(v[2]))) for g,v in R.items()})
