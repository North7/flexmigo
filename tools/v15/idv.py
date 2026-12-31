# which muscle is on top, as flat colours. python v15/idv.py out.png walkerdir move,t,az,el,x0,x1,y0,y1 ...  (box on the standing body picks the part)
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
import pickle,subprocess
from scipy import ndimage as nd
D=sys.argv[2] if sys.argv[2]!='-' else RD
K,buf,P,ID,J,W,N,T,cn=load(D);nm=[x[0] if x else '' for x in K['names']]
h=np.concatenate([rd(buf,L,'c').copy()[:,1] if False else np.zeros(L['count']) for L in K['layers']]) if False else np.load('v13/tuck.npz' if len(sys.argv)<3 or not __import__('os').path.exists('v15/tuck.npz') or __import__('os').environ.get('OLD') else 'v15/tuck.npz')['h']
rng=np.random.default_rng(3);C=(rng.random((900,3))*200+40).astype('u1');S=[]
for a in sys.argv[3:]:
    m,*f=a.split(',');t,az,el,x0,x1,y0,y1=map(float,f);X=kp.posed(mats(K,frames(m),t),P,J,W,MV.index(m)>=12) if m!='rest' else P
    sel=(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(np.isin(J[:,0],[0,1,2,8,17,21,22,23,24,3,12]));TT=T[sel[T].all(1)]
    d=np.array([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)]);q,Z,O=view(X-(h*.045)[:,None]*d,np.ascontiguousarray(TT),d,1.);k=ID[TT[O.clip(0),0]]
    xs=np.where((O>=0).any(0))[0];ys=np.where((O>=0).any(1))[0];I=np.where((O>=0)[...,None],C[k],20).astype('u1')[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1][::-1];k=np.where(O>=0,k,-1)[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1][::-1]
    lab=[]
    for i in np.unique(k):
        if i<0:continue
        l,n=nd.label(k==i);c=np.bincount(l.ravel())
        for j in range(1,n+1):
            if c[j]<25:continue
            yy,xx=np.where(l==j);p=len(yy)//2;lab.append((int(xx[p]),int(yy[p]),str(i)))
    S.append((I.shape,I.tobytes(),lab));print(a)
pickle.dump(S,open(sys.argv[1]+'.pkl','wb'));subprocess.run(['python3','v15/idd.py',sys.argv[1]])
