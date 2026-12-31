# the body as a solid: cubes of 12 mm filling the skin, each one bone, muscle or fat by what lies there in the anatomical model. -> v35/vol.npz
import sys;sys.path[:0]=['v11'];import numpy as np,json,re;from scipy.spatial import cKDTree;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
H=float(sys.argv[1]) if len(sys.argv)>1 else .012
z=np.load('v11/body.npz');V,J,W,F=z['V'].astype(float),z['J'].astype(int),z['W'].astype(float),z['F'];n=len(V)
c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);SN=np.zeros_like(V);[np.add.at(SN,F[:,k],c) for k in range(3)];SN/=np.linalg.norm(SN,axis=1,keepdims=True)+1e-12
a=np.concatenate([np.fromfile('v35/lay%d.f4'%i,'<f4').reshape(-1,13) for i in range(3)]);names=json.load(open('v35/names.json'))[0]
BONE=re.compile(r'femur|tibia|fibula|humerus|radius|ulna|\brib\b|vertebra|sacrum|coccyx|hip bone|scapula|clavicle|sternum|patella|phalanx|metacarpal|metatarsal|calcaneus|talus|cuboid|cuneiform|navicular|scaphoid|lunate|triquetr|pisiform|trapezi(um|oid)|capitate|hamate|atlas|axis|skull|mandible|cranium|frontal|parietal|occipital|temporal|xiphoid|manubrium|sesamoid|disc|costal cart',re.I)
nb=np.array([bool(BONE.search(x[0])) and not re.search('muscle|tendon|ligament|flexor|extensor|brachio|tibialis|femoris|scapularis|ulnaris|radialis|occipito|temporo',x[0],re.I) for x in names]);id_=a[:,6].astype(int);isb=nb[np.minimum(id_,len(nb)-1)]&(id_<len(nb))
print('bones',nb.sum(),'left out of bones:',[x[0] for x,q in zip(names,nb) if not q][:0]);bp,bn,bj=a[isb,:3],a[isb,3:6],a[isb,9].astype(int);mq=~isb&(a[:,7]<2);mp,mn,mb=a[mq,:3],a[mq,3:6],a[mq,8]
lo=V.min(0)-H;hi=V.max(0)+H;S=np.ceil((hi-lo)/H).astype(int);g=np.stack(np.meshgrid(*[np.arange(s) for s in S],indexing='ij'),-1).reshape(-1,3);C=lo+(g+.5)*H
ts=cKDTree(V);d,i=ts.query(C,k=4);near=d[:,0]<.25;ins=((C[:,None]-V[i])*SN[i]).sum(2).mean(1)<.0   # inside, by the skin nearest to it
cor=np.array([[x,y,w] for x in(0,1) for y in(0,1) for w in(0,1)])
# a cube is kept when its middle or enough of its corners is inside, so the skin always has a cube to sit in
cc=(C[:,None]+(cor[None]-.5)*H);dd,ii=ts.query(cc.reshape(-1,3),k=1);ic=(((cc.reshape(-1,3)-V[ii])*SN[ii]).sum(1)<0).reshape(-1,8).sum(1);keep=ins|(ic>=1)
own=np.zeros(len(C),bool);gi=np.floor((V-lo)/H).astype(int);own[gi@np.array([S[1]*S[2],S[2],1])]=1;keep|=own
g,C=g[keep],C[keep];m=len(C);print('cubes',m,'of',H*1e3,'mm')
# whose flesh it is: weights of the skin round about, evened out
d,i=ts.query(C,k=12);w=1/(d+.004)**2;w/=w.sum(1,keepdims=True);WC=np.zeros((m,25));[np.add.at(WC,(np.arange(m),J[i[:,k],q]),w[:,k]*W[i[:,k],q]) for k in range(12) for q in range(4)]
key=lambda q:q@np.array([S[1]*S[2],S[2],1]);lut=-np.ones(S.prod(),int);lut[key(g)]=np.arange(m)
E=[]
for ax in range(3):
    q=g.copy();q[:,ax]+=1;ok=q[:,ax]<S[ax];r=np.full(m,-1);r[ok]=lut[key(q[ok])];k=np.where(r>=0)[0];E.append(np.c_[k,r[k],np.full(len(k),ax)])
E=np.concatenate(E);leg=lambda s:WC[:,3+s:8+s].sum(1);LL,LR=leg(0),leg(9);aL=WC[:,[8,9,10,11]].sum(1);aR=WC[:,[17,18,19,20]].sum(1)
diff=np.abs(WC[E[:,0]]-WC[E[:,1]]).sum(1)
cut=(np.minimum(LL[E[:,0]],LR[E[:,1]])>.35)|(np.minimum(LR[E[:,0]],LL[E[:,1]])>.35)
yy=C[E[:,0],1]
for q in(aL,aR):cut|=(np.abs(q[E[:,0]]-q[E[:,1]])>.55)&(yy<1.26)
cut|=diff>1.35
print('joins cut between parts that only touch',cut.sum());E=E[~cut]
# corners: shared only through faces that are joined
co=m*8;r,c_=[],[]
for ax in range(3):
    e=E[E[:,2]==ax];hi_=np.where(cor[:,ax]==1)[0];lo_=np.array([np.where((cor==cor[h]*(np.arange(3)!=ax)).all(1))[0][0] for h in hi_])
    for h,l in zip(hi_,lo_):r.append(e[:,0]*8+h);c_.append(e[:,1]*8+l)
r,c_=np.concatenate(r),np.concatenate(c_);nn,lab=connected_components(coo_matrix((np.ones(len(r)),(r,c_)),(co,co)),directed=False);T=lab.reshape(m,8);X=np.zeros((nn,3));X[lab]=(lo+(g[:,None]+cor[None])*H).reshape(-1,3)
_,pc=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(m,m)),directed=False);print('nodes',nn,'pieces',np.bincount(pc)[np.argsort(-np.bincount(pc))][:6])
# what it is made of
db,ib=cKDTree(bp).query(C,k=3);inb=((C[:,None]-bp[ib])*bn[ib]).sum(2).mean(1)<0;bone=(db[:,0]<.006)|(inb&(db[:,0]<.03));dm,im=cKDTree(mp).query(C,k=3);inm=((C[:,None]-mp[im])*mn[im]).sum(2).mean(1)<0;mus=~bone&((dm[:,0]<.005)|(inm&(dm[:,0]<.03)))
ds=ts.query(C)[0];chest=(~bone)&(~mus)&(ds>.03)&(aL+aR<.3)&(C[:,1]>.95);kind=np.where(bone,2,np.where(mus,1,0));bb=bj[ib[:,0]]
print('bone %d muscle %d fat %d (of it deep inside the trunk %d)'%(bone.sum(),mus.sum(),(kind==0).sum(),chest.sum()));print('bones used',np.unique(bb[bone]))
# the skin sits in the cubes: each point in the cube of its own part
ci=lut[key(gi)];u=(V-lo)/H-gi;bad=ci<0;ow=np.zeros((n,25));[np.add.at(ow,(np.arange(n),J[:,q]),W[:,q]) for q in range(4)];mis=np.abs(ow-WC[ci]).sum(1);print('skin points without a cube',bad.sum(),'in a cube of another part',(mis>1.2).sum())
sw=np.prod(np.where(cor[None]==1,u[:,None],1-u[:,None]),2)
np.savez_compressed('v35/vol.npz',X=X,T=T,C=C,kind=kind,bb=bb,WC=WC,ci=ci,sw=sw,H=H,bone_d=db[:,0],ds=ds,organ=chest)
