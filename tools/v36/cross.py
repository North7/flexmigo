# every edge that passes through a triangle, among body skin, shorts, shirt. cross.find(X parts) -> list
import numpy as np;from scipy.spatial import cKDTree
def edges(T):return np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0)
def hits(Xe,E,Xt,T,same):
    a,b=Xe[E[:,0]],Xe[E[:,1]];tc=Xt[T].mean(1);tr=np.linalg.norm(Xt[T]-tc[:,None],axis=2).max(1);er=np.linalg.norm(b-a,axis=1)/2;big=tr>np.quantile(tr,.999)*1.0
    t=cKDTree(tc);L=t.query_ball_point((a+b)/2,er+tr.max());n=np.array([len(l) for l in L]);ei=np.repeat(np.arange(len(E)),n);ti=np.concatenate([np.array(l,int) for l in L if len(l)]) if n.sum() else np.zeros(0,int)
    if same:
        k=~((E[ei][:,:,None]==T[ti][:,None,:]).any((1,2)));ei,ti=ei[k],ti[k]
    p,d=a[ei],(b-a)[ei];v0,v1,v2=[Xt[T[ti,k]] for k in range(3)];e1,e2=v1-v0,v2-v0;h=np.cross(d,e2);de=(e1*h).sum(1);ok=np.abs(de)>1e-18;f=1/np.where(ok,de,1);s=p-v0;u=f*(s*h).sum(1);q=np.cross(s,e1);v=f*(d*q).sum(1);t_=f*(e2*q).sum(1);m=ok&(u>=0)&(v>=0)&(u+v<=1)&(t_>=0)&(t_<=1);return np.c_[ei[m],ti[m]]
if __name__=='__main__':
    import sys;O=sys.argv[1]+'/dl/root/out/';z=np.load(O+'bsquat_drive.npz');c=np.load(O+'cloth0.npz');X,S=z['X'],z['S'];n0,nt=int(c['n0']),int(c['nt0']);x=c['X'];P={'body':(X,S),'shorts':(x[:n0],c['T'][:nt]),'shirt':(x[n0:],c['T'][nt:]-n0)}
    for a in P:
        for b in P:
            if a=='body'==b:continue
            h=hits(P[a][0],edges(P[a][1]),P[b][0],P[b][1],a==b)
            if len(h):
                m=P[a][0][edges(P[a][1])[h[:,0]]].mean(1);print(a,'edges through',b,len(h),'places',np.unique(m.round(1),axis=0)[:8].tolist())
