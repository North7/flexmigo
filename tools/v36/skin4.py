# the fine skin of the product laid on the surface worked out by the solver: each skin point keeps its place on the surface and turns with the patch around it
# skin2.py <P> <move> <body npy> <out> <every>
import sys;sys.path[:0]=['v11'];import numpy as np;from kp import posed,C as JC;from scipy.spatial import cKDTree
P,m,bn,out,ev=sys.argv[1:6];HT=sys.argv[6] if len(sys.argv)>6 else None;every=int(ev);O=P+'/dl/root/out/';z=np.load(O+m+'_drive.npz');X,S,keys=z['X'],z['S'],z['fr'];V0=np.load(P+'/b/body0.npz')['V'];q=np.load('v11/body.npz');V,J,W=q['V'].astype(float),q['J'].astype(int),q['W'].astype(float);B=np.load(O+bn).astype(float)
u=np.unique(S);r=-np.ones(len(X),int);r[u]=np.arange(len(u));F=r[S];Q=X[u]
# nearest place on the surface
def closest(p,a,b,c):
    e,f,g=b-a,c-a,p-a;d1,d2=(e*g).sum(-1),(f*g).sum(-1);ee,ff,ef=(e*e).sum(-1),(f*f).sum(-1),(e*f).sum(-1);D=ee*ff-ef**2+1e-20;v=(ff*d1-ef*d2)/D;w=(ee*d2-ef*d1)/D
    k=np.stack([1-v-w,v,w],-1);k=np.maximum(k,0);k/=k.sum(-1,keepdims=True);return k   # clamped: near enough on a mesh of one centimetre
_,c=cKDTree(Q[F].mean(1)).query(V0,k=12);t=F[c];k=closest(V0[:,None],Q[t[:,:,0]],Q[t[:,:,1]],Q[t[:,:,2]]);p=(k[...,None]*Q[t]).sum(2);d=np.linalg.norm(p-V0[:,None],axis=2);j=d.argmin(1);a=np.arange(len(V0));t=t[a,j];k=k[a,j];off=V0-p[a,j];RQ=np.load(P+'/b/solid.npz')['R'][u];off=V-(k[...,None]*RQ[t]).sum(1);V00=V0;print('skin to surface mm median',np.median(d[a,j])*1e3,'max',d[a,j].max()*1e3)
nn=cKDTree(Q).query(Q,k=24)[1];q0=RQ[nn]-RQ[nn].mean(1,keepdims=True)
hand=(W*np.isin(J,[11,20])).sum(1);st=lambda v,a_,b_:(lambda q:q*q*(3-2*q))(np.clip((v-a_)/(b_-a_),0,1));K=np.maximum.reduce([st(hand,.86,.98),st(V[:,1],1.545,1.57),st(-V[:,1],-.07,-.05)])
def rot(H):
    U,_,Vt=np.linalg.svd(H);s=np.sign(np.linalg.det(U@Vt));U[:,:,2]*=s[:,None];return U@Vt
M=np.load('v19/sim/track_%s.npz'%m)['M'];R=[];SH=None
if HT:   # hands worked out on their own (hand_run.py): their skin takes the place of the open hand, moved by the same palm shift as the drive
    import json;sys.path.insert(0,'v23');import specs;HP=__import__('os').environ.get('HP');g=np.load((HP or P)+'/b/hand_geo.npz');so=json.load(open('v23/sol_skin.json'));HV=[];SH=[]
    for i_ in(0,1):
        uu=g['u%d'%i_];k_=uu>=0;H_=np.load((HP+'/dl/root/out/' if HP else O)+'%s_hand%d.npy'%(HT,i_))[:,:len(uu)].astype(float)
        if HP and not __import__('os').environ.get('HIS'):   # her hand was closed at his size (round a thicker bar): back to her size and place
            fj=json.load(open('$FLEXMIGO/walker/fem.json'));h_=(11,20)[i_];H0=np.array(json.load(open('../v11/web/walk.json'))['c0'])[h_];H_=(H_-H0)*fj['s'][h_]+np.array(fj['c1'])[h_]
        HV.append((uu[k_],H_[:,k_]));SH.append(np.array(so[json.dumps([i_,specs.spec(m,i_)])].get('s',[0,0,0]),float)*(1 if not HP or __import__('os').environ.get('HIS') else .8551))
for i in range(len(B)):
    y=B[i][u];b=y[nn];G=rot(np.einsum('nki,nkj->nij',b-b.mean(1,keepdims=True),q0));g=rot((k[:,:,None,None]*G[t]).sum(1));s=(k[:,:,None]*y[t]).sum(1)+np.einsum('nij,nj->ni',g,off)
    kk=keys[min(max(every*i-1,0),len(keys)-1)];VV=V
    if HT:
        VV=V.copy();t_=np.clip((kk-keys[0])/40,0,1);t_=t_*t_*(3-2*t_)
        for (uu,H_),sh,sg in zip(HV,SH,(1,-1)):
            VV[uu]=H_[int(round(np.clip((kk-keys[0])/60,0,1)*(len(H_)-1)))];side=(V[:,0]*sg>.15)&(hand>.4);VV[side]+=sh*t_
    R.append(s*(1-K[:,None])+posed(M[kk],VV,J,W)*K[:,None])
np.save(O+out,np.array(R,'f4'));print('start off mm',np.abs(R[0]-V0).max()*1e3,'frames',len(R))
