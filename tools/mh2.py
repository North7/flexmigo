# MakeHuman base body (CC0) -> our rest pose, our 21 bones
import json,sys,numpy as np,scipy.sparse as sp
from scipy import ndimage as nd
from mh1 import V,F,J,N
d=json.load(open(sys.argv[1]+'/walk.json'));C=dict(zip(d['bones'],np.array(d['c0']).reshape(-1,3)));BI={b:i for i,b in enumerate(d['bones'])}
w=json.load(open('mh/weights.default.json'))['weights'];names=list(w);S0=.0995
W0=np.zeros((N,len(names)))
for i,k in enumerate(names):
    a=np.array(w[k],float).reshape(-1,2)
    if len(a):W0[a[:,0].astype(int),i]=a[:,1]
W0/=np.maximum(W0.sum(1,keepdims=True),1e-9)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rod=json.load(open('m.json'));RV=np.load('rig.npz')['V']
def cen(n):
    for m in rod:
        if m['name']==n:return RV[m['v0']:m['v1']]
    raise KeyError(n)
def unit(a):return a/np.linalg.norm(a)
def frame(y,x):y=unit(y);x=unit(x-y*np.dot(x,y));return np.stack([x,y,np.cross(x,y)],1)
# relaxed hands: every finger bends a little at each joint and closes towards the middle one
wi=lambda n:W0[:,names.index(n)]
def rot(ax,an):ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(an)*K+(1-np.cos(an))*K@K
FU=np.zeros(N)
for s in 'lr':
    for f in range(1,6):
        p_=[J[f'{s}-finger-{f}-{k}'] for k in(1,2,3,4)];w_=sum(wi(f'finger{f}-{k}.{s.upper()}') for k in(1,2,3));u_=np.zeros(N)
        for k in range(3):
            e_=p_[k+1]-p_[k];u_=u_+np.clip((V-p_[k])@e_/(e_@e_),0,1)*((0,1,.45)[k] if f==1 else 1)
        FU=np.where(w_>.5,u_,FU)
    j=lambda a,b:J[f'{s}-finger-{a}-{b}'];across=j(5,1)-j(2,1);mid=j(3,4)-j(3,1);palm=np.cross(across,mid);palm/=np.linalg.norm(palm)
    if np.dot((J[f'{s}-finger-1-4']-j(1,1)),palm)<0:palm=-palm
    acc=np.zeros((N,3));tot_=np.zeros(N)
    for f,(b1,b2,b3) in {1:(4,10,14),2:(14,22,12),3:(18,25,14),4:(21,27,15),5:(24,28,16)}.items():
        dr=j(f,4)-j(f,1);dr/=np.linalg.norm(dr);fl=dr-palm*np.dot(dr,palm);m0=mid-palm*np.dot(mid,palm);sp_=np.arctan2(np.dot(np.cross(fl,m0),palm),np.dot(fl,m0))*(.62 if f>1 else .30);A=rot(palm,sp_);ax=np.cross(A@dr,palm)
        M=np.eye(4);R=rot(ax,np.radians(b1))@A
        for k,(ang) in enumerate((None,b2,b3)):
            if ang is not None:R=rot(ax,np.radians(ang))
            p=j(f,k+1);X=np.eye(4)
            q=(M@np.r_[p,1])[:3];X[:3,:3]=R;X[:3,3]=q-R@q;M=X@M
            w_=wi(f'finger{f}-{k+1}.{s.upper()}');acc+=w_[:,None]*(V@M[:3,:3].T+M[:3,3]);tot_+=w_
    V=np.where(tot_[:,None]>0,V*(1-tot_)[:,None]+acc,V)
# ---- trunk: heights matched at hip, shoulder and neck; widths by one scale
hipy=J['l-upper-leg'][1];shy=J['l-shoulder'][1]
ky=np.array([-9,hipy-1.2,hipy,2.341,shy,J['neck'][1],9.]);HX=.178;SY=C['humL'][1]-.004
ty=np.array([C['thighL'][1]-(hipy+9)*S0,C['thighL'][1]-1.2*S0,C['thighL'][1],C['thighL'][1]+(2.341-hipy)*.1085,SY,SY+(J['neck'][1]-shy)*.098,SY+(9-shy)*.098])
from scipy.interpolate import PchipInterpolator
fy=PchipInterpolator(ky,ty)
def trunk(P):
    y=fy(P[:,1]);sx=S0*(1+.03*sm(2.2,4.5,P[:,1]));k=HX/(J['l-shoulder'][0]*S0*1.03);q=np.abs(P[:,0])*sx;shw=sm(2.9,4.8,P[:,1]);q=q*(1-shw*(1-k)*sm(.05,.17,q))
    return np.stack([np.sign(P[:,0])*q,y,(P[:,2]-.1)*S0*1.03-.006],1)
