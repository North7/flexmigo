import sys,numpy as np;sys.path.insert(0,'v11');from kp import posed;from scipy.spatial import cKDTree
z=np.load('v11/body.npz');V,J,W,F=z['V'],z['J'],z['W'],z['F'];g=lambda js:(W*np.isin(J,js)).sum(1)
t=np.where((g([8,9,10,11,17,18,19,20])<.05)&(V[:,1]>.80))[0];A={'R':np.where(g([10,11])>.9)[0][::3],'L':np.where(g([19,20])>.9)[0][::3]}
rows={l.split()[0]:l.split() for l in open('v19/moves.txt')}
for m in sys.argv[1:]:
    M=np.load('v19/sim/track_%s.npz'%m)['M'];N,lead=int(rows[m][1]),int(rows[m][3]);o=[]
    for f in (np.linspace(0,lead,13) if 'LEAD' in __import__('os').environ else np.linspace(lead,min(len(M)-1,lead+N),9)).astype(int):
        y=posed(M[f],V,J.astype(int),W);c=np.cross(y[F[:,1]]-y[F[:,0]],y[F[:,2]]-y[F[:,0]]);n=np.zeros_like(y);[np.add.at(n,F[:,k],c) for k in range(3)];n/=np.linalg.norm(n,axis=1,keepdims=True);tr=cKDTree(y[t]);r=[]
        for i in A.values():
            d,j=tr.query(y[i],distance_upper_bound=.08);k=np.isfinite(d);s=((y[i][k]-y[t[j[k]]])*n[t[j[k]]]).sum(1) if k.any() else np.zeros(1);r+=[s.min()*1000,(s<-.006).sum()]
        # the two forearms against each other
        a,b=A.values();q=cKDTree(y[a]);d,j=q.query(y[b],distance_upper_bound=.05);k=np.isfinite(d);s=((y[b][k]-y[a[j[k]]])*n[a[j[k]]]).sum(1) if k.any() else np.zeros(1);r+=[s.min()*1000,(s<-.006).sum()];o.append(r)
    o=np.array(o);print(o[:,[0,2,4]].round().T if 'LEAD' in __import__('os').environ else '');w=[o[:,0].min(),o[:,1].max(),o[:,2].min(),o[:,3].max(),o[:,4].min(),o[:,5].max()]
    if 1:print(m,'R in body mm %.0f pts %d | L %.0f %d | arm-arm %.0f %d'%tuple(w))
