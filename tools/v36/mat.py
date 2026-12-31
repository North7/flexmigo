# what each point of the solid is: bone (and which), muscle, fat. -> b/solid.npz
import sys;sys.path[:0]=['v11'];import numpy as np,json,re;from kp import posed;from scipy.spatial import cKDTree
P=sys.argv[1];q=np.load(P+'/dl/root/out/tet.npz');X,S,T=q['X'],q['S'],q['T'];b0=np.load(P+'/b/body0.npz');V0,F,M0=b0['V'],b0['F'],b0['M0']
z=np.load('v11/body.npz');V,J,W=z['V'].astype(float),z['J'].astype(int),z['W'].astype(float)
d,i=cKDTree(V0).query(X,k=12);w=1/(d+.004)**2;w/=w.sum(1,keepdims=True);WX=np.zeros((len(X),25))
for k in range(12):
    for r in range(4):np.add.at(WX,(np.arange(len(X)),J[i[:,k],r]),w[:,k]*W[i[:,k],r])
B=np.einsum('nb,bij->nij',WX,M0);R=np.linalg.solve(B[:,:,:3],(X-B[:,:,3])[:,:,None])[:,:,0]   # back to the pose the anatomy is drawn in
src=open('v35/vol.py').read();s=src.index("a=np.concatenate");e=src.index("lo=V.min(0)");ns=dict(np=np,json=json,re=re,cKDTree=cKDTree);exec(src[s:e],ns);bp,bn,bj,mp,mn=[ns[k] for k in('bp','bn','bj','mp','mn')]
db,ib=cKDTree(bp).query(R,k=3);inb=((R[:,None]-bp[ib])*bn[ib]).sum(2).mean(1)<0;bone=(db[:,0]<.004)|(inb&(db[:,0]<.03));dm,im=cKDTree(mp).query(R,k=3);inm=((R[:,None]-mp[im])*mn[im]).sum(2).mean(1)<0;mus=~bone&((dm[:,0]<.004)|(inm&(dm[:,0]<.03)))
bb=bj[ib[:,0]];sf=np.zeros(len(X),bool);sf[np.unique(S)]=1;kind=np.where(bone,2,np.where(mus,1,0));near=np.abs(R[:,1]-1.35)<.12
print('points',len(X),'bone',(kind==2).sum(),'muscle',(kind==1).sum(),'fat',(kind==0).sum(),'bone on the surface',(bone&sf).sum());print('by bone',np.bincount(bb[bone],minlength=25).tolist())
np.savez(P+'/b/solid.npz',X=X,S=S,T=T,WX=WX,R=R,kind=kind,bb=bb,sf=sf,db=db[:,0])
