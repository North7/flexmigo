# one movement on the sewn clothes. python v19/sim.py <move> [key=val ...]   -> v19/sim/<move>.out (ironed)
import sys,os,subprocess,time;os.environ.update(BT='1.3e-5',BS='2.2e-5');A_=sys.argv[:];sys.argv=['x','none'];sys.path[:0]=['v18','v11']
from dress import *
def main():
    m=A_[1];row=[l.split() for l in open('v19/moves.txt') if l.split()[0]==m][0];te=float(row[4]);ar=row[5:]+A_[2:];S=[a[4:] for a in ar if a.startswith('sim:')];K=dict(a.split('=') for a in ar if not a.startswith('sim:'));tag=K.pop('tag','');f=lambda k,d=0.:float(K.get(k,d));t0=time.time()
    X,T,l,w,lab,U,EL,ec,q,Kb,bc,n0,nt0,near,wb,seam=load();k,bt=S_=sel();H=np.load('v19/hang.npz');x,GW,GR=H['X'],H['GW'],H['GR'];assert len(x)==len(X);n=len(x);M=np.load('v19/sim/track_%s.npz'%m)['M']
    if 'n' in K:M=M[:int(f('n'))]
    w=w.copy();w[wb]=0;arm=GW[:,LIMB[0]+LIMB[1]].sum(1);bn=np.zeros((n,3));c=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]);[np.add.at(bn,T[:,j],c) for j in range(3)];bn/=np.linalg.norm(bn,axis=1,keepdims=True)+1e-12;i=np.arange(n)
    if f('ride'):   # deep hip bend: the shorts are carried by the body; 2 also carries the front hem of the shirt
        r=i<n0
        if f('ride')>1:r|=(x[:,1]<f('hy',1.))&(x[:,2]>0)&(arm<.5)
        w[r]=0
    if f('front'):w[(bn[:,2]>.5)&(np.abs(x[:,0])<.19)&(x[:,1]>.60)&(x[:,1]<1.36)&(arm<.5)]=0
    if f('back'):b=(bn[:,2]<-.45)&(np.abs(x[:,0])<.17)&(x[:,1]>f('b0',.80))&(x[:,1]<f('b1',1.42))&(arm<.5);w[b&((i>=n0)|(x[:,1]>f('sb',.8)))]=0
    lb=np.stack([GW[:,j].sum(1) for j in LIMB],1);pins=[];B=[]
    # small=15+16: these bones' skin is drawn in towards the first one's joint, so the cloth does not feel it (the tree pose: the lifted foot presses on the other thigh through the shorts; left as it is, the cloth is pushed out over the foot and the foot ends up inside the shorts)
    sg_=[[int(v) for v in g_.split('+')] for g_ in K.pop('small','').split('/') if g_];sv=[]   # several groups: small=9+10+11/18+19+20
    for sb in sg_:Jk=J[k].astype(int);sv.append((sb[0],np.where((W[k]*np.isin(Jk,sb)).sum(1)>.5)[0]));print('collider drawn in:',len(sv[-1][1]),'points of bones',sb)
    hp=np.where((w==0)&(i>=n0))[0]   # the shirt where it is held against the body rides on the skin (v19/held.py), not on the bones: on the bones it sank up to 48 mm into the body and stayed there
    if len(hp):
        sys.path.insert(0,'v19');from held import Held;z_=np.load('v11/body.npz');HD=Held(np.array(x[hp],float),M[0],z_['V'],z_['J'].astype(int),z_['W'],z_['F'],posed)
    for m_ in M:
        B.append(posed(m_,V[k],J[k].astype(int),W[k]))
        for b0,vi_ in sv:c=m_[b0][:,:3]@__import__("kp").C[b0]+m_[b0][:,3];B[-1][vi_]=c+.12*(B[-1][vi_]-c)
        b=np.einsum('vb,bij->vij',GW,m_);pins.append(np.einsum('vij,vj->vi',b[:,:,:3],GR)+b[:,:,3])
        if len(hp):pins[-1][hp]=HD(m_)
    o='v19/sim/'+m+tag;pack(m+tag,x,T,l,w,lb,U,EL,ec,q,Kb,bc,n0,nt0,B,pins,S_) if 0 else None
    import dress;dress.out=m;h=open(o+'.in','wb');h.write(np.array([n,len(U),len(q),len(T),len(k),len(bt),len(M),n0,nt0,0],'<i4').tobytes());g=lambda G:np.stack([G[:,j].sum(1) for j in LIMB],1)
    for a,t in((x,'<f4'),(w,'<f4'),(lb,'<f4'),(T,'<i4'),(U,'<i4'),(EL,'<f4'),(ec,'<f4'),(q,'<i4'),(Kb,'<f4'),(bc,'<f4'),(g(full[k]),'<f4'),(bt,'<i4')):h.write(np.ascontiguousarray(a).astype(t).tobytes())
    for b,p in zip(B,pins):h.write(b.astype('<f4').tobytes());h.write(p.astype('<f4').tobytes())
    h.close();del B,pins;r=subprocess.run(['v19/clothsim',o+'.in',o+'.raw','bdamp=.12','self=.006','mu=.1']+(['tether=%g'%te] if te else [])+S,capture_output=True,text=True);os.remove(o+'.in');print(m+tag,'frames',len(M),'pinned',int((w==0).sum()),'sim s',round(time.time()-t0),r.stderr[-200:],flush=True)
    (os.path.exists(o+'.out') and os.remove(o+'.out'))   # never leave an older run where the packing would take it for this one
    r=subprocess.run(['v/bin/python','v19/iron.py',o+'.raw',o+'.out',m],capture_output=True,text=True);print(r.stdout[-200:],r.stderr[-300:]);assert r.returncode==0,'IRON FAILED';print('DONE',m+tag,round(time.time()-t0),'s')
main()
