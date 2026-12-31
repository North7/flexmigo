# where the bones go, frame by frame. drive.py <P> <move> <first> <last> <step> -> out/<move>_drive.npz
import os,json,sys;sys.path[:0]=['v11'];import numpy as np;from kp import posed,C as JC;from scipy.spatial.transform import Rotation as RT;from scipy.spatial import cKDTree
P,m=sys.argv[1:3];seg=[tuple(map(int,q.split(':'))) for q in sys.argv[3].split(',')];z=np.load(P+'/b/solid.npz');X,R,WX,kind,bb,sf=[z[k] for k in('X','R','WX','kind','bb','sf')];M=np.load('v19/sim/track_%s.npz'%m)['M'];fr=sorted({f for a_,b_,s_ in seg for f in range(a_,b_+1,s_)});a,b=fr[0],fr[-1]
bone=kind==2;hand=WX[:,[11,20]].sum(1)>.85;foot=(R[:,1]<.07);head=R[:,1]>1.555
rig=hand|foot|head;bone&=~sf|rig;bone&=~((np.isin(bb,[22,24]))&(np.minimum(np.linalg.norm(R-JC[8],axis=1),np.linalg.norm(R-JC[17],axis=1))>.065));bone&=~((WX[:,[11,20]].sum(1)>.35)&~hand);pin=bone|rig;ip=np.where(pin)[0]
# a bone point close to another bone lets go when the two move apart or turn: there the joint is soft
bi=np.where(bone&~rig)[0];t=cKDTree(R[bi]);off=np.zeros(len(X),bool);C0=R[bi]
F=[M[f] for f in fr[::6]]
for i_,js in enumerate(t.query_ball_point(R[bi],.022)):
    i=bi[i_]
    for j_ in js:
        j=bi[j_]
        if bb[j]==bb[i]:continue
        for A in F:
            p=lambda k,r:A[k][:,:3]@r+A[k][:,3]
            if np.linalg.norm(p(bb[j],R[i])-p(bb[i],R[i]))>.006:off[i]=1;break
        if off[i]:break
if os.environ.get('KNEE'):off&=~np.isin(bb,[3,12])|(np.linalg.norm(R-JC[3],axis=1)<.12)|(np.linalg.norm(R-JC[12],axis=1)<.12)   # the thigh bone keeps its shape down to the knee; only the shin side of the joint gives
M0_=np.load(P+'/b/body0.npz')['M0']
for e_,nx in((8,9),(17,18)):   # what lies further from the middle of the upper arm bone than the bone is thick is flesh, not bone (shaft about 12 mm, head about 25)
    a0=M0_[e_][:,:3]@JC[e_]+M0_[e_][:,3];a1=M0_[e_][:,:3]@JC[nx]+M0_[e_][:,3];L_=np.linalg.norm(a1-a0);al=(X-a0)@(a1-a0)/L_;ra=np.linalg.norm(X-a0-al[:,None]*(a1-a0)/L_,axis=1);off|=(bb==e_)&bone&~rig&(ra>np.where(al<.03,.028,.02))&(al<L_-.05)
pin&=~off;ip=np.where(pin)[0];print('pinned',len(ip),'let go near joints',off.sum())
w4=np.argsort(-WX,1)[:,:4];ww=np.take_along_axis(WX,w4,1);ww/=ww.sum(1,keepdims=True)
M0=np.load(P+'/b/body0.npz')['M0'];h4=lambda A:np.concatenate([A,np.tile([[[0,0,0,1.]]],(len(A),1,1))],1);I0=np.linalg.inv(h4(M0));Y=[];TW={}
SHIFT=None
if os.environ.get('GRIP'):
    sys.path.insert(0,'v23');import specs;so=json.load(open('v23/sol_skin.json'));SHIFT=[float(os.environ.get('HS','1'))*np.array(so[json.dumps([i,specs.spec(m,i)])].get('s',[0,0,0]),float) for i in(0,1)];print('hand shift',SHIFT)
