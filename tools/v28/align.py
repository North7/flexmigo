# BodyParts3D release 3.0 onto our body (which is release 4.0 as Ecorche laid it out): one affine map, fitted on the bones both have (matched by FMA id).
# python -I v28/align.py <zip of release 3.0>  -> v28/align.npz (A 3x3, t), residual per bone printed
import sys,json,zipfile,numpy as np
Z=zipfile.ZipFile(sys.argv[1]);names={n.split('/')[-1][:-4]:n for n in Z.namelist() if n.endswith('.obj')}
def obj(fid):
    V=[];F=[]
    for l in Z.read(names[fid]).decode('ascii','replace').splitlines():
        if l.startswith('v '):V.append(l.split()[1:4])
        elif l.startswith('f '):F.append([int(t.split('/')[0])-1 for t in l.split()[1:4]])
    return np.array(V,float),np.array(F,int)
if __name__=='__main__':
    z=np.load('m.npz');V=z['V'].astype(float);M=json.load(open('m.json'));print('ours: V range',V.min(0),V.max(0))
    P=[];Q=[];nm=[]
    for m in M:
        if m.get('tissue')!='bone' or m.get('fma') not in names:continue
        v,_=obj(m['fma']);o=V[m['v0']:m['v1']]
        P.append(np.r_[v.mean(0),v.min(0),v.max(0)]);Q.append(np.r_[o.mean(0),o.min(0),o.max(0)]);nm.append(m['name'])
    P=np.array(P);Q=np.array(Q);print('bones in both',len(P))
    # centroids first (axes may be swapped or flipped), then all of the bone's box
    X=np.c_[P[:,:3],np.ones(len(P))];S,*_=np.linalg.lstsq(X,Q[:,:3],rcond=None);A=S[:3].T;t=S[3];r=np.linalg.norm(P[:,:3]@A.T+t-Q[:,:3],axis=1)
    print('A\n',np.round(A,5),'\nt',np.round(t,3));print('centroid residual: median %.2f  90%% %.2f  max %.2f (units of ours)'%(np.median(r),np.percentile(r,90),r.max()));o=np.argsort(-r)[:8];print([(nm[i],round(float(r[i]),1)) for i in o])
    np.savez('v28/align.npz',A=A,t=t)
