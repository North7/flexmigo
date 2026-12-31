# rest pose: how much of each body layer stands out of the see-through shell, before and after the swap
import sys,json,numpy as np,meshoptimizer as mo
from scipy.spatial import cKDTree
z=np.load('v17/shell.npz');V=z['V'];F=z['F'];a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);n=np.zeros_like(V)
for k in range(3):np.add.at(n,F[:,k],a)
n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;T=cKDTree(V)
def lay(SRC):
    K=json.load(open(SRC+'walk.json'));buf=open(SRC+'body.bin','rb').read();out=[]
    for L in K['layers']:
        o,l,st=L['p'];c=L['count'];out.append(np.frombuffer(np.ascontiguousarray(mo.decode_vertex_buffer(c,st,buf[o:o+l])).tobytes(),'<i2')[:c*4].reshape(c,4))
    return K,out
for nm,SRC in(('old',sys.argv[1]),('new',sys.argv[2])):
    K,Ls=lay(SRC);NAMES=[x[0] for x in K['names']]
    for li,p in enumerate(Ls):
        X=p[:,:3]*1e-4;d,i=T.query(X,k=3);e=((X[:,None]-V[i])*n[i]).sum(2).mean(1);tr=(X[:,1]<1.47)&(d[:,0]<.03)
        bad=tr&(e>-.002);ids,ct=np.unique(p[bad,3],return_counts=True)
        print(nm,'layer',li,len(p),'closer than 2 mm to the shell or outside: %.2f%%, furthest out %.1f mm'%(100*bad[tr].mean(),1e3*e[tr].max()),[(NAMES[k],int(c)) for k,c in sorted(zip(ids,ct),key=lambda t:-t[1])[:4]])
