# the solver saw a skin that is up to a few mm off the fine one: carry that same difference over to the cloth lying on it. lift.py <P> <move> <tag> <skin npy>
import sys,numpy as np;from scipy.spatial import cKDTree
P,m,tag,sk=sys.argv[1:5];O=P+'/dl/root/out/';z=np.load(O+m+'_drive.npz');S=z['S'];F=np.load(O+'tri_old.npy');B=np.load(O+tag+'_body.npy');N=np.load(O+sk);n=min(len(B),len(N))
def nrm(V,F):
    f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);v=np.zeros_like(V)
    for k in range(3):np.add.at(v,F[:,k],f)
    return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-15)
C={k:np.load(O+'%s_%s.npy'%(tag,k)).astype(float) for k in('shorts','shirt')};T={k:np.load(O+'tri_%s.npy'%k) for k in C};u=np.unique(S);worst=[]
for i in range(n):
    b=B[i].astype(float);s=N[i].astype(float);nb=nrm(b,S)[u];b=b[u];ns=nrm(s,F);t=cKDTree(b);ts=cKDTree(s)
    for k in C:
        x=C[k][i];d,j=ts.query(x,k=16);w=np.exp(-(d/.006)**2)+1e-12;w/=w.sum(1,keepdims=True)
        dj,jj=t.query(s[j].reshape(-1,3));e=((s[j].reshape(-1,3)-b[jj])*nb[jj]).sum(1).reshape(j.shape);e=np.clip(e,0,.006);near=np.exp(-(d[:,0]/.012)**2)   # fades away from the skin
        g=(w*np.maximum(e,0)).sum(1)*near;nn=(w[:,:,None]*ns[j]).sum(1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
        E=np.concatenate([T[k][:,[0,1]],T[k][:,[1,2]],T[k][:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);c=np.bincount(E[:,0],minlength=len(x))
        D=g[:,None]*nn
        for _ in range(2):D=.5*D+.5*np.stack([np.bincount(E[:,0],D[E[:,1],a],len(x)) for a in range(3)],1)/c[:,None]
        C[k][i]=x+D;worst.append(np.linalg.norm(D,axis=1).max())
for k in C:np.save(O+'%sL_%s.npy'%(tag,k),C[k].astype('f4'));np.save(O+'tri_%s.npy'%k,T[k])
print('largest lift mm',max(worst)*1e3,'frames',n)
