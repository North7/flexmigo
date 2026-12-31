# the see-through shell of the muscle view: grown outward from the muscles and bones on the page, so it fits them everywhere and bends with them. → v17/shell.npz
# thickness of skin + fat is an estimate for a lean man, not a measurement
import sys,time;sys.path[:0]=['v13'];from lib import *
from scipy import ndimage as nd;import scipy.sparse as sp
from concurrent.futures import ThreadPoolExecutor
t0=time.time();K,buf,P,ID,RJ,RW,RN,T,cn=load();h=.002;lo=np.array([-.36,-.03,-.20]);dim=np.array([361,850,205])
dom=RJ[np.arange(len(P)),RW.argmax(1)];part=np.select([dom<3,dom<8,dom<12,dom<17,dom<21],[0,1,3,2,4],0)
nm=[(x[0] if x else '') for x in K['names']]+['']*80;hair=np.array([bool(re.search('hair|eyebrow|eyeball|tooth',x,re.I)) for x in nm])[ID];bad=hair|(P[:,1]>1.535)|((P[:,1]>1.462)&(P[:,2]>.040+.0*P[:,1]))   # the plain head covers the rest; the jaw would stick out beside it
tri=T[~bad[T].any(1)];rng=np.random.default_rng(1)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pts(p):
    t=tri[(part[tri]==p).any(1)];a,b,c=P[t[:,0]],P[t[:,1]],P[t[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    n=np.ceil(ar/(h*h*.5)).astype(int)+1;i=np.repeat(np.arange(len(t)),n);r=rng.random((len(i),2));s=np.sqrt(r[:,:1]);return a[i]*(1-s)+b[i]*(s*(1-r[:,1:]))+c[i]*(s*r[:,1:])
def thick(p,y,z):
    if p==0:return .0050+.0030*sm(.92,.98,y)*sm(1.20,1.10,y)*sm(-.06,0,z)+.0075*sm(-.03,-.08,z)*sm(1.02,.95,y)
    if p in(1,2):return np.interp(y,[0,.10,.14,.38,.46,.54,.66,.80,.9],[.0038,.0034,.0030,.0045,.0036,.0050,.0065,.0070,.0070]).astype('f4')+.0050*sm(-.03,-.08,z)*sm(.76,.84,y)
    return np.interp(y,[.70,.88,.93,1.08,1.13,1.20,1.32],[.0036,.0026,.0028,.0038,.0036,.0050,.0050]).astype('f4')+0*z
def close(occ,r,t):
    D=nd.distance_transform_edt(~occ)*h;S=nd.binary_fill_holes(D<r);inn=nd.distance_transform_edt(S)*h;out=nd.distance_transform_edt(~S)*h;return np.where(S,(r-t)-inn,(r-t)+out).astype('f4')
def solve(p):
    q=pts(p);g=np.round((q-lo)/h).astype(int);pad=16;a=np.maximum(g.min(0)-pad,0);b=np.minimum(g.max(0)+pad+1,dim);occ=np.zeros(b-a,bool);k=g-a;k=k[((k>=0)&(k<b-a)).all(1)];occ[k[:,0],k[:,1],k[:,2]]=1
    y=(np.arange(a[1],b[1])*h+lo[1])[None,:,None];z=(np.arange(a[2],b[2])*h+lo[2])[None,None,:];t=thick(p,y,z)
    if p==0:f=close(occ,.024,t)
    elif p in(1,2):w=sm(.07,.15,y);f=close(occ,.018,t)*w+close(occ,.0055,t)*(1-w)
    else:w=sm(.86,.93,y);f=close(occ,.015,t)*w+close(occ,.0038,t)*(1-w)
    return p,a,b,nd.gaussian_filter(f,1.2)
def smin(a,b,k):t=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*t-k*t*(1-t)
A=np.full(tuple(dim),.05,'f4');best=A.copy();own=np.zeros(tuple(dim),'u1');Y=(np.arange(dim[1])*h+lo[1]).astype('f4')[None,:,None]
with ThreadPoolExecutor(5) as ex:R=list(ex.map(solve,range(5)))
print('fields',round(time.time()-t0,1),flush=True)
for p,a,b,f in R:
    s=tuple(slice(i,j) for i,j in zip(a,b));f=np.minimum(f,.05);yy=Y[:,s[1]];k=.05 if 0 else (.002+.022*sm(.76,.86,yy) if p in(1,2) else .002+.024*sm(1.24,1.33,yy));m=f<best[s];own[s][m]=p;best[s]=np.minimum(best[s],f);A[s]=f if p==0 else smin(A[s],f,k)
X=(np.arange(dim[0])*h+lo[0])[:,None,None];hf=((Y<.93)&(np.abs(X)>.2))|(Y<.05);B=nd.gaussian_filter(A,2.);np.copyto(B,A,where=np.broadcast_to(hf,A.shape));F_=B
S=F_<0;lab,n=nd.label(S);c=np.bincount(lab.ravel());c[0]=0;F_=np.where(S&(lab!=c.argmax()),.01,F_);S=F_<0;print('pieces',n,sorted(c)[-4:])
# surface nets
cs=np.zeros(np.array(S.shape)-1,'u1')
for i in range(8):cs+=S[(i&1):S.shape[0]-1+(i&1),(i>>1&1):S.shape[1]-1+(i>>1&1),(i>>2):S.shape[2]-1+(i>>2)]
C=np.argwhere((cs>0)&(cs<8));idx=np.full(cs.shape,-1,'i4');idx[tuple(C.T)]=np.arange(len(C));acc=np.zeros((len(C),3));cnt=np.zeros(len(C));co=np.array([[i&1,i>>1&1,i>>2] for i in range(8)]);val=np.stack([F_[tuple((C+o).T)] for o in co],1)
for a in range(8):
    for ax in range(3):
        b=a|(1<<ax)
        if b==a:continue
        m=(val[:,a]<0)!=(val[:,b]<0);t=val[m,a]/(val[m,a]-val[m,b]);acc[m]+=co[a]+(co[b]-co[a])*t[:,None];cnt[m]+=1
V=(C+acc/cnt[:,None])*h+lo;F=[]
for ax in range(3):
    s0=[slice(None)]*3;s1=[slice(None)]*3;s0[ax]=slice(0,-1);s1[ax]=slice(1,None);e=S[tuple(s0)]!=S[tuple(s1)];q=np.argwhere(e);u,w=(ax+1)%3,(ax+2)%3;q=q[(q[:,u]>0)&(q[:,w]>0)];du=np.eye(3,dtype=int)[u];dw=np.eye(3,dtype=int)[w]
    Q=np.stack([idx[tuple((q-x).T)] for x in(du+dw,dw,0*du,du)],1);f=S[tuple(q.T)];Q[~f]=Q[~f][:,::-1];F+=[Q[:,[0,1,2]],Q[:,[0,2,3]]]
F=np.concatenate(F);assert F.min()>=0
def adj(F,n):G=sp.coo_matrix((np.ones(len(F)*3),(F.ravel(),np.roll(F,1,1).ravel())),(n,n)).tocsr();G=((G+G.T)>0).astype(float);return sp.diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
G=adj(F,len(V));fine=((V[:,1]<.93)&(abs(V[:,0])>.2))|(V[:,1]<.05)
for i in range(14):
    for l in(.5,-.52):V=V+(np.where(fine,.35,1.)*l)[:,None]*(G@V-V)
dst=np.zeros(F.size,np.uint32);k=mo.simplify(dst,F.astype(np.uint32).ravel(),np.ascontiguousarray(V,np.float32),target_index_count=26000*3,target_error=.003,options=mo.SIMPLIFY_ERROR_ABSOLUTE);k=k[0] if isinstance(k,tuple) else k
f=dst[:k].astype(int);u=np.unique(f);rm=np.zeros(len(V),int);rm[u]=np.arange(len(u));F=rm[f].reshape(-1,3);V=V[u]
def nrm(V):
    a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for i in range(3):np.add.at(N,F[:,i],a)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
vol=(V[F[:,0]]*np.cross(V[F[:,1]],V[F[:,2]])).sum()/6
if vol<0:F=F[:,::-1]
N=nrm(V);print('verts',len(V),'tris',len(F),'volume L',round(abs(vol)*1000,1),round(time.time()-t0,1),flush=True)
# bends exactly as the muscles right beneath it
vp=own[tuple(np.clip(np.round((V-lo)/h).astype(int),0,dim-1).T)];WW=np.zeros((len(V),25))
for p in range(5):
    q=np.where(vp==p)[0];ok=np.where(~bad&((part==p)|(part==0)|(p==0)))[0];d,i=cKDTree(P[ok]).query(V[q],k=16,workers=-1);w=1/(d+.003)**3;w/=w.sum(1,keepdims=True);i=ok[i]
    for j in range(16):
        for s in range(4):np.add.at(WW,(q,RJ[i[:,j],s]),w[:,j]*RW[i[:,j],s])
WW/=WW.sum(1,keepdims=True);G=adj(F,len(V));fin=(V[:,1]<.93)&(abs(V[:,0])>.2)
for i in range(6):WW=np.where(fin[:,None],.8*WW+.2*(G@WW),.5*WW+.5*(G@WW))
o=np.argsort(-WW,1)[:,:4];w4=np.take_along_axis(WW,o,1);w4/=w4.sum(1,keepdims=True);qw=np.floor(w4*255+.5).astype(int);qw[:,0]+=255-qw.sum(1)
np.savez('v17/shell.npz',V=V,N=N,F=F,J=o.astype('u1'),W=qw.astype('u1'));print('bounds',V.min(0),V.max(0),round(time.time()-t0,1))