def seg(a,b,A,B,xa,XA,cs):
    # bone a->b (theirs) onto A->B (ours): turn, stretch along the bone only
    R0=frame(b-a,xa);R1=frame(B-A,XA);k=np.linalg.norm(B-A)/np.linalg.norm(b-a);M=R1@np.diag([cs,k,cs])@R0.T
    return lambda P:(P-a)@M.T+A
out=np.zeros((N,3));idx={n:i for i,n in enumerate(names)};grp={}
def add(n,k,x):grp.setdefault(k,np.zeros(N));grp[k]+=W0[:,idx[n]]*x
T={'trunk':trunk};x=np.array([1.,0,0]);z=np.array([0,0,1.])
for s,sg in(('l',1),('r',-1)):
    m=np.array([sg,1,1.]);U=s.upper();j=lambda n:J[s+'-'+n];c=lambda n:C[n+U]
    sh=np.array([HX*sg,SY,-.006]);el=c('ulna')*[.98,1,1]+[.0,0,0];wr=c('hand')+[0,.004,0]
    side='Left' if s=='l' else 'Right'
    # hand frame: wrist -> knuckles, and index -> little across them
    k2,k5=[j('finger-%d-1'%i) for i in(2,5)];mc=lambda o:cen(f'{side} {o} metacarpal bone')
    def head(o):v=mc(o);return v[v[:,1]<np.quantile(v[:,1],.12)].mean(0)
    K2,K5=head('second'),head('fifth')
    a0,A0=(k2+k5)/2-j('hand'),(K2+K5)/2-wr
    print(s,'knuckles ours',K2.round(3),K5.round(3),'palm len',np.linalg.norm(A0).round(3),'theirs',(np.linalg.norm(a0)*S0).round(3))
    Rh=frame(A0,K2-K5)@frame(a0,k2-k5).T;h=j('hand');T['hand'+U]=lambda P,R=Rh,h=h,wr=wr:(P-h)@R.T*S0+wr
    T['hum'+U]=seg(j('shoulder'),j('elbow'),sh,el,z,z,S0*1.04)
    # forearm: elbow crease side at one end, hand side at the other; the twist is shared along it
    e0,e1=unit(j('hand')-j('elbow')),unit(wr-el);X0=z;X1=frame(e1,z)@frame(e0,X0).T@X0
    kn0=frame(e0,k2-k5);kn1=frame(e1,K2-K5);R_a=frame(e1,z)@frame(e0,z).T;R_b=kn1@kn0.T
    D=R_a.T@R_b;ang=np.arctan2(np.dot(np.cross(X0-e0*np.dot(X0,e0),D@(X0-e0*np.dot(X0,e0))),e0),np.dot(X0-e0*np.dot(X0,e0),D@(X0-e0*np.dot(X0,e0))));print(s,'forearm twist',np.degrees(ang).round(1))
    def fore(P,a=j('elbow'),e0=e0,R=R_a,A=el,L0=np.linalg.norm(j('hand')-j('elbow')),L1=np.linalg.norm(wr-el),ang=ang):
        q=P-a;t=q@e0;p=q-t[:,None]*e0;th=ang*np.clip(t/L0,0,1);p=p*np.cos(th)[:,None]+np.cross(e0,p)*np.sin(th)[:,None];return (p*S0*1.02+t[:,None]*e0*(L1/L0))@R.T+A
    T['fore'+U]=fore
    hip=c('thigh')*[1.05,1,1];kn=c('shank')*[1.12,1,1]+[0,0,.006];an=c('foot')*[1.1,1,1]
    T['thigh'+U]=seg(j('upper-leg'),j('knee'),hip+[0,0,-.004],kn,z,z,S0*1.0);T['shank'+U]=seg(j('knee'),j('ankle'),kn,an,z,z,S0)
    yaw=np.arctan2((c('toe')-c('foot'))[0],(c('toe')-c('foot'))[2])*.8;Ry=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]]);T['foot'+U]=lambda P,R=Ry,a=j('ankle'),A=an:(P-a)@R.T*S0+A
    q='.'+U
    for n,k in(('clavicle','trunk'),('breast','trunk'),('shoulder01','trunk'),('upperarm01','hum'+U),('upperarm02','hum'+U),('lowerarm01','fore'+U),('lowerarm02','fore'+U),('wrist','hand'+U),('pelvis','trunk'),('upperleg01','thigh'+U),('upperleg02','thigh'+U),('lowerleg01','shank'+U),('lowerleg02','shank'+U),('foot','foot'+U)):add(n+q,k,1)
    for n in names:
        if n.endswith(q) and n.startswith(('finger','metacarpal')):add(n,'hand'+U,1)
        if n.endswith(q) and n.startswith('toe'):add(n,'foot'+U,1)
tot=sum(grp.values());grp['trunk']+=1-tot
P=sum(grp[k][:,None]*T[k](V) for k in grp)
# cloth spans the hollow between the buttocks, so the body is filled out there (always under the shorts)
e_=np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]);A_=sp.coo_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(N,N)).tocsr();A_=(A_>0).astype(float);A_=sp.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_
rg=(np.abs(P[:,0])<.075)&(P[:,1]>.80)&(P[:,1]<1.02)&(P[:,2]<-.01)
for _ in range(160):
    q=A_@P;P[:,2]=np.where(rg,np.minimum(P[:,2],q[:,2]),P[:,2])
