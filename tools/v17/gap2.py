# how far the shell stands off the muscles, by region, in the standing body
import sys;sys.path[:0]=['v13'];from lib import *
K,buf,P,ID,J,W,N,T,cn=load()
z=np.load('v17/shell.npz');V=z['V'];F=z['F'];nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);vn=np.zeros_like(V)
for k in range(3):np.add.at(vn,F[:,k],nn)
vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-12
print(P.shape,P.min(0),P.max(0),V.min(0),V.max(0))
d,j=cKDTree(P).query(V);k,i=cKDTree(V).query(P);out=((P-V[i])*vn[i]).sum(1)
dj=J[np.arange(len(J)),W.argmax(1)];db=z['J'][np.arange(len(V)),z['W'][:].argmax(1)]
for b,n in enumerate(K['bones']):
    a=db==b;c=dj==b
    if a.any() and c.any():print('%-8s gap mm median %5.1f p90 %5.1f max %5.1f | muscle outside mm p95 %5.1f max %5.1f share %.0f%%'%(n,*(1e3*np.percentile(d[a],[50,90,100])),1e3*np.percentile(out[c],95),1e3*out[c].max(),100*(out[c]>.001).mean()))
