import json,re,sys,numpy as np,meshoptimizer as mo,ctypes
from scipy.spatial import cKDTree
RD='$FLEXMIGO/walker/'
_l=ctypes.CDLL('v13/ras.so');_f=np.ctypeslib.ndpointer
_l.ras.argtypes=[_f('f4'),_f('i4'),ctypes.c_int,ctypes.c_int,ctypes.c_int,_f('f4'),_f('i4')]
def rd(buf,L,k):
    o,l,st=L[k];n=L['count'];return np.frombuffer(np.ascontiguousarray(mo.decode_vertex_buffer(n,st,buf[o:o+l])).tobytes(),'u1')[:n*st].reshape(n,st)
def load(D=RD):
    K=json.load(open(D+'walk.json'));buf=open(D+'body.bin','rb').read();P,ID,J,W,N,T=[],[],[],[],[],[];cn=[0]
    for L in K['layers']:
        q=rd(buf,L,'p').copy().view('<i2').reshape(-1,4);P.append(q[:,:3]*1e-4);ID.append(q[:,3].astype(int));J.append(rd(buf,L,'j').copy());W.append(rd(buf,L,'w')/255.);N.append(rd(buf,L,'n').copy().view('i1')[:,:3]/127.)
        o,l,k=L['i'];T.append(np.asarray(mo.decode_index_buffer(k,4,buf[o:o+l])).reshape(-1).view('<u4').reshape(-1,3).astype('i4')+cn[-1]);cn.append(cn[-1]+len(q))
    c=np.concatenate;return K,buf,c(P),c(ID),c(J).astype(int),c(W),c(N),c(T),cn
def basis(d):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.array([0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]);r=np.cross(u,d);r/=np.linalg.norm(r);return np.stack([r,np.cross(d,r),d])
def view(X,T,d,mm=1.5,lo=None,hi=None):
    Q=X@basis(d).T;a=Q.min(0)-.004 if lo is None else lo;q=((Q-a)/np.array([mm*1e-3,mm*1e-3,1])).astype('f4');w,h=(q[:,:2].max(0)+3).astype(int);Z=np.empty(w*h,'f4');O=np.empty(w*h,'i4');_l.ras(np.ascontiguousarray(q),np.ascontiguousarray(T),len(T),int(w),int(h),Z,O);return q,Z.reshape(h,w),O.reshape(h,w)
def quat(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mats(K,F,t):
    C=np.array(K['c0']);n=len(F[0]);i=int(round(t*n))%n;M=np.zeros((25,3,4))
    for b in range(25):
        if b<len(F):q=np.array(F[b][i][:4]);p=np.array(F[b][i][4:7])
        else:p=M[1][:,:3]@C[b]+M[1][:,3];q=np.array(F[1][i][:4])
        R=quat(q/np.linalg.norm(q));M[b][:,:3]=R;M[b][:,3]=p-R@C[b]
    return M
MV='walk squat lunge rdl press bsquat thrust calf legext legcurl hipabd hipadd bench pushup fly pullup pulldown row bentrow shrug ohp latraise curl pushdown incline dbbench dip chinup dbrow invrow frontraise revfly facepull ohext hammer crunch situp legraise plank sideplank twist abwheel birddog deadbug backext pallof climber'.split()
def frames(m):return json.load(open(RD+m+'.json'))['frames']

def skinL():   # where the parts of skin.bin lie: read from the page itself, so that no copy of the numbers can go stale
    import re,json
    return json.loads(re.search(r'const META=(\{"count":66125,[^}]*\})',open(RD+'app.js').read())[1])
