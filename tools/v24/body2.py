# carries a body shape's skin displacement to everything the page draws (skin, anatomical layers, shell, joint centres) and measures how well they still fit.
# python v24/body2.py <name>   (after body1.py)   -> walker/_var_<name>.bin for a look in the page
import sys,json,numpy as np;sys.path[:0]=['.','v13','v11','v23']
from scipy.spatial import cKDTree
import hand5
from lib import rd,RD,mo
NAME=sys.argv[1];z=np.load('v24/%s_full.npz'%NAME);P,PA,Q=z['P'],z['PA'],z['Q']
D=PA-P;T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
# what lies under the skin may follow another skin than the one that is drawn: for a woman, the same body with the smallest breasts, since a breast is fat on top of the chest muscle and must not pull the muscle out with it
DSKIN=D
if len(sys.argv)>2:D=np.load('v24/%s_full.npz'%sys.argv[2])['PA']-P;print('layers under the skin follow',sys.argv[2],'; it differs from the drawn skin by up to %.1f mm'%(np.linalg.norm(D-DSKIN,axis=1).max()*1e3))
def nrm(V,F):
    a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);n=np.zeros_like(V)
    for i in range(3):np.add.at(n,F[:,i],a)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
N0,N1=nrm(P,T),nrm(PA,T);tree=cKDTree(P)
# body parts, so that an arm never borrows the trunk's displacement (they hang side by side) nor one leg the other's
BN=json.load(open(RD+'walk.json'))['bones'];PART={}
for i,n in enumerate(BN):PART[i]=0 if n in('pelvis','thorax','head') or n.startswith(('clav','scap')) else (1 if n in('humL','ulnaL','radL','handL') else 2 if n in('humR','ulnaR','radR','handR') else 3 if n.endswith('L') else 4)
W21=np.load('v8/mhfull.npz')['W'][:,:21];PW=np.zeros((len(P),5))
for i in range(21):PW[:,PART[i]]+=W21[:,i]
TR=[];
for k in range(5):
    m=np.where(PW[:,k]>.5)[0];TR.append((cKDTree(P[m]),m))
def partw(J,Wt):
    o=np.zeros((len(J),5))
    for c in range(J.shape[1]):np.add.at(o,(np.arange(len(J)),np.vectorize(PART.get)(J[:,c])),Wt[:,c])
    return o/np.maximum(o.sum(1,keepdims=True),1e-9)
def inside(X,d_,i_,D=None):
    D=globals()['D'] if D is None else D
    # displacement for points off the surface: a wide, soft average of the skin's own displacement; wider the deeper the point lies
    sg=np.maximum(d_[:,:1]*1.0,.012);w=np.exp(-.5*(d_/sg)**2);w/=w.sum(1,keepdims=True);return np.einsum('vk,vkc->vc',w,D[i_])
def carry(X,pw=None,D=None):
    if pw is None:d_,i_=tree.query(X,k=48,workers=1);return X+inside(X,d_,i_,D),d_[:,0],i_[:,0]
    o=np.zeros_like(X)
    for k,(tr,m) in enumerate(TR):
        q=np.where(pw[:,k]>.01)[0]
        if len(q):d_,i_=tr.query(X[q],k=48,workers=1);o[q]+=pw[q,k:k+1]*inside(X[q],d_,m[i_],D)
    return X+o,None,None
def depth(X,S,NS,tr=None):
    tr=tr or cKDTree(S);d_,i_=tr.query(X,workers=1);return ((X-S[i_])*NS[i_]).sum(1)      # < 0 under the skin
_b=open(RD+'skin.bin','rb').read();_L={"count":66125,"p":[0,290849,8]}
_L.update(j=[501424,43712,4],w=[545136,92619,4]);SK=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;SKW=partw(rd(_b,_L,'j').astype(int),rd(_b,_L,'w')/255.)
out={}
SK1,ds,_=carry(SK,SKW,DSKIN);out['skin']=SK1
t1=cKDTree(PA)
print('skin of the page: %d points, moved mean %.1f mm; off the new full skin by mean %.2f mm, worst %.1f mm (body below the neck)'%(len(SK),np.linalg.norm(SK1-SK,axis=1).mean()*1e3,*(lambda e:(e.mean()*1e3,e.max()*1e3))(t1.query(SK1[SK[:,1]<1.45])[0])))
res=[]
_bb=open(RD+'body.bin','rb').read();KK=json.load(open(RD+'walk.json'))
for l,L in zip(hand5.LAY,KK['layers']):l['pw']=partw(rd(_bb,L,'j').astype(int),rd(_bb,L,'w')/255.)
_sb=open(RD+'shell.bin','rb').read();SHPW=partw(rd(_sb,hand5.SL,'j').astype(int),rd(_sb,hand5.SL,'w')/255.)
for li,l in enumerate(hand5.LAY+[dict(V=hand5.SHV,k=None,pw=SHPW)]):
    X=l['V'];X1,_,_=carry(X,l['pw']);out['L%d'%li]=X1;m=X[:,1]<1.45
    d0=depth(X[m],P,N0,tree);d1=depth(X1[m],PA,N1,t1)
    res.append((li,len(X),(d0>.001).mean()*100,(d1>.001).mean()*100,np.abs(d1-d0).mean()*1e3,np.quantile(np.abs(d1-d0),.99)*1e3))
    print('layer %d: %6d points | sticking out of the skin by over 1 mm: before %.2f%%, after %.2f%% | depth under the skin changed by mean %.2f mm, 99%% under %.1f mm'%res[-1])
K=json.load(open(RD+'walk.json'));C0=np.array(K['c0']).reshape(-1,3);C1=z['C1']
print('joint centres moved (mm):',{b:int(round(np.linalg.norm(c1-c0)*1e3)) for b,c0,c1 in zip(K['bones'],C0,C1)})
seg=lambda a,b,C:np.linalg.norm(C[K['bones'].index(a)]-C[K['bones'].index(b)])
for a,b,n in(('thighL','shankL','thigh'),('shankL','footL','shank'),('humL','ulnaL','upper arm'),('ulnaL','handL','forearm'),('pelvis','thorax','pelvis to chest')):print('  %s: %.3f -> %.3f m (x%.3f)'%(n,seg(a,b,C0),seg(a,b,C1),seg(a,b,C1)/seg(a,b,C0)))
blob=b''.join(np.round(out[k]*1e4).astype('<i2').tobytes() for k in('skin','L0','L1','L2','L3'));open(RD+'_var_%s.bin'%NAME,'wb').write(blob)
json.dump(dict(n=[len(out[k]) for k in('skin','L0','L1','L2','L3')],c1=np.round(C1,5).tolist(),height=float(PA[:,1].max())),open(RD+'_var_%s.json'%NAME,'w'));print('wrote',len(blob),'bytes; height %.3f m'%PA[:,1].max())
