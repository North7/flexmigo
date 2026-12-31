# put sewn shorts + tee together, let them hang, then follow a movement. python v18/dress.py settle | <walk|squat>
import sys,os;sys.path[:0]=['v18','v11'];from sew import *;from kp import posed
def pack(out,X,T,l,w,GWl,E,L,ec,q,K,bc,n0,nt0,bodies,pins,sel):
    k,bt=sel;h=open('v18/%s.in'%(out+TG),'wb');h.write(np.array([len(X),len(E),len(q),len(T),len(k),len(bt),len(pins),n0,nt0,0],'<i4').tobytes());lb=lambda G:np.stack([G[:,j].sum(1) for j in LIMB],1).astype('<f4')
    for a,t in((X,'<f4'),(w,'<f4'),(GWl,'<f4'),(T,'<i4'),(E,'<i4'),(L,'<f4'),(ec,'<f4'),(q,'<i4'),(K,'<f4'),(bc,'<f4'),(lb(full[k]),'<f4'),(bt,'<i4')):h.write(np.ascontiguousarray(a).astype(t).tobytes())
    for b,p in zip(bodies,pins):h.write(b.astype('<f4').tobytes());h.write(p.astype('<f4').tobytes())
    h.close()
def sel():
    keep=(V[:,1]>.38)&(full[:,LIMB[0][2:]+LIMB[1][2:]].sum(1)<.95);ix=-np.ones(len(V),int);k=np.where(keep)[0];ix[k]=np.arange(len(k));bt=ix[F];return k,bt[(bt>=0).all(1)]
def load():
    a,b=[dict(np.load('v18/weld_%s.npz'%g)) for g in('Shorts','Tee')];n0,nt0=len(a['X']),len(a['T']);T=np.r_[a['T'],b['T']+n0];l=np.r_[a['l'],b['l']];va=np.r_[a['va'],b['va']];X=np.r_[a['X'],b['X']];lab=np.r_[a['lab'],b['lab']];n=len(X)
    seam=np.r_[a['seam'],b['seam']];wb=np.zeros(n,bool);wb[:n0]=a['part']<2
    e=np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1);u,c=np.unique(e,axis=0,return_counts=True);rim=np.zeros(n,bool);rim[u[c==1]]=1
    near=np.zeros(n)
    for s in(slice(0,n0),slice(n0,n)):near[s]=cKDTree(X[s][rim[s]]).query(X[s])[0]
    hem=near<.016;w=1/(.17*np.maximum(va,1e-5)*np.where(hem,2.,1.))
    Bm=lambda q:np.where(q<n0,BS,BT).mean(1)*np.where(hem[q].mean(1)>.7,4,1);U,EL,ct,q,K,bc=bend(T,l,Bm);ec=np.full(len(U),1/KS)
    return X,T,l,w,lab,U,EL,ec,q,K,bc,n0,nt0,near,wb,seam
TG=os.environ.get('TG','');BT,BS,KS=float(os.environ.get('BT',5e-6)),float(os.environ.get('BS',1.6e-5)),float(os.environ.get('KS',200))
def weights(X,T,n0):
    kd=cKDTree(A);d,i=kd.query(X,k=8);w=np.exp(-(d-d[:,:1])**2/.01**2);w/=w.sum(1,keepdims=True);g=np.einsum('vk,vkb->vb',w,full[i]);e=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0);dg=np.bincount(e.ravel(),minlength=len(X))[:,None]
    for _ in range(40):s=np.zeros_like(g);np.add.at(s,e[:,0],g[e[:,1]]);np.add.at(s,e[:,1],g[e[:,0]]);g=.5*g+.5*s/dg
    return g
MA=z['MA']
if __name__=='__main__':
    a=sys.argv[1];X,T,l,w,lab,U,EL,ec,q,K,bc,n0,nt0,near,wb,seam=load();k,bt=S_=sel()
    if a=='settle':
        w=w.copy();w[wb]=0;N=100;pack('settle',X,T,l,w,lab,U,EL,ec,q,K,bc,n0,nt0,[A[k]]*N,[X]*N,S_);r=subprocess.run(['v18/clothsim','v18/settle.in','v18/settle.out','bdamp=.08','self=.005','mu=.3','drag=2.5'],capture_output=True,text=True);print(r.stdout[-120:],r.stderr[-200:]);os.remove('v18/settle.in')
        x=np.memmap('v18/settle.out','<f4','r').reshape(-1,len(X),3)[-1].astype(float);g=weights(x,T,n0);b=np.einsum('vb,bij->vij',g,MA);GR=np.einsum('vij,vj->vi',np.linalg.inv(b[:,:,:3]),x-b[:,:,3]);np.savez('v18/hang.npz',X=x,T=T,GW=g,GR=GR,n0=n0,nt0=nt0,rim=near,seam=seam,wb=wb)
        L=np.linalg.norm(x[U[:,0]]-x[U[:,1]],axis=1)/EL;print('stretch',np.quantile(L,[.01,.5,.99,1]).round(3),'neck top',x[n0:,1].max().round(3),'tee hem',x[n0:,1].min().round(3),'shorts',x[:n0,1].min().round(3),x[:n0,1].max().round(3))
        for i,s in enumerate((slice(0,n0),slice(n0,None))):np.savez('v18/hang_%d.npz'%i,X=x[s],T=(T[:nt0] if i==0 else T[nt0:]-n0))
    else:
        H=np.load('v18/hang.npz');x,GW,GR=H['X'],H['GW'],H['GR'];p='v11/sim/track_%s.npz'%a;M=np.load(p if os.path.exists(p) else 'v9/track_%s.npz'%a)['M']
        if M.shape[1]<25:M=np.concatenate([M,np.repeat(M[:,1:2],25-M.shape[1],1)],1)
        w=w.copy();w[wb]=0;lb=np.stack([GW[:,j].sum(1) for j in LIMB],1);VK=V[k];pins=[];B=[]
        for m_ in M:
            B.append(posed(m_,VK,J[k].astype(int),W[k]));b=np.einsum('vb,bij->vij',GW,m_);pins.append(np.einsum('vij,vj->vi',b[:,:,:3],GR)+b[:,:,3])
        pack(a,x,T,l,w,lb,U,EL,ec,q,K,bc,n0,nt0,B,pins,S_);np.savez('v18/%s_track.npz'%a,M=M);print(a,'frames',len(M),'verts',len(x),flush=True);r=subprocess.run(['v18/clothsim','v18/%s.in'%(a+TG),'v18/%s.out'%(a+TG),'bdamp=.05','self=.006']+sys.argv[2:],capture_output=True,text=True);print(r.stdout[-200:],r.stderr[-200:]);os.remove('v18/%s.in'%(a+TG))
