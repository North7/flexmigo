# how far the leggings stand off in front, against a string stretched over the thighs. front.py tag:frame ... ; run in work/F
import sys,numpy as np;O='../../ppf/dl/root/out/F/';ys=np.arange(.72,1.0,.02);print('heights      ',np.round(ys*100).astype(int).tolist())
from scipy.spatial import cKDTree
for a in sys.argv[1:]:
    t,f=a.split(':');f=int(f);B=np.load(O+t+'_body.npy',mmap_mode='r')[f];S=np.load(O+t+'_shorts.npy',mmap_mode='r')[f]
    for x0 in(0,.05):
        o=[]
        for y in ys:
            s=(abs(S[:,0]-x0)<.008)&(abs(S[:,1]-y)<.007);k=(abs(B[:,0])<.12)&(abs(B[:,1]-y)<.007);o.append(round(float(S[s,2].max()-B[k,2].max())*1e3) if s.any() and k.any() else None)
        print(a,'x %.2f'%x0,o)
    d=cKDTree(B).query(S)[0]*1e3;w=(S[:,1]>.74)&(S[:,1]<.92)&(abs(S[:,0])<.09)&(S[:,2]>.05);print('   gap to skin in front of the hip, mm p50/90/max',np.round(np.quantile(d[w],[.5,.9,1]),1),'waist edge height %.3f'%S[:,1].max())
