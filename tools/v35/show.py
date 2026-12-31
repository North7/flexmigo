# offsets on all skin points for the page's test view: python v35/show.py <move>... -> walker/_fl_<move>.bin  (int16, 0.1 mm; frames x points x 3)
import sys;sys.path[:0]=['v35','v11'];from flesh import *
P=np.fromfile('v35/skinp.f4','<f4').reshape(-1,3).astype(float);dd,jj=cKDTree(V).query(P[N:],k=4);ww=1/(dd+1e-4)**2;ww/=ww.sum(1,keepdims=True)
all_=lambda u:(lambda f:np.r_[f,(f[jj]*ww[...,None]).sum(1)])(full(u))   # every point the page draws, the finer ones of hands and feet included
for m in sys.argv[1:]:
    U=np.load('v35/fl/%s.npz'%m)['U'];np.stack([np.clip(np.round(all_(u)*1e4),-3e4,3e4) for u in U]).astype('<i2').tofile('$FLEXMIGO/walker/_fl_%s.bin'%m);print(m,len(U))
