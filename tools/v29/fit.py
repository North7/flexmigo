# how the official 4.0 coordinates map onto our standing body: fitted on the left femur, then checked on other pieces
import sys,json,numpy as np,meshoptimizer as mo
from scipy.spatial import cKDTree
sys.path[:0]=['v29'];from bp4lib import *
SRC=sys.argv[1].rstrip('/')+'/';ELT=sys.argv[2]
K=json.load(open(SRC+'walk.json'));buf=open(SRC+'body.bin','rb').read();M=json.load(open('m.json'));T=table(ELT)
def rd(L,k):o,l,st=L[k];n=L['count'];return np.frombuffer(np.ascontiguousarray(mo.decode_vertex_buffer(n,st,buf[o:o+l])).tobytes(),'u1')[:n*st].reshape(n,st).copy()
P=np.concatenate([rd(L,'p').view('<i2').reshape(-1,4) for L in K['layers']]);X=P[:,:3]*1e-4;ID=P[:,3]
def ours(name):i=[k for k,m in enumerate(M) if m['name']==name];return X[np.isin(ID,i)],M[i[0]]
def sim(a,b):   # least-squares similarity a->b
    ca,cb=a.mean(0),b.mean(0);A=a-ca;Bm=b-cb;U,S,Vt=np.linalg.svd(A.T@Bm);d=np.sign(np.linalg.det(U@Vt));D=np.diag([1,1,d]);Rm=(U@D@Vt).T;s=(S*[1,1,d]).sum()/(A**2).sum();return s,Rm,cb-s*Rm@ca
o,m=ours('Left femur');print('ours',m['fma'],len(o),o.min(0).round(3),o.max(0).round(3));cand=T[m['fma']];print(cand)
best=None
for nm,fid in cand:
    v,f=obj(fid);print(fid,head(fid).get('English name'),len(v),v.min(0).round(1),v.max(0).round(1))
    for A0 in([[1,0,0],[0,0,1],[0,-1,0]],[[-1,0,0],[0,0,1],[0,1,0]],[[1,0,0],[0,0,1],[0,1,0]],[[-1,0,0],[0,0,1],[0,-1,0]]):
        A0=np.array(A0,float);s,Rm,t=.001,A0,None;y=v@(s*A0).T;t=o.mean(0)-y.mean(0)
        for it in range(40):
            y=s*v@Rm.T+t;d,j=cKDTree(y).query(o);s,Rm,t=sim(v[j],o)
        y=s*v@Rm.T+t;d=cKDTree(y).query(o)[0];print('   start',A0.ravel().astype(int).tolist(),'scale %.6f det %.0f  ours→theirs median %.2f mm p95 %.2f max %.2f'%(s,np.linalg.det(Rm),1e3*np.median(d),1e3*np.percentile(d,95),1e3*d.max()))
        if best is None or np.median(d)<best[0]:best=(np.median(d),s,Rm,t,fid)
_,s,Rm,t,fid=best;print('best',fid,'scale',s,'R',Rm.round(4).tolist(),'t',t.round(4));np.savez('v29/fit.npz',s=s,R=Rm,t=t)
for name in('Left tibia','Left humerus','Left scapula','Sacrum','Left rectus femoris','Left vastus lateralis','Left external oblique','Left serratus anterior','Left gluteus maximus','Left biceps brachii','Left hip bone','Fifth lumbar vertebra'):
    try:o,m=ours(name)
    except IndexError:print(name,'not ours');continue
    for nm,fid in T.get(m['fma'],[]):
        v,f=obj(fid);y=s*v@Rm.T+t;d=cKDTree(y).query(o)[0];print('%-24s %s %-8s %-28s raw %6d pts  ours %5d  ours→raw median %.2f mm p95 %.2f max %.2f'%(name,m['fma'],fid,nm[:28],len(v),len(o),1e3*np.median(d),1e3*np.percentile(d,95),1e3*d.max()))
