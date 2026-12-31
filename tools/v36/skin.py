# the fine skin of the product carried by the solid: skin.py <P> <move> <body npy> <out> ; hands and head stay with the bones as in the product
import sys;sys.path[:0]=['v11'];import numpy as np;from kp import posed,C as JC;from scipy.spatial import cKDTree
P,m,bn,out=sys.argv[1:5];every=int(sys.argv[5]);O=P+'/dl/root/out/';z=np.load(O+m+'_drive.npz');X,T,keys=z['X'],z['T'],z['fr'];b0=np.load(P+'/b/body0.npz');V0=b0['V'];q=np.load('v11/body.npz');V,J,W=q['V'].astype(float),q['J'].astype(int),q['W'].astype(float);B=np.load(O+bn).astype(float);assert B.shape[1]==len(X)
cen=X[T].mean(1);E=np.stack([X[T[:,k]]-X[T[:,0]] for k in(1,2,3)],2);det=np.linalg.det(E);good=det>np.percentile(det,3);gi=np.where(good)[0];inv=np.linalg.inv(E[gi]);_,c=cKDTree(cen[gi]).query(V0,k=24)
L=np.einsum('nkij,nkj->nki',inv[c],V0[:,None]-X[T[gi][c][:,:,0]]);L=np.concatenate([1-L.sum(2,keepdims=True),L],2);out_=np.maximum(-L.min(2),0);best=out_.min(1)
w=np.exp(-((out_-best[:,None])/.35)**2)*(out_<best[:,None]+.8);w/=w.sum(1,keepdims=True)   # several solids round a point share it, so the skin stays smooth
print('points outside the solid by more than a cell',(best>1).sum(),'of',len(V0))
hand=(W*np.isin(J,[11,20])).sum(1);st=lambda v,a_,b_:(lambda q:q*q*(3-2*q))(np.clip((v-a_)/(b_-a_),0,1));k_=np.maximum.reduce([st(hand,.86,.98),st(V[:,1],1.47,1.50),st(-V[:,1],-.07,-.05)])   # only where the solid itself is already rigid: there both agree
M=np.load('v19/sim/track_%s.npz'%m)['M'];R=[];fr=[]
for j in range(len(B)):
    y=B[j][T[gi][c]];y=np.einsum('nka,nkai->nki',L,y);y=(w[:,:,None]*y).sum(1);kk=keys[min(max(every*j-1,0),len(keys)-1)];fr.append(kk);l=posed(M[kk],V,J,W);R.append(y*(1-k_[:,None])+l*k_[:,None])
R=np.array(R,'f4');np.save(O+out,R)
def sec(Y,a,b,t,src):   # width and thickness of a limb at a share t of its length
    ax=(b-a)/np.linalg.norm(b-a);h=(Y-a)@ax/np.linalg.norm(b-a);return h
own=J[np.arange(len(V)),W.argmax(1)]
def ell(Y,i):
    p=Y[i]-Y[i].mean(0);u,s,v=np.linalg.svd(p,full_matrices=False);e=p@v.T;return e
def girth(Y,a,b,i0):
    ax=(b-a)/np.linalg.norm(b-a);r=[]
    for t in(.2,.4,.6,.8):
        c_=a+(b-a)*t;i=i0[np.abs((Y[i0]-c_)@ax)<.007];p=Y[i]-c_;p=p-np.outer(p@ax,ax);u,s,v=np.linalg.svd(p-p.mean(0),full_matrices=False);e=(p-p.mean(0))@v.T;r.append('%d x %d'%(np.ptp(e[:,0])*1e3,np.ptp(e[:,1])*1e3))
    return r
D=[(9,11,'forearm',np.where(np.isin(own,[9,10])&(hand<.5))[0]),(8,9,'upper arm',np.where(own==8)[0])]
for j in range(len(R)):
    if j not in(0,len(R)//2,len(R)-2):continue
    A=M[fr[j]];jp=lambda k:A[k][:,:3]@JC[k]+A[k][:,3];ln=posed(A,V,J,W)
    for a,b,nm,i in D:print(fr[j],nm,'mm wide x thick from joint to joint | online',girth(ln,jp(a),jp(b),i),'| solver',girth(R[j],jp(a),jp(b),i))
