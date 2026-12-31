# wrap the flat pattern pieces round our body, sew them, let them hang. python v18/sew.py -> v18/sewn_{Tee,Shorts}.npz (rest pose A), flat lengths kept
import numpy as np,sys,subprocess
from scipy.spatial.transform import Rotation as R_
from scipy.spatial import cKDTree
z=np.load('v11/body.npz');A,V,F,J,W=[z[k] for k in('A','V','F','J','W')];full=np.zeros((len(V),25));[np.add.at(full,(np.arange(len(V)),J[:,r]),W[:,r]) for r in range(4)]
LIMB=[[8,9,10,11],[17,18,19,20],[3,4,5,6,7],[12,13,14,15,16]];m=np.load('../ext/garmentcode/mesh.npz');ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def ring(a,b,s,front):   # point at arc length s from the front (or back) middle of an ellipse a(x) b(z)
    t=np.linspace(0,np.pi,400);o=np.zeros((len(s),2))
    for i in range(len(s)):
        x,y=a[i]*np.sin(t),b[i]*np.cos(t);L=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))];o[i]=np.interp(abs(s[i]),L,x)*np.sign(s[i]),np.interp(abs(s[i]),L,y)*(1 if front else -1)
    return o
def tee():
    X=m['Tee_X'];P=m['Tee_P'];O=np.zeros((len(X),3));side=np.zeros(len(X),int)
    for k,nm in enumerate(m['Tee_names']):
        i=P==k;nm=str(nm);q=R_.from_euler('xyz',m['Tee_rot'][k],degrees=True).apply(np.c_[X[i],0*X[i][:,0]])+m['Tee_tr'][k];fr='_f' in nm;sg=1 if q[:,0].mean()>0 else -1
        if 'torso' in nm:
            y=q[:,1];u=ss(1.24,1.44,y);o=ring(.192-.012*u,.142-.062*u,q[:,0],fr);O[i]=np.c_[o[:,0],y,o[:,1]+.010-.022*u]
        else:
            ax=np.array([.6186*sg,-.7853,-.025]);ax/=np.linalg.norm(ax);c=np.array([.244*sg,1.324,-.007]);l=(q-c)[:,:2]@(ax[:2]/np.linalg.norm(ax[:2]));up=np.array([-ax[1]*sg,ax[0]*sg,0]);up/=np.linalg.norm(up);t=(q-c)[:,:2]@up[:2];lo,hi=t.min(),t.max();th=np.pi/2-(hi-t)/(hi-lo)*np.pi;ro=(hi-lo)/np.pi;fw=np.array([0,0,1. if fr else -1.])
            O[i]=c+np.outer(l,ax)+ro*(np.outer(np.cos(th),fw)+np.outer(np.sin(th),up));side[i]=1 if sg>0 else 2
    return X,O,side
def shorts():
    X=m['Shorts_X'];P=m['Shorts_P'];O=np.zeros((len(X),3));side=np.zeros(len(X),int);nm=[str(k) for k in m['Shorts_names']];raw=np.zeros((len(X),3))
    for k in range(len(nm)):i=P==k;raw[i]=R_.from_euler('xyz',m['Shorts_rot'][k],degrees=True).apply(np.c_[X[i],0*X[i][:,0]])+m['Shorts_tr'][k]
    leg=np.isin(P,[k for k,n in enumerate(nm) if 'pant' in n]);top=raw[leg][:,1].max();dy=1.015-top   # where the legs' top edge sits on the body
    for k,n in enumerate(nm):
        i=P==k;q=raw[i].copy();q[:,1]+=dy;fr='_f' in n
        if 'pant' not in n:
            q[:,1]=1.015+(q[:,1]-q[:,1].min());o=ring(np.full(len(q),.140),np.full(len(q),.100),q[:,0]-(q[:,0].max()+q[:,0].min())/2,fr);O[i]=np.c_[o[:,0],q[:,1],o[:,1]+.016];continue
        sg=1 if n.endswith('_l') else -1;s=q[:,0]*sg;y=q[:,1];e=m['Shorts_X'][i]
        # hips: an ellipse from the middle seam; below the crotch: a tube round the leg
        so=s.max()-s;cx=s-(s.max()-(.245 if fr else .25));a=ring(np.full(len(q),.168),np.full(len(q),.125),np.maximum(cx,0),fr);hip=np.c_[a[:,0],y,a[:,1]+.0]
        per=.29;w=np.ptp(s[y<y.min()+.05]);th=np.clip(so/(w+.0),0,1.25)*np.pi;lc=.088+.16*(.88-y).clip(0);tube=np.c_[lc+per*2/np.pi/2*np.cos(th),y,(.0)+.095*np.sin(np.minimum(th,np.pi))*(1 if fr else -1)]
        u=ss(.74,.86,y)[:,None];p=tube*(1-u)+hip*u;O[i]=np.c_[p[:,0]*sg,p[:,1:]];side[i]=3 if sg>0 else 4
    return X,O,side
