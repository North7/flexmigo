# pack garments + body track for clothsim. args: motion out rho B key=val
import numpy as np,sys
sys.path.insert(0,'v11');from kp import posed
from scipy.spatial import cKDTree
mo,out=sys.argv[1:3];K=dict(q.split('=') for q in sys.argv[3:]);fl=lambda k,d:float(K.get(k,d))
D='v9/';z=np.load('v11/body.npz');A,V,F,J,W,MA=[z[k] for k in('A','V','F','J','W','MA')];M=np.load('v11/sim/track_%s.npz'%mo)['M'];M=M[:int(fl('n',len(M)))]
full=np.zeros((len(V),25));[np.add.at(full,(np.arange(len(V)),J[:,r]),W[:,r]) for r in range(4)]
LIMB=[[8,9,10,11],[17,18,19,20],[3,4,5,6,7],[12,13,14,15,16]]
kd=cKDTree(A);X=[];T=[];off=0;n0=nt0=0;GW=[]
for g in('Shorts','Tee'):
    q=np.load(D+g+'.npz');v=q['V'];f=q['F'];t=[]
    for a,b,c,d in f:
        if d<0:t.append((a,b,c));continue
        t+= [(a,b,c),(a,c,d)] if (a+b)%2 else [(a,b,d),(b,c,d)]
    t=np.array(t);X.append(v);T.append(t+off);off+=len(v)
    if g=='Shorts':n0,nt0=len(v),len(t)
    d,i=kd.query(v,k=8);w=np.exp(-(d-d[:,:1])**2/.01**2);w/=w.sum(1,keepdims=True);gw=np.einsum('vk,vkb->vb',w,full[i])
    # even the weights out along the cloth
    e=np.unique(np.sort(np.r_[t[:,:2],t[:,1:],t[:,[0,2]]],1),axis=0);dg=np.bincount(e.ravel(),minlength=len(v))[:,None]
    for _ in range(40):
        s=np.zeros_like(gw);np.add.at(s,e[:,0],gw[e[:,1]]);np.add.at(s,e[:,1],gw[e[:,0]]);gw=.5*gw+.5*s/dg
    GW.append(gw)
X=np.concatenate(X);T=np.concatenate(T);n=len(X);GW=np.nan_to_num(np.load('v11/cloth_w.npz')['GW'])
CN=out+'_cloth.npz'
e3=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);opp=np.concatenate([T[:,2],T[:,0],T[:,1]]);key=np.sort(e3,1);u,iv,ct=np.unique(key,axis=0,return_inverse=True,return_counts=True);iv=iv.ravel()
ar=.5*np.linalg.norm(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),axis=1);va=np.zeros(n);[np.add.at(va,T[:,k],ar/3) for k in range(3)]
rim=np.zeros(n,bool);rim[u[ct==1].ravel()]=True;near=np.zeros(n)
for a in(slice(0,n0),slice(n0,n)):
    r=X[a][rim[a]];near[a]=cKDTree(r).query(X[a])[0]
hem=near<fl('hemw',.014)
rho=fl('rho',.17);m=rho*np.maximum(va,1e-5)*np.where(hem,2.,1.);w=1/m
pin=np.zeros(n,bool);pin[:n0]=X[:n0,1]>.990;w[pin]=0
if fl('ride',0):   # deep hip bend: the shorts are carried by the body (c7 redraws them); ride=2 also carries the front hem of the shirt
    r_=np.arange(n)<n0
    if fl('ride',0)>1:r_|=(X[:,1]<fl('hy',1.0))&(X[:,2]>.0)&(GW[:,LIMB[0]+LIMB[1]].sum(1)<.5)
    w[r_]=0;pin|=r_;print('riding',r_.sum())
if fl('front',0):   # lying face down: the same for the front
    bn_=np.zeros((n,3));c_=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);[np.add.at(bn_,T[:,k],c_) for k in range(3)];bn_/=np.linalg.norm(bn_,axis=1,keepdims=True)+1e-12
    b_=(bn_[:,2]>.5)&(np.abs(X[:,0])<.19)&(X[:,1]>.60)&(X[:,1]<1.36)&(GW[:,LIMB[0]+LIMB[1]].sum(1)<.5);w[b_]=0;pin|=b_;print('pressed',b_.sum())
