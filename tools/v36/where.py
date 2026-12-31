# which pinned surface pieces are driven through each other. where.py <drive>
import sys,numpy as np;from scipy.spatial import cKDTree
O=sys.argv[1];z=np.load(O);X,S,Y,ip,kind=[z[k] for k in('X','S','Y','ip','kind')];pos=-np.ones(len(X),int);pos[ip]=np.arange(len(ip));f=S[(pos[S]>=0).all(1)];print('surface faces pinned whole',len(f),'of',len(S))
rest=X[f].mean(1);nr=lambda V:(lambda c:c/np.linalg.norm(c,axis=1,keepdims=True))(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]))
for k in range(0,len(Y),4):
    V=Y[k][pos[f]];c=V.mean(1);n=nr(V);t=cKDTree(c);pr=t.query_pairs(.012,output_type='ndarray');far=np.linalg.norm(rest[pr[:,0]]-rest[pr[:,1]],axis=1)>.03;pr=pr[far];d=((c[pr[:,1]]-c[pr[:,0]])*n[pr[:,0]]).sum(1);b=pr[(d<0)&((n[pr[:,0]]*n[pr[:,1]]).sum(1)<0)]
    print(k,'close pairs',len(pr),'through',len(b),np.round(np.unique(np.round(rest[b[:,0]]/.05)*.05,axis=0)[:6],2).tolist() if len(b) else '')