# the bridge between the legs: flat and a little higher, so nothing hangs down when the thighs open
rg=(np.abs(P[:,0])<.05)&(P[:,1]>.74)&(P[:,1]<.90);y0_=P[rg&(np.abs(P[:,0])<.006),1].min()
for _ in range(80):
    q=A_@P;P[rg,1]=np.maximum(P[rg,1],q[rg,1]);P[rg,2]+=.5*(q[rg,2]-P[rg,2])
print('crotch',round(float(y0_),4),'->',round(float(P[rg&(np.abs(P[:,0])<.006),1].min()),4))
# ---- weights on our bones
WW=np.zeros((N,21));ws=lambda *n:sum(W0[:,idx[i]] for i in n)
for U in 'LR':
    q='.'+U;b=lambda n:BI[n+U]
    fw=ws('lowerarm01'+q,'lowerarm02'+q);a,B=C['ulna'+U],C['hand'+U];t=np.clip(((P-a)@(B-a))/((B-a)@(B-a)),0,1);r=sm(.05,.85,t);WW[:,b('ulna')]+=fw*(1-r);WW[:,b('rad')]+=fw*r
    s1=W0[:,idx['shoulder01'+q]];WW[:,b('hum')]+=ws('upperarm01'+q,'upperarm02'+q)+s1*.35
    WW[:,b('hand')]+=grp['hand'+U];WW[:,b('thigh')]+=grp['thigh'+U];WW[:,b('shank')]+=grp['shank'+U]
    toe=sum(W0[:,idx[n]] for n in names if n.startswith('toe') and n.endswith(q));WW[:,b('toe')]+=toe;WW[:,b('foot')]+=W0[:,idx['foot'+q]]
rest=np.clip(1-WW.sum(1),0,1);y=P[:,1];th=sm(.955,1.215,y);hd=sm(1.455,1.545,y)*(np.abs(P[:,0])<.12)
WW[:,0]+=rest*(1-th);WW[:,1]+=rest*th*(1-hd);WW[:,2]+=rest*th*hd;WW/=WW.sum(1,keepdims=True)
# left and right halves of the seat blend into each other above the crotch, as cloth does
from scipy.spatial import cKDTree
ub=np.unique(F);zz=ub[(P[ub,1]>.80)&(P[ub,1]<1.05)&(np.abs(P[ub,0])<.16)];tk=cKDTree(P[zz]);d_,i_=tk.query(P[zz],k=160);g_=np.exp(-.5*(d_/.028)**2);sw=np.einsum('ij,ijk->ik',g_/g_.sum(1,keepdims=True),WW[zz][i_]);am=(sm(.80,.87,P[zz,1])*(1-sm(.10,.16,np.abs(P[zz,0])))*(1-sm(1.0,1.05,P[zz,1])))[:,None];WW[zz]=WW[zz]*(1-am)+sw*am
# ---- one round of Catmull-Clark
u=np.unique(F);rm=np.full(N,-1);rm[u]=np.arange(len(u));F=rm[F];P=P[u];WW=np.c_[WW[u],FU[u]]
def cc(P,F,A):
    n,m=len(P),len(F);E=np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1);E,ei=np.unique(E,axis=0,return_inverse=True);ei=ei.reshape(m,4);ne=len(E)
    Fm=sp.csr_matrix((np.full(4*m,.25),(np.repeat(np.arange(m),4),F.ravel())),(m,n))
    EF=sp.csr_matrix((np.full(4*m,.5),(ei.ravel(),np.repeat(np.arange(m),4))),(ne,m));Em=sp.csr_matrix((np.full(2*ne,.5),(np.repeat(np.arange(ne),2),E.ravel())),(ne,n));Ep=.5*Em+.5*(EF@Fm)
    val=np.bincount(E.ravel(),minlength=n).astype(float);VF=sp.csr_matrix((np.ones(4*m),(F.ravel(),np.repeat(np.arange(m),4))),(n,m));VE=sp.csr_matrix((np.ones(2*ne),(E.ravel(),np.repeat(np.arange(ne),2))),(n,ne));D=lambda x:sp.diags(x)
    Vp=D(1/val**2)@(VF@Fm)+D(2/val**2)@(VE@Em)+D((val-3)/val);S=sp.vstack([Vp,Fm,Ep]).tocsr()
    f=np.arange(m)+n;e=ei+n+m;Q=np.concatenate([np.stack([F[:,i],e[:,i],f,e[:,i-1]],1) for i in range(4)]);return S@P,Q,S@A
P,Q,WW=cc(P,F,WW);np.savez('v8/mhfull.npz',P=P,Q=Q,W=WW);print('subdivided',len(P),len(Q),'bounds',P.min(0).round(3),P.max(0).round(3))