for f in fr:
    A=(h4(M[f])@I0)[:,:3];y=np.einsum('nij,nj->ni',A[bb][:,:,:3],X)+A[bb][:,:,3];l=np.einsum('nb,bij->nij',WX,A);l=np.einsum('nij,nj->ni',l[:,:,:3],X)+l[:,:,3];y[rig]=l[rig]
    for e_,pa,nx in((8,22,9),(17,24,18),(3,0,4),(12,0,13)):   # a long bone that spins in its socket: the flesh over the socket stays, and follows more and more towards the far end
        q_=np.where((bb==e_)&(kind==2))[0];a0=M0[e_][:,:3]@JC[e_]+M0[e_][:,3];a1=M0[nx][:,:3]@JC[nx]+M0[nx][:,3];ax=(a1-a0)/np.linalg.norm(a1-a0);t_=np.clip((X[q_]-a0)@ax/np.linalg.norm(a1-a0),0,1)
        rel=RT.from_matrix(A[pa][:,:3].T@A[e_][:,:3]).as_quat();th=2*np.arctan2(rel[:3]@ax,rel[3]);th=(th+np.pi)%(2*np.pi)-np.pi;hist=TW.setdefault(e_,[0.]);th+=2*np.pi*np.round((hist[-1]-th)/(2*np.pi));hist.append(th)
        y[q_]=(RT.from_rotvec(ax[None]*(-th*(1-t_))[:,None]).apply(X[q_]-a0)+a0)@A[e_][:,:3].T+A[e_][:,3]
    for e_ in(9,18):   # the two bones of the forearm as one bundle: it turns little by little from the elbow to the wrist, the short way round as in life
        q_=np.where(np.isin(bb,[e_,e_+1])&(kind==2))[0];a0=M0[e_][:,:3]@JC[e_]+M0[e_][:,3];a1=M0[e_+2][:,:3]@JC[e_+2]+M0[e_+2][:,3];ax=(a1-a0)/np.linalg.norm(a1-a0);t_=np.clip((X[q_]-a0)@ax/np.linalg.norm(a1-a0),0,1)
        rel=RT.from_matrix(A[e_][:,:3].T@A[e_+1][:,:3]).as_quat();th=2*np.arctan2(rel[:3]@ax,rel[3]);th=(th+np.pi)%(2*np.pi)-np.pi;hist=TW.setdefault(e_,[0.]);th+=2*np.pi*np.round((hist[-1]-th)/(2*np.pi));hist.append(th)
        y[q_]=(RT.from_rotvec(ax[None]*(th*t_)[:,None]).apply(X[q_]-a0)+a0)@A[e_][:,:3].T+A[e_][:,3]
    for j_ in(11,20):
        q_=hand&(WX[:,j_]>.4);y[q_]=X[q_]@A[j_][:,:3].T+A[j_][:,3]
    if SHIFT is not None:
        for i_,j_ in enumerate((11,20)):
            q_=hand&(WX[:,j_]>.4);t_=np.clip((f-a)/40,0,1);y[q_]+=(A[j_][:,:3]@M0[j_][:,:3]@SHIFT[i_])*(t_*t_*(3-2*t_))
    Y.append(y[ip])
Y=np.array(Y);print('start differs from solid, mm: max',np.linalg.norm(Y[0]-X[ip],axis=1).max()*1e3,'frames',len(fr),'fastest mm/frame',np.linalg.norm(np.diff(Y,axis=0),axis=2).max()*1e3)
print('forearm turn, degrees',{k:np.degrees(v)[[1,len(v)//2,-1]].round() for k,v in TW.items()});FIB=np.zeros(len(X))
for j_ in(4,13,9,18):d_=np.linalg.norm(R-JC[j_],axis=1);FIB=np.maximum(FIB,np.clip((.085-d_)/.03,0,1))
print('knee and elbow centres',JC[[4,13,9,18]].round(3).tolist(),'fibrous points',(FIB>.5).sum())
np.savez(P+'/dl/root/out/%s_drive.npz'%m,fib=FIB,ip=ip,Y=Y,fr=fr,X=X,S=z['S'],T=z['T'],kind=kind)
