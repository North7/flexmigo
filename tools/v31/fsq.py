# front rack from the bottom up: where a bar can lie on the front of the shoulders (skin + shirt), him and her.
import sys,io,contextlib;sys.path[:0]=['v31','v30','v22','v21','v14','v11','.']
with contextlib.redirect_stdout(io.StringIO()):
    from up22 import *
    import femlib
WK="$FLEXMIGO/walker/";K,FJ,FR_,fo,_,Sk=femlib.load(WK)
C0=np.array(K['c0']);C1=np.array(FJ['c1']);SF=np.array(FJ['s']);w_=Sk['W']/Sk['W'].sum(1,keepdims=True);J=Sk['J'];XF=FR_[fo[0]:fo[1]]*1e-4;XM=Sk['P'];BNK=K['bones'];ix=BNK.index
FOREB=[ix(n+s) for s in'LR' for n in('ulna','rad','hand')];fore=(w_*np.isin(J,FOREB)).sum(1);UP=(fore<.02)&(XM[:,1]>1.2)&(XM[:,1]<1.6)&(np.abs(XM[:,0])<.30)
TREE=[[1,0],[2,1],[21,1],[22,21],[8,22],[9,8],[10,9],[11,10],[23,1],[24,23],[17,24],[18,17],[19,18],[20,19]]
def bones(f):R=np.array([f[b][0] if b in f else np.eye(3) for b in BNK]);P=np.array([f[b][1] if b in f else C0[i] for i,b in enumerate(BNK)]);return R,P
def her(R,P):   # her joints with the same turns, hung from the chest
    Q=P.copy();Q[1]=P[1]
    for i,p in TREE[1:]:Q[i]=R[p]@(C1[i]-C1[p])+Q[p]
    return Q
def skinp(R,P,X,C,m):j=J[m];w=w_[m];return np.einsum('vk,vkij,vkj->vi',w,R[j],X[m][:,None]-C[j])+np.einsum('vk,vkj->vj',w,P[j])
E0=np.degrees(np.arccos(un(C['ulnaL']-C['humL'])@un(C['handL']-C['ulnaL'])))
def fold(d,pole,bend):p=un(pole-(pole@d)*d);a=rad(bend+E0);return np.cos(a)*d-np.sin(a)*p
def table(p,ys,r=.0145,cloth=.0045):   # nearest the bar's middle may come to the body from the front at each height
    o=[]
    for y in ys:
        dy=p[:,1]-y;m=np.abs(dy)<r+cloth;z=p[m,2]+np.sqrt((r+cloth)**2-dy[m]**2);i=np.argmax(z);o.append((round(float(z[i])*1e3),round(float(p[m][i,0])*1e3)))
    return o
def armpose(d,f,prot,elev,lift,hand=None):
    b=B();b.body(C['pelvis'],IN,IN,IN)
    b.both(lambda Sh:Sh+un(d)*LA+un(f)*LF,un(d)-un(f),palm=True,t=V3(1,0,0) if hand is None else None,hand=hand,prot=prot,elev=elev);return b
if __name__=='__main__':
    ys=np.arange(1.38,1.485,.01);print('heights',ys.round(2).tolist())
    for lift,pr,el in((20,20,10),(50,20,10),(65,20,10),(80,20,10),(65,20,20),(65,30,20),(65,5,10)):
        a=rad(lift);d=V3(.03,-np.cos(a),np.sin(a));b=armpose(d,fold(d,V3(0,-1,.6),135),pr,el,lift);R,P=bones(b.f);print('lift %d prot %d elev %d shoulder'%(lift,pr,el),b.f['humL'][1].round(3).tolist())
        print('   him',table(skinp(R,P,XM,C0,UP),ys));print('   her',table(skinp(R,her(R,P),XF,C1,UP),ys),'chest her',C1[1].round(3).tolist(),'shoulder',her(R,P)[ix('humL')].round(3).tolist())
