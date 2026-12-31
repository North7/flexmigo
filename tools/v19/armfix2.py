# turns the arms about shoulder, elbow and wrist until hands and forearms lie on the body instead of in it. armfix.py <move>  -> v19/arm/<move>.json (frames only changed)
import sys,json,os,numpy as np;sys.path.insert(0,'v11')
from scipy.spatial import cKDTree;from scipy.spatial.transform import Rotation as Ro;from scipy.optimize import minimize
m=sys.argv[1];sides=sys.argv[2];d=json.load(open('v19/page/%s.json'%m));F=np.array(d['frames'],float);nf=F.shape[1]
z=np.load('v11/body.npz');V,J,W,T=z['V'],z['J'].astype(int),z['W'],z['F'];g=lambda js:(W*np.isin(J,js)).sum(1);C=np.array(json.load(open('v11/web/walk.json'))['c0'])
CH={'R':(8,9,10,11),'L':(17,18,19,20)}
tv=np.where((g([8,9,10,11,17,18,19,20])<.05)&(V[:,1]>.55))[0]
def mat(f):Q=Ro.from_quat(F[:,f,:4]).as_matrix();P=F[:,f,4:7];return Q,P
def lbs(Q,P,i):B=np.concatenate([Q,(P-np.einsum('bij,bj->bi',Q,C[:len(Q)]))[:,:,None]],2);b=np.einsum('vk,vkij->vij',W[i],B[J[i]]);return np.einsum('vij,vj->vi',b[:,:,:3],V[i])+b[:,:,3]
def normals(y):
    c=np.cross(y[T[:,1]]-y[T[:,0]],y[T[:,2]]-y[T[:,0]]);n=np.zeros_like(y);[np.add.at(n,T[:,k],c) for k in range(3)];return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def turn(Q,P,ch,p):   # p: shoulder 3 (chest frame), elbow 1, forearm roll 1, wrist 2
    Q,P=Q.copy(),P.copy();th=Q[1];a,b,c,h=ch
    def rot(js,o,r):
        for j in js:P[j]=P[o]+r@(P[j]-P[o]);Q[j]=r@Q[j]
    rot((a,b,c,h),a,th@Ro.from_rotvec(p[:3]).as_matrix()@th.T)
    u=P[b]-P[a];v=P[h]-P[b];ax=np.cross(u,v);ax/=np.linalg.norm(ax);rot((b,c,h),b,Ro.from_rotvec(ax*p[3]).as_matrix())
    v=P[h]-P[b];v/=np.linalg.norm(v);o=P[h].copy();rot((c,h),b,Ro.from_rotvec(v*p[4]).as_matrix())
    rot((h,),h,Q[h]@Ro.from_rotvec([p[5],0,p[6]]).as_matrix()@Q[h].T);return Q,P
idx={s:np.where(g(CH[s][1:])>.85)[0][::5] for s in 'RL'}
allv=np.arange(len(V));K=list(range(0,nf,8))
S=[]
for f in K:
    Q,P=mat(f);y=lbs(Q,P,allv);n=normals(y);S.append((Q,P,cKDTree(y[tv]),y[tv],n[tv]))
gapmm=float(sys.argv[3]) if len(sys.argv)>3 else .012
def gaps(p,full=False):
    e=0;o=[]
    for Q,P,tr,ty,tn in S:
        q=(Q,P);
        for i,s in enumerate(sides):q=turn(*q,CH[s],p[7*i:7*i+7])
        Y={s:lbs(*q,idx[s]) for s in 'RL'}
        for s in sides:
            dd,j=tr.query(Y[s],distance_upper_bound=.12);k=np.isfinite(dd);sg=((Y[s][k]-ty[j[k]])*tn[j[k]]).sum(1);e+=(np.maximum(gapmm-sg,0)**2).sum();o.append(round(sg.min()*1000) if k.any() else 99)
        if len(sides)>1:
            dd,_=cKDTree(Y['R']).query(Y['L']);e+=2*(np.maximum(.016-dd,0)**2).sum()
            # which side of the other forearm: left one must stay between it and the chest
            a,b=(q[1][9],q[1][11]);c_,e_=(q[1][18],q[1][20]);o.append(round(dd.min()*1000));th=q[0][1];mid=(th.T@((a+b)/2-(c_+e_)/2));
    return (e,o) if full else e

# frame by frame: the hand keeps resting on the hip while the hip moves
from scipy.interpolate import CubicSpline
SS=S;w=np.array([1.2,1.2,1.2,1,.35,1.5,1.5]);ps=[]
def one(Q,P,tr,ty,tn,p,full=False):
    q=turn(Q,P,CH['L'],p);Y=lbs(*q,idx['L']);dd,j=tr.query(Y,distance_upper_bound=.12);k=np.isfinite(dd);sg=((Y[k]-ty[j[k]])*tn[j[k]]).sum(1);mn=np.sort(sg)[:12].mean() if k.any() else .12
    return round(sg.min()*1000) if full else (np.maximum(.004-sg,0)**2).sum()*30+(mn-.009)**2*60+.02*((w*p)**2).sum()
p=np.zeros(7)
for r_ in range(2):
    qs=[]
    for k,s_ in enumerate(SS):
        p0=ps[k] if r_ else p;ref=(ps[k-1]+ps[(k+1)%len(ps)])/2 if r_ else p0
        r=minimize(lambda p:one(*s_,p)+.01*((p-ref)**2).sum(),p0,method='L-BFGS-B',options=dict(maxiter=60,eps=1e-4));p=r.x;qs.append(p)
    ps=qs
A=np.array(ps);print(np.degrees(A).round(1)[::3]);cs=CubicSpline(np.r_[K,nf],np.r_[A,A[:1]],bc_type='periodic')
print('gap mm before',[one(*s_,p*0,True) for s_ in SS],'after',[one(*s_,q_,True) for s_,q_ in zip(SS,A)])
G=F.copy()
for f_ in range(nf):
    q=turn(*mat(f_),CH['L'],cs(f_))
    for j in CH['L']:
        u=Ro.from_matrix(q[0][j]).as_quat();u=u if u@F[j,f_,:4]>0 else -u;G[j,f_]=np.r_[u,q[1][j]]
os.makedirs('v19/arm',exist_ok=True);d['frames']=np.round(G,5).tolist();json.dump(d,open('v19/arm/%s.json'%m,'w'),separators=(',',':'))
