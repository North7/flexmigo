# shaded pictures of body + garments. python v18/look.py out.pgm [file.npz ...] (X,T)
import sys;sys.path[:0]=['v13'];from lib import *;from lib import _l;z=np.load('v11/body.npz')
def pic(parts,dirs,mm=1.6,lo=None,hi=None):
    X=np.concatenate([p[0] for p in parts]);o=np.cumsum([0]+[len(p[0]) for p in parts]);T=np.concatenate([p[1]+a for p,a in zip(parts,o)]).astype('i4');tn=np.concatenate([np.full(len(p[1]),p[2]) for p in parts]);n=np.zeros_like(X);c=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);[np.add.at(n,T[:,k],c) for k in range(3)];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;I=[]
    for d in dirs:
        B=basis(d);Q=X@B.T;a=np.r_[lo if lo is not None else Q.min(0)[:2]-.02,Q.min(0)[2]];b=hi if hi is not None else Q.max(0)[:2]+.02;q=((Q-a)/np.array([mm*1e-3,mm*1e-3,1])).astype('f4');w,h=((np.array(b)-a[:2])/(mm*1e-3)).astype(int);Z=np.empty(w*h,'f4');O=np.empty(w*h,'i4');ok=((q[T][:,:,:2]>2).all((1,2))&(q[T][:,:,0]<w-3).all(1)&(q[T][:,:,1]<h-3).all(1));Tk=np.ascontiguousarray(T[ok]);_l.ras(np.ascontiguousarray(q),Tk,len(Tk),int(w),int(h),Z,O)
        O=O.reshape(h,w);yy,xx=np.mgrid[0:h,0:w];t=Tk[np.maximum(O,0)];p=q[t][...,:2];g=np.stack([xx,yy],-1)
        def ed(a,b):return (b[...,0]-a[...,0])*(g[...,1]-a[...,1])-(b[...,1]-a[...,1])*(g[...,0]-a[...,0])
        w0,w1,w2=ed(p[...,1,:],p[...,2,:]),ed(p[...,2,:],p[...,0,:]),ed(p[...,0,:],p[...,1,:]);s=w0+w1+w2;s[s==0]=1;N=(n[t]*np.stack([w0,w1,w2],-1)[...,None]/s[...,None,None]).sum(-2);N=N@B.T;N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;N[N[...,2]<0]*=-1
        L=np.clip(N@np.array([.55,.6,.58]),0,1)*.75+np.clip(N@np.array([-.8,.1,.5]),0,1)*.15+.12;v=L*tn[ok][np.maximum(O,0)]*255;v[O<0]=18;I.append(v[::-1])
    h=max(i.shape[0] for i in I);I=[np.pad(i,((0,h-i.shape[0]),(0,4)),constant_values=18) for i in I];return np.concatenate(I,1).clip(0,255).astype('u1')
def save(I,f):open(f,'wb').write(b'P5 %d %d 255\n'%I.shape[::-1]+I.tobytes())
if __name__=='__main__':
    P=[(z['A'],z['F'],.62)]
    for i,f in enumerate(sys.argv[2:]):q=np.load(f);P.append((q['X'],q['T'],[.45,.95][i%2]))
    save(pic(P,[(0,.05,1),(1,.1,.6),(0,.1,-1)]),sys.argv[1])
