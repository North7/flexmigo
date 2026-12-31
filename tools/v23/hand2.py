# per-vertex finger weights on the shipped skin (MakeHuman weights, CC0), carried over by the closest point of the full mesh
import sys,json,pickle,numpy as np;sys.path[:0]=['v13','v11']
from lib import *
from scipy.spatial import cKDTree
_b=open(RD+'skin.bin','rb').read();_L={"count":66125,"p":[0,290849,8],"n":[290852,210572,4],"j":[501424,43712,4],"w":[545136,92619,4]}
V=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;NV=len(V)
F=np.asarray(mo.decode_index_buffer(396234,4,_b[637756:637756+346486])).reshape(-1).view('<u4').reshape(-1,3).astype(int)
z=np.load('v23/full.npz');P,Q,FW=z['P'],z['Q'],z['FW'];T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
hand=np.where((np.abs(V[:,0])>.19)&(V[:,1]<.93)&(V[:,1]>.70))[0]
tm=(np.abs(P[T[:,0],0])>.18)&(P[T[:,0],1]<.95)&(P[T[:,0],1]>.68);T=T[tm];cen=P[T].mean(1)
def closest(p,a,b,c):
    # closest point on triangles (vectorised, Ericson); returns barycentric weights
    ab,ac,ap=b-a,c-a,p-a;d1=(ab*ap).sum(-1);d2=(ac*ap).sum(-1);bp=p-b;d3=(ab*bp).sum(-1);d4=(ac*bp).sum(-1);cp=p-c;d5=(ab*cp).sum(-1);d6=(ac*cp).sum(-1)
    va=d3*d6-d5*d4;vb=d5*d2-d1*d6;vc=d1*d4-d3*d2;den=np.maximum(va+vb+vc,1e-30);v=vb/den;w=vc/den;u=1-v-w
    out=np.stack([u,v,w],-1)
    def st(m,val):out[m]=val[m]
    e=np.zeros_like(out)
    m=(vc<=0)&(d1>=0)&(d3<=0);t=d1/np.maximum(d1-d3,1e-30);e[...]=np.stack([1-t,t,0*t],-1);st(m,e)
    m=(vb<=0)&(d2>=0)&(d6<=0);t=d2/np.maximum(d2-d6,1e-30);e[...]=np.stack([1-t,0*t,t],-1);st(m,e)
    m=(va<=0)&(d4-d3>=0)&(d5-d6>=0);t=(d4-d3)/np.maximum((d4-d3)+(d5-d6),1e-30);e[...]=np.stack([0*t,1-t,t],-1);st(m,e)
    m=(d1<=0)&(d2<=0);e[...]=[1,0,0];st(m,e)
    m=(d3>=0)&(d4<=d3);e[...]=[0,1,0];st(m,e)
    m=(d6>=0)&(d5<=d6);e[...]=[0,0,1];st(m,e)
    return out
K=24;_,ti=cKDTree(cen).query(V[hand],k=K);tri=T[ti];p=V[hand][:,None,:];bc=closest(p,P[tri[...,0]],P[tri[...,1]],P[tri[...,2]]);cp=(bc[...,None]*P[tri]).sum(2);dd=np.linalg.norm(cp-p,axis=-1);k=dd.argmin(1);r=np.arange(len(hand))
print('hand verts',len(hand),'distance to the full surface mm: median %.3f p99 %.3f max %.3f'%tuple(np.quantile(dd[r,k],[.5,.99,1])*1e3))
fw=(bc[r,k][:,:,None]*FW[tri[r,k]]).sum(1).reshape(-1,2,5,3);side=(V[hand,0]<0).astype(int);fw=fw[r,side]
tot=fw.sum(2);o=np.argsort(-tot,1);d0,d1=o[:,0],o[:,1]
def q8(w):
    q=np.round(np.clip(w,0,1)*255).astype(int);return q
wa=fw[r,d0];wb=fw[r,d1];wa=np.where(tot[r,d0][:,None]>.004,wa,0);wb=np.where(tot[r,d1][:,None]>.02,wb,0)
qa,qb=q8(wa),q8(wb);over=qa.sum(1)+qb.sum(1)-255;qa[r,qa.argmax(1)]-=np.maximum(over,0)
keep=qa.sum(1)>0;idx=hand[keep];A=np.c_[qa[keep],side[keep]*5+d0[keep]+1].astype('u1');B=np.c_[qb[keep],np.where(qb[keep].sum(1)>0,side[keep]*5+d1[keep]+1,0)].astype('u1')
print('kept',len(idx),'per digit',np.bincount(A[:,3],minlength=11)[1:],'with a second digit',int((B[:,3]>0).sum()))
np.savez('v23/handw.npz',idx=idx,A=A,B=B,V=V,F=F)
blob=np.array([len(idx)],'<u4').tobytes()+idx.astype('<u4').tobytes()+A.tobytes()+B.tobytes();open(RD+'hand.bin','wb').write(blob);print('hand.bin',len(blob),'bytes')
