# hip thrust and Romanian deadlift again, with the bar lying on the real body surface instead of on an estimated line
import sys;sys.path[:0]=['v13','v11','.']
import json,numpy as np,inspect,mov,mov2,rest
from scipy.ndimage import gaussian_filter1d
from mov import *
from mov2 import both,fit,BENCH,BACK,rep_
import kp
CC=rest.C;IDX={n:i for i,n in enumerate(json.load(open('v11/web/walk.json'))['bones'])}
def M_of(f):
    M=np.zeros((25,3,4))
    for b,i in IDX.items():
        if b[:4] in('clav','scap'):A=f['thorax'][0];p=f['thorax'][1]+A@(CC[i]-CC[1])
        else:A,p=f[b]
        M[i][:,:3]=A;M[i][:,3]=p-A@CC[i]
    return M
wrap=lambda G:np.concatenate([G[:]])
sm_t=lambda a,s:gaussian_filter1d(np.array(a,float),s,axis=0,mode='wrap')
def thrust(RR=.053,dz=.040):
    s_=rep_(.05,.40,.52,.94);A=np.array([.125,AY,.80]);bodies=[];BAR=[]
    def base(s):
        lean=-rad(50)-rad(41)*s;b=Body();P=rx(lean);pel=BENCH-P@(BACK-c0['pelvis']);b.trunk(pel,lean+rad(3)*(1-s),lean,lean+rad(14)+rad(26)*s)
        r=b.leg('L',A,ry(rad(10)),np.array([.16,1,.4]));b.leg('R',flip(A),ry(-rad(10)),np.array([-.16,1,.4]));return b,r,lean
    def rest_(b):
        for k in('hum','ulna','rad','hand'):
            for S in 'LR':b.f.setdefault(k+S,b.f['thorax'])
        X=rest.cloud(M_of(b.f),.20);z=b.f['thighL'][1][2]+dz;return np.array([rest.top(X,z,RR),z])
    for s in s_:b,r,l=base(s);bodies.append((b,r,l));BAR.append(rest_(b))
    BAR=sm_t(BAR,2.);u=np.array([s_.argmin(),np.abs(s_-.5).argmin(),s_.argmax()]);DL=[0.,0.];turn=lambda i:rx(bodies[i][2]-rad(6)+DL[0]*(1-s_[i])+DL[1]*s_[i])@ry(np.pi);at=lambda i:np.array([.27,*BAR[i]])
    po=lambda i:rx(bodies[i][2])@np.array([.9,0,-.7])
    def st(i):b=base(s_[i])[0];return b,at(i),turn(i)
    def wr(k,d):
        DL[:]=[d,d];b,bar,Rh=st(k);best=9
        for ro in np.linspace(-1.6,1.4,7):
            for pr in np.linspace(.2,2.2,5):
                grip(b,'L',bar,Rh,po(k),ro,pr);f=b.f;w=np.linalg.norm(Ro.from_matrix(f['radL'][0].T@f['handL'][0]).as_rotvec());v=Ro.from_matrix(f['humL'][0].T@f['ulnaL'][0]).as_rotvec();best=min(best,w+.6*np.hypot(v[1],v[2])+max(0,v[0]))
        return best
    G=np.radians(np.arange(-60,61,10));Q=[G[np.argmin([wr(int(k),d)+.05*abs(d) for d in G])] for k in(u[0],u[2])];DL[:]=Q;print('hand turned on the bar deg',np.degrees(Q))
    p=fit(st,[int(k) for k in u],po,(-1.2,1.8));FR=[];E=[];X=[]
    for i,(b,r,l) in enumerate(bodies):
        e=both(b,p,at(i),turn(i),po(i));FR.append(b.f);E.append(e);Y=rest.cloud(M_of(b.f),.20);X.append(np.hypot(Y[:,1]-BAR[i,0],Y[:,2]-BAR[i,1]).min()-.046)
    print('thrust grip mm',max(E)*1e3,'bar y',BAR[:,0].min().round(3),BAR[:,0].max().round(3),'sleeve to skin mm',np.min(X)*1e3,np.max(X)*1e3);return dict(frames=pack(FR),bar=BAR.round(4).tolist()),FR
def rdl(RR=.0245):
    src=inspect.getsource(mov.rdl);a=src.index('            # bar rides on');b=src.index('            Rh=ry(np.pi)\n')
    src=src[:a]+"            for k in('hum','ulna','rad','hand'):\n                for q in 'LR':b.f.setdefault(k+q,b.f['thorax'])\n            CL=rest.cloud(M_of(b.f),.235);CL=CL[CL[:,2]>K[2]-.25]\n            def front(y):\n                d=RR*RR-(CL[:,1]-y)**2;k=d>0;return (CL[k,2]+np.sqrt(d[k])).max()-BR\n"+src[b:]
    g=dict(vars(mov));g.update(rest=rest,M_of=M_of,RR=RR);exec(src,g);d,FR=g['rdl']();B=sm_t(d['bar'],1.5);E=[];X=[]
    def st(i):
        b=Body();b.f=dict(FR[i]);return b,np.array([.262,*B[i]]),ry(np.pi)
    po=lambda i:np.array([.45,-.15,-1.])
    p=fit(st,[0,30,55],po)
    for i,(f,q) in enumerate(zip(FR,B)):
        b=Body();b.f=f;E.append(both(b,p,np.array([.262,*q]),ry(np.pi),po(i)))
        Y=rest.cloud(M_of(b.f),.235);X.append(np.hypot(Y[:,1]-q[0],Y[:,2]-q[1]).min()-.014)
    print('rdl grip mm',max(E)*1e3,'bar to skin mm',np.min(X)*1e3,np.max(X)*1e3);return dict(frames=pack(FR),bar=B.round(4).tolist()),FR
if __name__=='__main__':
    import os;os.makedirs('v13/mov',exist_ok=True)
    for n in sys.argv[1:]:
        d,FR=globals()[n]();P=np.array([[f[b][1] for b in BN] for f in FR]);print(n,'max joint step mm/frame',(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=2).max()*1e3).round(1))
        v=lambda a,b:np.degrees(np.arccos(np.clip(((FR[a[0]][a[1]][0]).T@FR[a[0]][b][0]).trace()/2-.5,-1,1)));print('  elbow deg',[round(v((i,'humL'),'ulnaL')) for i in range(0,120,12)],'wrist',[round(v((i,'radL'),'handL')) for i in range(0,120,12)])
        json.dump(d,open('v13/mov/%s.json'%n,'w'),separators=(',',':'))
