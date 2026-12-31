import numpy as np,sys
name=sys.argv[1];Z=[np.load(name+'_dyn%d.npz'%j) for j in range(4)];o=np.argsort(np.concatenate([z['ks'] for z in Z]))
v={k:np.concatenate([z[k] for z in Z])[o] for k in('tau','cap','pas','arm','cop','F','fl','resid')+(('shift',) if name=='raj' else())}
if name=='raj':np.save('arm.npy',v['shift']);print('arm shift kg m',v['shift'][::10].round(2))
np.savez(name+'_dyn.npz',mus=Z[0]['mus'],fmax=Z[0]['fmax'],leg=Z[0]['leg'],**v)
print(name,'BW',Z[0]['bw'].round(),'Fy',v['F'][:,1].min().round(),v['F'][:,1].max().round(),'cop ahead of ankle cm',(v['cop'][::6]*100).round(1),'resid',abs(v['resid']).max().round(1))
for i,n in enumerate(Z[0]['leg']):print('%-16s Nm/kg'%n,(v['tau'][::6,i]/75).round(2))
b=v['arm'];print('passive max N',dict(zip(Z[0]['mus'],v['pas'].max(0).round())))
