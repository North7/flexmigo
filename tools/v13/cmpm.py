import sys;sys.path[:0]=['v13'];from lib import *
K=json.load(open('v11/web/walk.json'));bn=K['bones']
for n in('rdl','thrust'):
    for D in('mov/','v13/mov/'):
        F=json.load(open(D+n+'.json'))['frames'];q=np.array([[x[:4] for x in b] for b in F]);p=np.array([[x[4:7] for x in b] for b in F]);s=np.linalg.norm(np.diff(np.concatenate([p,p[:,:1]],1),axis=1),axis=2)*1e3
        a=lambda i,j:np.degrees(2*np.arccos(np.clip(np.abs((q[bn.index(i)]*q[bn.index(j)]).sum(1)),0,1)));j=np.unravel_index(s.argmax(),s.shape);d2=np.linalg.norm(np.diff(p,2,axis=1),axis=2).max(1)*1e3
        print(n,D,'step %.1f %s'%(s.max(),bn[j[0]]),'jerkiest mm',round(d2.max(),2),bn[d2.argmax()],'wrist %.0f-%.0f elbow %.0f-%.0f'%(a('radL','handL').min(),a('radL','handL').max(),a('humL','ulnaL').min(),a('humL','ulnaL').max()))
