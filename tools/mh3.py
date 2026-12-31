# cut the head off, run the neck up into the plain head, bake openness, simplify
import numpy as np,meshoptimizer as mo
from scipy import ndimage as nd
z=np.load('v8/mhfull.npz');P,Q,W=z['P'],z['Q'],z['W'];T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
h=.002;lo=np.array([-.36,-.02,-.20]);dim=np.array([361,900,205])
# signed distance of the whole closed body
a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;n=np.ceil(ar/(h*h*.4)).astype(int)+1;i=np.repeat(np.arange(len(T)),n);r=np.random.default_rng(1).random((len(i),2));s=np.sqrt(r[:,:1]);q=a[i]*(1-s)+b[i]*(s*(1-r[:,1:]))+c[i]*(s*r[:,1:])
g=np.clip(np.round((q-lo)/h).astype(int),0,dim-1);occ=np.zeros(dim,bool);occ[g[:,0],g[:,1],g[:,2]]=1;sol=nd.binary_fill_holes(nd.binary_dilation(occ));sol=nd.binary_erosion(sol);phi=np.where(sol,-1.,nd.distance_transform_edt(~sol)*h).astype('f4');np.save('v8/phi_ao.npy',phi);print('solid litres',round(sol.sum()*h**3*1000,1))
# clip by a plane that climbs towards the nape
nn=np.array([0,1,.42]);nn/=np.linalg.norm(nn);dd=nn@[0,1.4985,.045];sd=P@nn-dd;sd[np.abs(P[:,0])>.13]=-1;sd[np.abs(sd)<1e-7]=-1e-7
V=[P];Wt=[W];cnt=len(P);cache={};out=[]
def cut(i,j):
    global cnt
    k=(min(i,j),max(i,j))
    if k not in cache:
        t=sd[i]/(sd[i]-sd[j]);V.append((P[i]+(P[j]-P[i])*t)[None]);Wt.append((W[i]+(W[j]-W[i])*t)[None]);cache[k]=cnt;cnt+=1
    return cache[k]
k=(sd[T]>0).sum(1);out=[T[k==0]];seam=[]
for t in T[(k==1)|(k==2)]:
    u=sd[t]>0;m=int(np.argmax(u if u.sum()==1 else ~u));p,q_,r_=t[m],t[(m+1)%3],t[(m+2)%3];x,y=cut(p,q_),cut(p,r_)
    if u.sum()==1:out.append(np.array([[x,q_,r_],[x,r_,y]]));seam.append((y,x))
    else:out.append(np.array([[p,x,y]]));seam.append((x,y))
V=np.concatenate(V);W=np.concatenate(Wt);T=np.concatenate(out);nx=dict(seam);st=seam[0][0];L=[st]
while nx[L[-1]]!=st:L.append(nx[L[-1]])
print('neck loop',len(L),'of',len(seam),V[L].min(0).round(3),V[L].max(0).round(3))
R=V[L];cz=np.array([0,0,(R[:,2].min()+R[:,2].max())/2]);prev=L;base=len(V);rings=[]
for f,sc,dz in((.35,.985,.003),(.7,.96,.006),(1,.92,.009)):
    X=R.copy();X[:,1]+=(1.588-R[:,1])*f;X[:,[0,2]]=(R[:,[0,2]]-cz[[0,2]])*sc+cz[[0,2]];X[:,2]+=dz;cur=list(range(base,base+len(L)));base+=len(L);V=np.concatenate([V,X]);w=np.zeros((len(L),22));w[:,2]=1;W=np.concatenate([W,W[L]*(1-f)+w*f]);m=len(L)
    T=np.concatenate([T,[[prev[(i+1)%m],prev[i],cur[i]] for i in range(m)],[[cur[(i+1)%m],prev[(i+1)%m],cur[i]] for i in range(m)]]);prev=cur
u=np.unique(T);rm=np.full(len(V),-1);rm[u]=np.arange(len(u));T=rm[T];V=V[u];W=W[u]
def nrm(V,F):
    a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for i in range(3):np.add.at(N,F[:,i],a)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
N=nrm(V,T);print('outward',((V-V.mean(0))*N).sum(1).mean()>0,'tris',len(T))
vv=np.ascontiguousarray(V,np.float32);ff=T.astype(np.uint32).ravel();dst=np.zeros_like(ff)
k=mo.simplify(dst,ff,vv,target_index_count=80000*3,target_error=.0012,options=mo.SIMPLIFY_ERROR_ABSOLUTE);k=k[0] if isinstance(k,tuple) else k
f=dst[:k].astype(int);u,first=np.unique(f,return_index=True);u=u[np.argsort(first)];rm=np.zeros(len(V),int);rm[u]=np.arange(len(u));F=rm[f].reshape(-1,3)
FD=W[u][:,21];W=W[:,:21];o=np.argsort(-W[u],1)[:,:4];w4=np.take_along_axis(W[u],o,1);w4/=w4.sum(1,keepdims=True);qw=np.floor(w4*255+.5).astype(int);qw[:,0]+=255-qw.sum(1)
fn=np.cross(V[u][F[:,1]]-V[u][F[:,0]],V[u][F[:,2]]-V[u][F[:,0]]);print('final verts',len(u),'tris',len(F),'flipped',int(((fn*N[u][F].sum(1)).sum(1)<0).sum()))
np.savez('v8/skin.npz',V=V[u],N=N[u],F=F,J=o.astype('u1'),W=qw.astype('u1'),D=FD);print('finger points',int((FD>.5).sum()))
