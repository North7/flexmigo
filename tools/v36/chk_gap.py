# bar against what is fixed to the bones, all through: chk_gap.py ; hands left out. gap = from the bar's surface
import numpy as np,os
nm={0:'骨盆',1:'胸',2:'頭',3:'大腿',12:'大腿',4:'小腿',13:'小腿',8:'上臂',17:'上臂',9:'前臂',18:'前臂',10:'前臂',19:'前臂',21:'鎖骨',23:'鎖骨',22:'肩胛',24:'肩胛'}
import sys
for mv in sys.argv[1:] or 'bsquat frontsquat goodmorning ohp deadlift sumo uprow'.split():
    for P,t in(('../ppf','him'),('../ppfF','her')):
        o=P+'/dl/root/out/'
        if not os.path.exists(o+mv+'_drive.npz') or not os.path.exists(o+mv+'_bar.npz'):print(mv,t,'no file');continue
        z=np.load(P+'/b/solid.npz');bb,W=z['bb'],z['WX'];d=np.load(o+mv+'_drive.npz');b=np.load(o+mv+'_bar.npz')['Y'];ip=d['ip'];k=W[ip][:,[11,20]].sum(1)<.3;best=(9,)
        for i in range(1,len(b)):
            Y=d['Y'][i][k];x=b[i];ax=np.array([x[:,1].mean(),x[:,2].mean()]);r=np.hypot(Y[:,1]-ax[0],Y[:,2]-ax[1])-.014;r[abs(Y[:,0])>abs(x[:,0]).max()]=9;j=r.argmin()
            if r[j]<best[0]:best=(r[j],i,bb[ip][k][j],(r<.012).sum())
        print('%-12s %s gap %.1f mm at key %d (%s), points under 12 mm: %d'%(mv,t,best[0]*1e3,best[1],nm.get(int(best[2]),best[2]),best[3]))
