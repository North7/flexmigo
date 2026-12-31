# Her chest .
# What was there: her muscles are his, scaled bone by bone and shifted towards her skin, so the space of the breast was filled by a pectoral muscle as thick as a man's. Her skin is only 6-8 mm further out there than the chest around it.
# Now the pectoralis major is thinned over her ribs where the breast lies (to KEEP of its height above the chest wall), fading out towards the collar bone, the breast bone and the armpit; ribs, the muscles under it and the shell stay.
# The breast then shows in the muscle view as the clear space between the thin muscle and the shell.    python v30/femchest.py <walker with the fem.bin as it was> <walker to write> [KEEP]
import sys,json,re,numpy as np;sys.path[:0]=['v30'];from femlib import *
from scipy.spatial import cKDTree
SRC,DST=sys.argv[1].rstrip('/')+'/',sys.argv[2].rstrip('/')+'/';KEEP=float(sys.argv[3]) if len(sys.argv)>3 else .45
K,FJ,_,fo,Ls,Sk=load(DST);FR=np.frombuffer(open(SRC+'fem.bin','rb').read(),'<i2').reshape(-1,3).copy();assert len(FR)==fo[-1];NAMES=[n[0] for n in K['names']]
H=[FR[fo[q+1]:fo[q+2]]*1e-4 for q in range(3)];sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
wall=np.isin(Ls[0]['ID'],[i for i,n in enumerate(NAMES) if re.search(r'rib$|costal cartilage|sternum|manubrium|xiphoid',n,re.I)]);Wh=H[0][wall];T=cKDTree(Wh)
L=Ls[2];pm=np.isin(L['ID'],[i for i,n in enumerate(NAMES) if re.search('pectoralis major',n,re.I)]);p=L['P'][pm];h=H[2][pm]
w=sst(1.13,1.20,p[:,1])*(1-sst(1.255,1.35,p[:,1]))*sst(.008,.06,np.abs(p[:,0]))*(1-sst(.095,.165,np.abs(p[:,0])))     # his metres: full over the breast, none at the collar bone, the breast bone and the armpit
dq,jq=cKDTree(p).query(p,k=30);wq=np.exp(-.5*(dq/.010)**2);w=(wq*w[jq]).sum(1)/wq.sum(1)     # evened out over a centimetre, so the thinning leaves no crease in the muscle
d,j=T.query(h,k=8);ww=np.exp(-.5*(d/.012)**2)+1e-9;ww/=ww.sum(1,keepdims=True);q=np.einsum('vk,vkc->vc',ww,Wh[j]);hn=q+(h-q)*(1-w*(1-KEEP))[:,None];mv=np.linalg.norm(hn-h,axis=1)
print('pectoralis major: %d points, %d moved more than 1 mm, most %.1f mm; height above the ribs over the breast %.1f -> %.1f mm'%(pm.sum(),(mv>.001).sum(),1e3*mv.max(),1e3*np.linalg.norm(h-q,axis=1)[w>.9].mean(),1e3*np.linalg.norm(hn-q,axis=1)[w>.9].mean()))
Hn=H[2].copy();Hn[pm]=hn;FR[fo[3]:fo[4]]=np.round(Hn*1e4).astype('<i2');open(DST+'fem.bin','wb').write(FR.astype('<i2').tobytes())
X=FR[fo[4]:]*1e-4;dd=cKDTree(X).query(hn[w>.9])[0];d0=cKDTree(X).query(h[w>.9])[0];print('clear space under the shell over the breast: %.1f -> %.1f mm (mean)'%(1e3*d0.mean(),1e3*dd.mean()))
