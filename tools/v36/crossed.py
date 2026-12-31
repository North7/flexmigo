# skin through skin in a fold, near a joint. crossed.py <check npz>
import sys;sys.path.insert(0,'../ppf/t');import numpy as np;from scipy.spatial import cKDTree;from flips import graph,turned,part,iron,settle
z=np.load(sys.argv[1]);ix,p=z['ix'],z['p'];A=graph(ix,len(p))
def hits(X,sel):
    T=ix[sel];c=X[T].mean(1);t=cKDTree(c);E=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0);a,b=X[E[:,0]],X[E[:,1]];m=(a+b)/2;d,j=t.query(m,k=24);H=np.zeros(len(E),bool);dep=0
    for q in range(24):
        t0=T[j[:,q]];sh=(t0[:,:,None]==E[:,None,:]).any((1,2));P0,P1,P2=X[t0[:,0]],X[t0[:,1]],X[t0[:,2]];dr=b-a;e1,e2=P1-P0,P2-P0;h=np.cross(dr,e2);D=(e1*h).sum(1);D=np.where(abs(D)<1e-18,1e-18,D);s=a-P0;u=(s*h).sum(1)/D;qv=np.cross(s,e1);v=(dr*qv).sum(1)/D;w=(e2*qv).sum(1)/D;H|=~sh&(u>0)&(v>0)&(u+v<1)&(w>0)&(w<1)
    return E[H]
for nm in('skin','skinp'):
    for i in(0,7):
        X=z[nm][i].astype(float)
        if len(sys.argv)>2:t0=__import__('time').time();Y=settle((X,ix,A,p,np.zeros(len(p))));print('moved most mm %.1f'%(np.linalg.norm(Y-X,axis=1).max()*1e3),'s %.1f'%(__import__('time').time()-t0));X=Y
        for lab,c,r in(('elbow L',[.213,1.125,-.01],.1),('knee L',[.09,.5,0],.13)):
            pt=p[ix].mean(1);sel=np.linalg.norm(pt-np.array(c)*(1),axis=1)<r;e=hits(X,sel);t=turned(X,ix,A)&sel;q=np.unique(e);print(nm,'t %.2f'%z['tk'][i],lab,'tris',sel.sum(),'edges through skin',len(e),'turned',t.sum(),'at',p[q].mean(0).round(3) if len(q) else '','edge mm %.1f'%(np.linalg.norm(p[ix[sel][:,0]]-p[ix[sel][:,1]],axis=1).mean()*1e3))