if fl('back',0):   # lying on a pad: the cloth under the back and the seat is pressed flat and stays with the skin
    bn_=np.zeros((n,3));c_=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);[np.add.at(bn_,T[:,k],c_) for k in range(3)];bn_/=np.linalg.norm(bn_,axis=1,keepdims=True)+1e-12
    b_=(bn_[:,2]<-.45)&(np.abs(X[:,0])<.17)&(X[:,1]>fl('b0',.80))&(X[:,1]<fl('b1',1.42))&(GW[:,LIMB[0]+LIMB[1]].sum(1)<.5);b_&=(np.arange(n)>=n0)|(X[:,1]>fl('sb',.8));w[b_]=0;pin|=b_;print('pressed',b_.sum())
L0=np.linalg.norm(X[u[:,0]]-X[u[:,1]],axis=1)
quad=set()
for q in ('Shorts','Tee'):
    f=np.load(D+q+'.npz')['F']+(0 if q=='Shorts' else n0)
    for a,b,c,d in f:
        for s in((a,b),(b,c),(c,d),(d,a)):quad.add((min(s),max(s)))
isq=np.array([tuple(x) in quad for x in u.tolist()])
ec=np.where(isq,1/fl('ks',300),1/fl('kd',60))
# bending over each inner edge
o=np.argsort(iv,kind='stable');st=np.r_[0,np.cumsum(ct)][:-1];ie=np.where(ct==2)[0];p0=opp[o[st[ie]]];p1=opp[o[st[ie]+1]];q=np.c_[u[ie],p0,p1]
P=[X[q[:,k]] for k in range(4)];cot=lambda a,b:(a*b).sum(1)/np.maximum(np.linalg.norm(np.cross(a,b),axis=1),1e-9)
e0,e1,e2,e_3,e4=P[1]-P[0],P[2]-P[0],P[3]-P[0],P[2]-P[1],P[3]-P[1];c1,c2,c3,c4=(cot(e0,e1),cot(e0,e2),cot(-e0,e_3),cot(-e0,e4))
Bk=np.c_[c3+c4,c1+c2,-c1-c3,-c2-c4];tri=ar[(o//1%len(T))];A2=ar[o[st[ie]]%len(T)]+ar[o[st[ie]+1]%len(T)]
Bm=np.where(q<n0,fl('Bs',2.5e-5),fl('Bt',1.2e-5)).mean(1)*np.where(hem[q].mean(1)>.7,fl('hemB',8),1);bc=np.maximum(A2,1e-5)/(3*Bm)
mx=np.abs(Bk).max(1);bc=bc*np.maximum(mx/6,1)**2;print('flat test',np.abs(sum(Bk[:,[r]]*np.c_[P[r][:,:2],0*P[r][:,2]] for r in range(4))).max() if 0 else '','K max',mx.max().round(1))
keep=(V[:,1]>.38)&(full[:,LIMB[0][2:]+LIMB[1][2:]].sum(1)<.95);ix=-np.ones(len(V),int);k=np.where(keep)[0];ix[k]=np.arange(len(k));bt=ix[F];bt=bt[(bt>=0).all(1)]
lb=lambda G:np.stack([G[:,l].sum(1) for l in LIMB],1).astype('<f4')
h=open('v11/sim/'+out+'.in','wb');h.write(np.array([n,len(u),len(q),len(T),len(k),len(bt),len(M),n0,nt0,0],'<i4').tobytes())
for a,t in((X,'<f4'),(w,'<f4'),(lb(GW),'<f4'),(T,'<i4'),(u,'<i4'),(L0,'<f4'),(ec,'<f4'),(q,'<i4'),(Bk,'<f4'),(bc,'<f4'),(lb(full[k]),'<f4'),(bt,'<i4')):h.write(np.ascontiguousarray(a).astype(t).tobytes())
GR=np.load('v11/cloth_w.npz')['GR']
np.savez('v11/sim/'+CN,X=X,T=T,GW=GW,GR=GR,n0=n0,nt0=nt0,rim=near)
VK,FK=V[k],full[k]
for m_ in M:
    h.write(posed(m_,VK,J[k].astype(int),W[k]).astype('<f4').tobytes());b=np.einsum('vb,bij->vij',GW,m_);h.write((np.einsum('vij,vj->vi',b[:,:,:3],GR)+b[:,:,3]).astype('<f4').tobytes())
h.close();print(mo,'verts',n,'edges',len(u),'bends',len(q),'body',len(k),'frames',len(M),'pinned',pin.sum(),'mass g',(m[:n0].sum()*1000).round(),(m[n0:].sum()*1000).round())
