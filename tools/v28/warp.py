# The trunk muscles that release 4.0 of BodyParts3D lacks, taken from release 3.0 and carried onto our body (2026-12-31; they replace the pieces that came from Z-Anatomy).
# The two releases hold the same man in slightly different postures (one affine map leaves the trunk bones 5 to 16 mm off), so every bone both have gives its own rigid move
# (fitted by nearest points), and a muscle point takes the moves of the bones around it, weighted by how near they are. Left side only: the right is its mirror, as in the rest of the body.
# python -I v28/warp.py <zip of release 3.0>  -> v28/new.npz  (per muscle: V in metres in our frame, F)
import sys,json,numpy as np;sys.path[:0]=['v28','v13','v11','.']
from align import obj,names,Z
from scipy.spatial import cKDTree
import lib
K,buf,P,ID,J,W,N,T,cn=lib.load();M=json.load(open('m.json'));assert [m['name'] for m in M]==[n[0] for n in K['names']]
g=np.load('v28/align.npz');A0,t0=g['A'],g['t']
WANT={'Left latissimus dorsi':'FMA13359','Left rectus abdominis':'FMA13378','Left internal oblique':'FMA13893','Left transversus abdominis':'FMA22345','Left quadratus lumborum':'FMA22349','Left multifidus':'FMA22879'}
trunk=lambda m:m.get('tissue')=='bone' and m['side']!='right' and m.get('fma') in names and any(k in m['name'].lower() for k in('rib','vertebra','sacrum','hip bone','scapula','clavicle','humerus','sternum','manubrium','xiphoid','coccyx','femur'))
def weld(v,f):
    u,inv=np.unique(np.round(v,3),axis=0,return_inverse=True);f=inv[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];return u,f
def kabsch(a,b):   # rigid (with one scale) taking a onto b
    ca,cb=a.mean(0),b.mean(0);H=(a-ca).T@(b-cb);U,S,Vt=np.linalg.svd(H);d=np.sign(np.linalg.det(Vt.T@U.T));R=Vt.T@np.diag([1,1,d])@U.T;s=S.sum()/((a-ca)**2).sum() if 0 else 1.;return R,cb-R@ca
BT=[];pts=[];lab=[]
for i,m in enumerate(M):
    if not trunk(m):continue
    v,_=obj(m['fma']);v=np.unique(np.round(v,2),axis=0);o=P[ID==i];x=v@A0.T+t0;tr=cKDTree(o)
    R=np.eye(3);t=np.zeros(3)
    for it in range(25):
        y=x@R.T+t;d,j=tr.query(y);keep=d<np.quantile(d,.9);R,t=kabsch(x[keep],o[j[keep]])
    y=x@R.T+t;d,_=tr.query(y);BT.append((R@A0,R@t0+t,m['name'],float(np.median(d)*1e3),float(np.quantile(d,.95)*1e3)));pts.append(v);lab.append(np.full(len(v),len(BT)-1))
print('bones',len(BT),'fit mm: median of medians %.2f, worst 95%% %.1f'%(np.median([b[3] for b in BT]),max(b[4] for b in BT)),[(b[2],round(b[4],1)) for b in sorted(BT,key=lambda b:-b[4])[:5]])
pts=np.concatenate(pts);lab=np.concatenate(lab);tree=cKDTree(pts);RA=np.array([b[0] for b in BT]);TA=np.array([b[1] for b in BT])
def carry(v):
    d,j=tree.query(v,k=48,workers=-1);b=lab[j];out=np.zeros((len(v),3));ws=np.zeros(len(v))
    for q in range(len(BT)):
        dq=np.where(b==q,d,np.inf).min(1);ok=np.isfinite(dq)
        if not ok.any():continue
        w=np.where(ok,1/(dq+3.)**3,0);out+=w[:,None]*(v@RA[q].T+TA[q]);ws+=w
    return out/ws[:,None]
out={}
for nm,fid in WANT.items():
    v,f=obj(fid);v,f=weld(v,f);y=carry(v);out[nm+'|V']=y;out[nm+'|F']=f
    old=[i for i,m in enumerate(M) if m['name'].startswith(nm)];oc=np.concatenate([P[ID==i] for i in old]);d,_=cKDTree(oc).query(y)
    print('%-28s %6d points %6d faces | x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f | old piece(s) %s: %d points, ours lies median %.1f mm / 95%% %.1f mm from it'%(nm,len(y),len(f),*y.min(0)[[0]],*y.max(0)[[0]],y[:,1].min(),y[:,1].max(),y[:,2].min(),y[:,2].max(),[M[i]['name'] for i in old],len(oc),np.median(d)*1e3,np.quantile(d,.95)*1e3))
np.savez('v28/new.npz',**out)
