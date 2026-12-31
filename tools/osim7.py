import numpy as np,sys,osim3 as z
R=np.load('result.npz');J={}
for name in('raj','g2392'):
    t=np.load(name+'_dyn.npz')['tau'];J[name]=dict(knee=abs(t[:,3]),hip=np.maximum(-t[:,0],0),ankle=np.maximum(-t[:,4],0))
print('two models agree',{k:round(float(np.corrcoef(J['raj'][k],J['g2392'][k])[0,1]),3) for k in J['raj']},{k:(J['raj'][k].max().round(),J['g2392'][k].max().round()) for k in J['raj']})
pair=dict(rf='knee',vl='knee',vm='knee',bf='hip',st='hip',gx='hip',gm='hip',gas='ankle',sol='ankle')
for g,j in pair.items():
    c=np.array(z.E[g]['squat']['c']);d=R['depth'];print(g,j,[round(float(np.corrcoef(J[m][j],c)[0,1]),2) for m in J],'depth',round(float(np.corrcoef(d,c)[0,1]),2),'err torque %.2f depth %.2f'%(abs(J['raj'][j]/J['raj'][j].max()-c).mean(),abs(d-c).mean()))
