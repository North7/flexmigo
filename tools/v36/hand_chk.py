# hand_chk.py <P> <tag> : does the hand hold the bar, and is it still a hand
import sys;sys.path[:0]=['v23','v11'];import numpy as np,hand3 as H;from scipy.spatial import cKDTree;P,tag=sys.argv[1:3];O=P+'/dl/root/out/';z=np.load(O+'hand.npz');g=np.load(P+'/b/hand_geo.npz')
for s in(0,1):
    Y=np.load(O+'%s_hand%d.npy'%(tag,s)).astype(float);n=len(g['V%d'%s]);T=z['T%d'%s];X=z['X%d'%s];v=lambda Y:np.linalg.det(np.stack([Y[T[:,k]]-Y[T[:,0]] for k in(1,2,3)],2))/6*1e6;y=Y[-1];ax,c=g['ax%d'%s],g['c%d'%s];p=y[:n]-c;d=np.linalg.norm(np.cross(p,ax),axis=1)-.014;u=p@ax;fi=z['fi%d'%s][:n];m=abs(u)<.085
    print('hand',s,'frames',len(Y),'volume cm3 %.0f -> %.0f'%(v(X).sum(),v(y).sum()),'inside out',(v(y)<0).sum(),'of',len(T),'| skin points in the bar',(d[m]<0).sum(),'closest %.2f mm'%(d[m].min()*1e3))
    e=np.cross(ax,[0,0,1.]);e/=np.linalg.norm(e);w=np.cross(ax,e);an=np.degrees(np.arctan2(p@w,p@e))%360;t=(d<.0015)&m
    print('   touching: %d points'%t.sum(),{('palm' if k<0 else 'thumb' if k==0 else 'finger%d'%(k+1)):int((t&(fi==k)).sum()) for k in range(-1,5)},'round the bar %d of 36 directions'%len(set((an[t]//10).astype(int))),'width mm %.0f'%(np.ptp(u[t])*1e3 if t.any() else 0))
