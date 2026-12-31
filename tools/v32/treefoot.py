# tree: how the raised (right) sole meets the standing (left) thigh, him and her: signed distance of the sole's skin to the thigh, below 0 = inside
import sys;sys.path[:0]=['v32','v31'];from touch import *
F=np.array(json.load(open(WK+'tree.json'))['frames'])
def foot(q,pr=True):
    fo_=(W([15,16])>.6);th=(W([3,4,5])>.6)&(XM[:,0]>0);T=cKDTree(q[th]);nb=T.query(q[fo_],k=12)[1];A=q[th]
    ax0=q[(W([3])>.6)&(XM[:,0]>0)];z=[]
    # radial test: slab of the thigh at the same height, distance along x from its inner side
    f=q[fo_];hs=A[:,1];o=[]
    for y in np.arange(f[:,1].min()+.006,f[:,1].max(),.012):
        a=A[np.abs(hs-y)<.012];b=f[np.abs(f[:,1]-y)<.008]
        if len(a)<20 or not len(b):continue
        for p in b:
            m=a[np.abs(a[:,2]-p[2])<.008]
            if len(m)>1:o.append((y,(m[:,0].min()-p[0])*1e3))
    o=np.array(o);return o
for k in(30,45,60,75):
    R,P=full(F,k);H=her(R,P);H=H+(P[6]-H[6])
    for nm,q in(('him',skinp(R,P,XM,C0,al)),('her',skinp(R,H,XF,C1,al))):
        o=foot(q);print(k,nm,'deepest %.0f mm (at y %.2f), a tenth %.0f, middle %.0f'%(o[:,1].min(),o[o[:,1].argmin(),0],np.percentile(o[:,1],10),np.median(o[:,1])) if len(o) else 'no overlap')
