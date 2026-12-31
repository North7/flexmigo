# the skin as an elastic sheet: every patch keeps its rest shape as well as it can (as-rigid-as-possible), started from the bone-carried pose, held only where one bone rules. does the armpit still fold?  python v32/elastic.py <move> <t>
import sys;m,t=sys.argv[1],float(sys.argv[2]);sys.argv=['x'];sys.path[:0]=['v31','v11'];from seen import *;import scipy.sparse as sp,scipy.sparse.linalg as sl,time
row=[l.split() for l in open('v19/moves.txt') if l.split()[0]==m][0];M=np.load('v19/sim/track_%s.npz'%m)['M'];k=int(row[3])+int(float(row[1])*t);y=posed(M[k],SV,SJ,SW)
Wd=np.zeros((len(SV),25));np.add.at(Wd,(np.arange(len(SV))[:,None],SJ),SW);c=lambda y:np.cross(y[SF[:,1]]-y[SF[:,0]],y[SF[:,2]]-y[SF[:,0]]);n0_=c(SV)
def flipped(y):b=np.einsum('tb,bij->tij',Wd[SF].mean(1),M[k][:25,:,:3]);n1=c(y);bad=(n1*np.einsum('tij,tj->ti',b,n0_)).sum(1)<0;return bad,np.linalg.norm(n1[bad],axis=1).sum()/2*1e4
b0,a0=flipped(y);r=SV
reg=(np.abs(r[:,0])>.03)&(np.abs(r[:,0])<.30)&(r[:,1]>1.15)&(r[:,1]<1.58)
_,w_=np.unique(SV.round(6),axis=0,return_inverse=True);w_=w_.ravel();nw=w_.max()+1;F=w_[SF];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])];Rv=np.zeros((nw,3));Rv[w_]=SV;Yv=np.zeros((nw,3));Yv[w_]=y;rg=np.zeros(nw,bool);rg[w_]=reg
E=np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),axis=0);E=E[rg[E].any(1)];I=np.r_[E[:,0],E[:,1]];J=np.r_[E[:,1],E[:,0]];fr=np.where(rg)[0];mp_=-np.ones(nw,int);mp_[fr]=np.arange(len(fr))
L=sp.csr_matrix((np.ones(len(I)),(I,J)),(nw,nw));D_=np.asarray(L.sum(1)).ravel();Lp=(sp.diags(D_)-L).tocsr();K=Lp[fr][:,fr];KB=Lp[fr];S=sl.splu(sp.csc_matrix(K));e0=Rv[I]-Rv[J];t0=time.time();x=Yv.copy()
fx=~rg
for it in range(60):
    C=np.zeros((nw,3,3));np.add.at(C,I,np.einsum('ei,ej->eij',x[I]-x[J],e0));u,s,vt=np.linalg.svd(C);d=np.sign(np.linalg.det(u@vt));u[:,:,2]*=d[:,None];Rr=u@vt
    b=np.zeros((nw,3));np.add.at(b,I,.5*np.einsum('eij,ej->ei',Rr[I]+Rr[J],e0));z=x.copy();z[fr]=0;x[fr]=S.solve(b[fr]-KB@z)
yy=y.copy();yy[reg]=x[w_][reg];b1,a1=flipped(yy)
st=lambda y:np.percentile(np.linalg.norm(y[SF[:,0]]-y[SF[:,1]],axis=1)[reg[SF].all(1)]/np.maximum(1e-5,np.linalg.norm(SV[SF[:,0]]-SV[SF[:,1]],axis=1)[reg[SF].all(1)]),[2,50,98]).round(2)
print('%s t=%.2f turned over: bones only %d tri %.0f cm2 -> elastic %d tri %.0f cm2 | stretch 2/50/98%%: %s -> %s | moved mm median %.0f 95%% %.0f | %.0f s'%(m,t,b0.sum(),a0,b1.sum(),a1,st(y),st(yy),*np.percentile(np.linalg.norm(yy-y,axis=1)[reg]*1e3,[50,95]),time.time()-t0))