def tri(T,X2):
    X=np.c_[X2,0*X2[:,0]] if X2.shape[1]==2 else X2;return .5*np.linalg.norm(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),axis=1)
def bend(T,l,Bm):   # hinge weights from flat edge lengths only. l: dict-like function giving the flat length of an edge
    e3=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);opp=np.concatenate([T[:,2],T[:,0],T[:,1]]);fl=np.concatenate([l[:,[0,1,2]],l[:,[1,2,0]],l[:,[2,0,1]]]);key=np.sort(e3,1);u,iv,ct=np.unique(key,axis=0,return_inverse=True,return_counts=True);iv=iv.ravel();o=np.argsort(iv,kind='stable');st=np.r_[0,np.cumsum(ct)][:-1];ie=np.where(ct==2)[0];a,b=o[st[ie]],o[st[ie]+1]
    def cots(i):   # triangle over edge e3[i]: lengths L (the edge), next (end->opp), prev (opp->start); cot at the edge's start and end
        L,n,p=fl[i].T;s=(L+n+p)/2;ar=np.sqrt(np.maximum(s*(s-L)*(s-n)*(s-p),1e-14));return (L*L+p*p-n*n)/(4*ar),(L*L+n*n-p*p)/(4*ar),ar
    s0,e0,A0=cots(a);s1,e1,A1=cots(b);f0=e3[a][:,0]==u[ie][:,0];f1=e3[b][:,0]==u[ie][:,0];c1=np.where(f0,s0,e0);c3=np.where(f0,e0,s0);c2=np.where(f1,s1,e1);c4=np.where(f1,e1,s1)
    q=np.c_[u[ie],opp[a],opp[b]];K=np.c_[c3+c4,c1+c2,-c1-c3,-c2-c4];bc=np.maximum(A0+A1,1e-5)/(3*Bm(q));mx=np.abs(K).max(1);bc=bc*np.maximum(mx/6,1)**2;EL=np.zeros(len(u));np.add.at(EL,iv,fl[:,0]);return u,EL/ct,ct,q,K,bc
def run(name,X,w,lab,T,E,L,ec,q,K,bc,frames,pins,args,n0=0):
    k=np.where((A[:,1]>.38))[0];ix=-np.ones(len(A),int);ix[k]=np.arange(len(k));bt=ix[F];bt=bt[(bt>=0).all(1)];lb=lambda G:np.stack([G[:,l].sum(1) for l in LIMB],1).astype('<f4')
    h=open('v18/%s.in'%name,'wb');h.write(np.array([len(X),len(E),len(q),len(T),len(k),len(bt),frames,n0,0,0],'<i4').tobytes())
    for a,t in((X,'<f4'),(w,'<f4'),(lab,'<f4'),(T,'<i4'),(E,'<i4'),(L,'<f4'),(ec,'<f4'),(q,'<i4'),(K,'<f4'),(bc,'<f4'),(lb(full[k]),'<f4'),(bt,'<i4')):h.write(np.ascontiguousarray(a).astype(t).tobytes())
    for f in range(frames):h.write(A[k].astype('<f4').tobytes());h.write(pins.astype('<f4').tobytes())
    h.close();r=subprocess.run(['v18/clothsim','v18/%s.in'%name,'v18/%s.out'%name]+args,capture_output=True,text=True);print(name,r.stderr[-200:]);o=np.fromfile('v18/%s.out'%name,'<f4').reshape(-1,len(X),3)
    import os;os.remove('v18/%s.in'%name);return o
