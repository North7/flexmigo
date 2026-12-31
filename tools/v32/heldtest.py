import sys;m=sys.argv[1];sys.argv=['x'];sys.path[:0]=['v19','v31','v11'];from seen import *;from held import Held
exec(open('v32/root2.py').read().split("X=np.memmap")[0].split("import *\n",1)[1].replace("m=sys.argv[1]",""),globals()) if 0 else None
G=np.load('v19/hang.npz');x0=G['X'];GW=G['GW'];GR=G['GR'];T0=G['T'];n0a=int(G['n0']);row=[l.split() for l in open('v19/moves.txt') if l.split()[0]==m][0];N,lead=int(row[1]),int(row[3]);K=dict(a.split('=') for a in row[5:] if not a.startswith('sim:'));f=lambda k,d=0.:float(K.get(k,d))
bn=np.zeros_like(x0);c=np.cross(x0[T0[:,1]]-x0[T0[:,0]],x0[T0[:,2]]-x0[T0[:,0]]);[np.add.at(bn,T0[:,j],c) for j in range(3)];bn/=np.linalg.norm(bn,axis=1,keepdims=True)+1e-12
arm=GW[:,[8,9,10,11,17,18,19,20]].sum(1);i=np.arange(nA);pin=np.zeros(nA,bool)
if f('back'):pin|=(bn[:,2]<-.45)&(np.abs(x0[:,0])<.17)&(x0[:,1]>f('b0',.8))&(x0[:,1]<f('b1',1.42))&(arm<.5)&(i>=n0a)
if f('ride')>1:pin|=(x0[:,1]<f('hy',1.))&(x0[:,2]>0)&(arm<.5)&(i>=n0a)
if f('front'):pin|=(bn[:,2]>.5)&(np.abs(x0[:,0])<.19)&(x0[:,1]>.6)&(x0[:,1]<1.36)&(arm<.5)&(i>=n0a)
q_=np.where(pin)[0]
if not len(q_):sys.exit()
M=np.load('v19/sim/track_%s.npz'%m)['M'];H=Held(np.array(x0[q_],float),M[0],SV,SJ,SW,SF,posed);tr=H.tr
def dep(x,Mk):
    y=posed(Mk,SV,SJ,SW);sn=nrm(y);d,j=cKDTree(y[tr]).query(x);j=tr[j];s=((x-y[j])*sn[j]).sum(1);s[d>.06]=.02;return s
for k in(0,lead,lead+N//2):
    b=np.einsum('vb,bij->vij',GW[q_],M[k]);old=np.einsum('vij,vj->vi',b[:,:,:3],GR[q_])+b[:,:,3];a=dep(old,M[k]);nw=H(M[k]);z=dep(nw,M[k])
    e=np.linalg.norm(nw-old,axis=1)*1e3
    print('%-9s f%3d held %4d | on the bones: %3d inside, worst %.0f mm | on the skin: %3d inside, worst %.0f mm | moved median %.0f max %.0f mm'%(m,k,len(q_),(a<-.002).sum(),a.min()*1e3,(z<-.002).sum(),z.min()*1e3,np.median(e),e.max()))
