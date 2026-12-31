import numpy as np,sys,osim3 as z
P=np.arange(59)/60+.1
for name in('raj','g2392'):
    f='off/%s_StaticOptimization_activation.sto'%name;L=open(f).read().split('endheader\n')[1].split('\n');h=L[0].split('\t');V=np.array([[float(x) for x in l.split()] for l in L[1:] if l.strip()])
    D=np.load(name+'_dyn.npz');t=np.arange(60)*.06+.36;tt=V[:,0];A=np.array([np.interp((np.where(t>3.9,3.9,t)),tt,V[:,h.index(str(m))]) for m in D['mus']]).T
    o=z.curves(D,A,name);print('===== official',name);R,e=z.score(o);print('mean error %.3f'%e);mine=np.load('result.npz')
    print('corr / peak gap with my solver',{g:(round(float(np.corrcoef(o[g],mine[name+'_'+g])[0,1]),2),round(float(o[g].max()-mine[name+'_'+g].max())*100)) for g in o});np.savez('off_'+name+'.npz',**o)
    print('help',{q:round(float(abs(V[:,h.index(q)]).max()*10),1) for q in h if q.startswith('res_') and q.endswith('_r') and 'arm' not in q and 'elbow' not in q and 'pro' not in q})
