import sys,json,numpy as np;sys.path.insert(0,'v28');from align import *
z=np.load('m.npz');V=z['V'].astype(float);M=json.load(open('m.json'))
B=[m for m in M if m.get('tissue')=='bone' and m.get('fma') in names]
def data(sel):
    P=[];Q=[];nm=[]
    for m in B:
        if not sel(m):continue
        v,_=obj(m['fma']);o=V[m['v0']:m['v1']];P.append(v.mean(0));Q.append(o.mean(0));nm.append(m['name'])
    return np.array(P),np.array(Q),nm
def fit(P,Q):
    X=np.c_[P,np.ones(len(P))];S,*_=np.linalg.lstsq(X,Q,rcond=None);return S[:3].T,S[3]
trunk=lambda m:any(k in m['name'].lower() for k in('rib','vertebra','sacrum','hip bone','scapula','clavicle','humerus','sternum','manubrium','coccyx','femur'))
for tag,sel in(('all',lambda m:True),('left+mid',lambda m:m['side']!='right'),('trunk',trunk),('trunk left+mid',lambda m:trunk(m) and m['side']!='right')):
    P,Q,nm=data(sel);A,t=fit(P,Q);r=np.linalg.norm(P@A.T+t-Q,axis=1)*1e3
    print('%-15s n %3d  residual mm median %.1f 90%% %.1f max %.1f'%(tag,len(P),np.median(r),np.percentile(r,90),r.max()),'| scale',np.round(np.linalg.svd(A)[1]*1e3,3),'| worst',[(nm[i],round(float(r[i]))) for i in np.argsort(-r)[:4]])
    if tag=='trunk left+mid':np.savez('v28/align.npz',A=A,t=t);print(np.round(A*1e3,4),np.round(t,4))
