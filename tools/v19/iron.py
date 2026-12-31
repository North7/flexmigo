# where the cloth is knotted (folded back through itself) draw it smooth instead. python v19/iron.py in out <move>.
# Until 2026-12-30 it faded out with the arm above the shoulder, because smoothing there pulls the cloth into the body; that left the knots round the collar and shoulder of every overhead movement .
# Tried 2026-12-31 (IRONUP=1): iron there too, then lift every ironed point 4 mm (or 10) off the posed skin. On the overhead press that came out lumpier than leaving the simulated cloth alone, so it stays off.
import os
# Off since 2026-12-31 (IRON=1 brings it back): it smooths without knowing where the body is, and pressed 500-1800 points of every sleeve into the arm, which the packing then had to push out again (holes and lumps at the shoulder).
# bridge() in c7n.py eases the same knots and keeps them off the skin, so the simulated cloth goes on as it is.
if os.environ.get('IRON')!='1':
    import shutil,sys;shutil.copyfile(sys.argv[1],sys.argv[2]);print('not ironed');sys.exit()
import sys,numpy as np,scipy.sparse as sp
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
h=np.load('v19/hang.npz');X0=h['X'];n=len(X0);T=h['T'];Q=np.array(np.memmap(sys.argv[1],'<f4','r').reshape(-1,n,3))
G=sp.coo_matrix((np.ones(len(T)*3),(T.ravel(),np.roll(T,1,1).ravel())),(n,n)).tocsr();G=((G+G.T)>0).astype('f4');A=sp.diags(1/np.asarray(G.sum(1)).ravel())@G;rim=h['rim']<.004;n0=int(h['n0'])
def nr(x):
    c=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]);o=np.stack([sum(np.bincount(T[:,k],c[:,j],n) for k in range(3)) for j in range(3)],1);return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
arm=np.zeros(n,bool);arm[n0:]=(np.abs(X0[n0:,0])>.11)&(X0[n0:,1]>1.20)&(np.abs(X0[n0:,0])<.30)
H=np.zeros((len(Q),n),'f4')
for f,x in enumerate(Q):
    a=nr(x);s=a.copy()
    for _ in range(12):s=A@s
    s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9;k=(((a*s).sum(1)<.45)&arm).astype('f4')
    k=(A@k>.2).astype('f4')
    for _ in range(5):k=np.maximum(k,(A@k>.12))
    H[f]=k
M=np.load('v19/sim/track_%s.npz'%sys.argv[3])['M'];import json;C=np.array(json.load(open('v11/web/walk.json'))['c0']);up=M[:len(Q),1,:,1]
for s_,(a_,b_) in((1,(8,9)),(-1,(17,18))):
    d_=C[b_]-C[a_];d_=M[:len(Q),a_,:,:3]@(d_/np.linalg.norm(d_));el=np.degrees(np.arccos(np.clip(-(d_*up).sum(1),-1,1)));q_=np.clip((el-78)/30,0,1);q_=1-q_*q_*(3-2*q_);
    if os.environ.get('IRONUP')!='1':H[:,X0[:,0]*s_>0]*=q_[:,None].astype('f4')
    print('arm raised',el[::60].round(),end=' ')