def go(g):
    X2,O,side=(tee if g=='Tee' else shorts)();T=m[g+'_T'];S=m[g+'_S'];n=len(O);S=S[S[:,0]!=S[:,1]]
    X3=np.c_[X2,0*X2[:,0]];l=np.stack([np.linalg.norm(X3[T[:,a]]-X3[T[:,b]],axis=1) for a,b in((0,1),(1,2),(2,0))],1);ar=tri(T,X2);va=np.zeros(n);[np.add.at(va,T[:,k],ar/3) for k in range(3)];w=1/(.17*np.maximum(va,1e-5))
    # panels face outward?
    c=np.cross(O[T[:,1]]-O[T[:,0]],O[T[:,2]]-O[T[:,0]]);cen=O[T].mean(1);P=m[g+'_P'][T[:,0]];kd=cKDTree(A[A[:,1]>.38]);_,j=kd.query(cen);B_=A[A[:,1]>.38]
    for k in range(P.max()+1):
        i=P==k;out=((cen[i]-B_[j[i]])*c[i]).sum(1)
        if np.median(out)<0:T[i]=T[i][:,::-1];l[i]=l[i][:,[1,0,2]]
    u,EL,ct,q,K,bc=bend(T,l,lambda q:1e-5 if g=='Tee' else 1.6e-5);lab=np.zeros((n,4))
    for s in(1,2,3,4):lab[side==s,s-1]=.5
    print(g,'pts',n,'gap to sew mm',(np.quantile(np.linalg.norm(O[S[:,0]]-O[S[:,1]],axis=1),[.5,.9,1])*1000).round());np.savez('v18/start_%s.npz'%g,X=O,T=T)
    E=np.r_[u,S];o=run('sew'+g,O,w,lab,T,E,np.r_[EL,np.zeros(len(S))],np.r_[np.full(len(u),1/800.),np.full(len(S),1/60.)],q,K,bc,46,O,['bdamp=.1','self=0','mu=.05','drag=4','grav=0'])
    x=o[-1];d=np.linalg.norm(x[S[:,0]]-x[S[:,1]],axis=1)*1000;print(g,'left open mm',np.quantile(d,[.5,.9,1]).round(1))
    # weld
    par=np.arange(n)
    def f_(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for a,b in S:par[f_(a)]=f_(b)
    r=np.array([f_(i) for i in range(n)]);un,ix=np.unique(r,return_inverse=True);N=len(un);Y=np.zeros((N,3));np.add.at(Y,ix,x);Y/=np.bincount(ix)[:,None];T2=ix[T];ok=(T2[:,0]!=T2[:,1])&(T2[:,1]!=T2[:,2])&(T2[:,0]!=T2[:,2]);T2=T2[ok];l2=l[ok];va2=np.bincount(ix,va,N);seam=np.zeros(N,bool);seam[np.unique(ix[S])]=1
    lab2=np.zeros((N,4));np.maximum.at(lab2,ix,lab);np.savez('v18/weld_%s.npz'%g,X=Y,T=T2,l=l2,va=va2,seam=seam,lab=lab2,panel=P[ok],part=m[g+'_P'][un]);k=np.unique(np.sort(np.r_[T2[:,:2],T2[:,1:],T2[:,[0,2]]],1),axis=0,return_counts=True)[1];print(g,'welded',N,'tri',len(T2),'rim edges',(k==1).sum(),'bad edges',(k>2).sum())
if __name__=='__main__':
    for g in sys.argv[1:]:go(g)