H=gaussian_filter1d(maximum_filter1d(H,25,axis=0),6,axis=0);print('knotted points per frame',H.sum(1)[::60].round())
import sys as _s;_s.path[:0]=['v13','v11'];from lib import rd,RD,skinL;from scipy.spatial import cKDTree
_b=open(RD+'skin.bin','rb').read();_L=skinL();SV_=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;SJ_=rd(_b,_L,'j').astype(int);SW_=rd(_b,_L,'w')/255.;SW_=SW_/SW_.sum(1,keepdims=True);SN_=rd(_b,_L,'n').copy().view('i1')[:,:3]/127.
SVa,SJa,SWa,SNa=SV_,SJ_,SW_,SN_;_k=SV_[:,1]>.95;SV_,SJ_,SW_,SN_=SV_[_k],SJ_[_k],SW_[_k],SN_[_k];PUSH=[0];LIFT=float(os.environ.get('IRONLIFT','.004'))   # 10 mm was tried for the collar bones that still show a little beside the neck in the overhead press: it left the chest lumpy
# shorts carried by the body (deep hip bend): where two thighs pull the crotch apart the cloth is stretched to spikes (sumo deadlift from behind, 2026-12-31). Edges more than twice their sewn length mark the spot;
# it is smoothed to a sheet spanning the gap, as cloth does, and lifted off the skin. STRETCH=0 turns it off.
if os.environ.get('STRETCH')=='1':   # off unless asked for: the needles it was written for turned out to be the page's 33 cm limit on cloth offsets (fixed in app.js)
    _E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);_E=_E[(_E<n0).all(1)];_L0=np.linalg.norm(X0[_E[:,0]]-X0[_E[:,1]],axis=1);HS=np.zeros((len(Q),n),'f4')
    for f,x in enumerate(Q):
        bad=np.linalg.norm(x[_E[:,0]]-x[_E[:,1]],axis=1)>2.*_L0+.003
        if bad.any():HS[f,np.unique(_E[bad])]=1
    if HS.any():
        HS=gaussian_filter1d(maximum_filter1d(HS,13,axis=0),4,axis=0);_k2=(SVa[:,1]>.30)&(SVa[:,1]<1.25);SV2,SJ2,SW2,SN2=SVa[_k2],SJa[_k2],SWa[_k2],SNa[_k2];cnt=0
        for f in range(len(Q)):
            w=HS[f][:,None].copy()
            if w.max()<.02:continue
            for _ in range(3):w=np.maximum(w,A@w)
            for _ in range(3):w=.5*w+.5*(A@w)
            w=np.clip(w*1.3,0,1)*np.where(rim,.0,1.)[:,None];w[n0:]=0;y=Q[f].copy()
            for _ in range(160):y=y+w*(A@y-y)
            ii=np.where(w[:,0]>.02)[0];Sx=np.zeros_like(SV2);Sn=np.zeros_like(SV2)
            for c in range(4):j=SJ2[:,c];Sx+=SW2[:,c:c+1]*(np.einsum('vij,vj->vi',M[f,j,:,:3],SV2)+M[f,j,:,3]);Sn+=SW2[:,c:c+1]*np.einsum('vij,vj->vi',M[f,j,:,:3],SN2)
            Sn/=np.linalg.norm(Sn,axis=1,keepdims=True)+1e-9;tr=cKDTree(Sx)
            for _ in range(3):
                d,k=tr.query(y[ii]);h_=((y[ii]-Sx[k])*Sn[k]).sum(1);lift=np.clip(.005-h_,0,.04)*(d<.04)*np.minimum(1,w[ii,0]*3);y[ii]+=Sn[k]*lift[:,None]
            Q[f]=y;cnt+=len(ii)
        print('stretched shorts smoothed',cnt,'point-frames',end=' ')
for f in range(len(Q)):
    w=H[f][:,None].copy()
    for _ in range(4):w=.5*w+.5*(A@w)
    w=np.clip(w*1.3,0,1)*np.where(rim,.0,1.)[:,None]
    if w.max()<.02:continue
    y=Q[f].copy()
    for _ in range(70):y=y+w*(A@y-y)
    if os.environ.get('IRONUP')=='1':
        ii=np.where(w[:,0]>.02)[0];Sx=np.zeros_like(SV_);Sn=np.zeros_like(SV_)
        for c in range(4):j=SJ_[:,c];Sx+=SW_[:,c:c+1]*(np.einsum('vij,vj->vi',M[f,j,:,:3],SV_)+M[f,j,:,3]);Sn+=SW_[:,c:c+1]*np.einsum('vij,vj->vi',M[f,j,:,:3],SN_)
        Sn/=np.linalg.norm(Sn,axis=1,keepdims=True)+1e-9;tr=cKDTree(Sx)
        for _ in range(2):
            d,k=tr.query(y[ii]);h_=((y[ii]-Sx[k])*Sn[k]).sum(1);lift=np.clip(LIFT-h_,0,.03)*(d<.03)*np.minimum(1,w[ii,0]*3);y[ii]+=Sn[k]*lift[:,None];PUSH[0]+=int((lift>1e-4).sum())
    Q[f]=y
Q.astype('<f4').tofile(sys.argv[2]);print('lifted out of the body',PUSH[0],'point-frames')
