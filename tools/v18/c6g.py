# cloth.bin: garment mesh + the simulated cloth as a few moving shapes. args: walkout squatout K Kc
import numpy as np,sys,json,meshoptimizer as mo
wo,so,K,Kc=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);D='v18/'
q=np.load(D+'hang.npz');T=q['T'];nA=len(q['X']);US=np.unique(T);mp=-np.ones(nA,int);mp[US]=np.arange(len(US));T=mp[T]   # points no face uses are dropped
GW=q['GW'][US];GR0=q['GR'][US];XA=q['X'][US];n=len(US);n0=int((US<int(q['n0'])).sum());nt0=int(q['nt0']);rim=q['rim'][US];print('kept',n,'of',nA)
J=np.argsort(-GW,1)[:,:4];w=np.take_along_axis(GW,J,1);w/=w.sum(1,keepdims=True);Wq=np.floor(w*255).astype(int);Wq[:,0]+=255-Wq.sum(1);w=Wq/255.
def load(o):
    m=np.memmap(D+o+'.out','<f4','r');return np.asarray(m[:len(m)//(3*nA)*3*nA].reshape(-1,nA,3)[:,US])
ph,X=[],[]
e=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0);dg=np.bincount(e.ravel(),minlength=n).astype(float)[:,None]
from scipy.sparse import coo_matrix
S=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();sm=lambda x:.5*x+.5*(S@x)/dg
def nrm(x):
    c=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]);o=np.zeros((n,3));[np.add.at(o,T[:,k],c) for k in range(3)];return o/np.linalg.norm(o,axis=1,keepdims=True)
R=[];C=[];PO=[];rep={}
for mo_,o,N,lead,cyc,p0,NF in(('walk',wo,66,70,3,.25,40),('squat',so,216,90,2,0.,48)):
    Z=load(o);Mt=np.load(D+'%s_track.npz'%mo_)['M'];cy=(len(Z)-lead-1)//N;st=lead+(cy-1)*N;print(mo_,len(Z),'cycles',cy);bl=N*.22 if mo_=='walk' else N*.12
    a=Z[st+N];b=Z[st];rep[mo_]=np.quantile(np.linalg.norm(a-b,axis=1),[.5,.95,1])*1000
    g=lambda f:(Z[int(f)]*(1-f%1)+Z[min(int(f)+1,len(Z)-1)]*(f%1)).astype(float);gm=lambda f:Mt[int(f)]*(1-f%1)+Mt[min(int(f)+1,len(Mt)-1)]*(f%1)
    for k in range(NF):
        t=((k/NF-p0)%1)*N;x=g(st+t)
        if t>N-bl and st-N>=lead-10:
            u=(t-(N-bl))/bl;u=u*u*(3-2*u);x=(1-u)*x+u*g(st+t-N)
        M=gm(st+t);B=np.einsum('vk,vkij->vij',w,M[J]);R.append(np.einsum('vij,vj->vi',np.linalg.inv(B[:,:,:3]),x-B[:,:,3])-GR0)
        nn=nrm(x);y=x;c=0;PO.append((M,x))
        for i in range(1,41):
            y=sm(y)
            if i in(5,40):c=c+((y-x)*nn).sum(1)*(260 if i==5 else 75)
        C.append(np.clip(.5-c*.5,0,1))     # 0 deep in a fold .. 1 on a ridge
print('loop seam mm',rep);R=np.array(R);C=np.array(C);mean=R.mean(0);GR=GR0+mean;R-=mean
def pca(A,K):
    U,s,Vt=np.linalg.svd(A.reshape(len(A),-1),full_matrices=False);Vk=Vt[:K]*s[:K,None];sc=np.abs(Vk).max(1)/127;return U[:,:K]*sc,np.round(Vk/sc[:,None]).astype('i1'),(s[:K]**2).sum()/(s**2).sum()
co,ba,ev=pca(R,K);er=(co@ba.astype(float)).reshape(R.shape)-R;er=np.linalg.norm(er,axis=2)*1000;print('shape K',K,ev.round(5),'err mm',np.quantile(er,[.5,.95,.999]).round(2))
cm=C.mean(0);cc,cb,ev=pca(C-cm,Kc);print('shade K',Kc,ev.round(3),'err',np.quantile(np.abs(cc@cb.astype(float)-(C-cm)),[.5,.95]).round(3))
# order for the GPU
def order(t):
    f=t.astype(np.uint32).ravel();r=np.zeros_like(f);mo.optimize_vertex_cache(r,f,len(f),n);return r.reshape(-1,3)
Ts=np.r_[order(T[:nt0]),order(T[nt0:])];seen=-np.ones(n,int);_,fi=np.unique(Ts.ravel(),return_index=True);od=Ts.ravel()[np.sort(fi)];seen[od]=np.arange(len(od));Ts=seen[Ts];o=len(od);print('verts',o,'of',n)
blob=bytearray();s={'count':o,'nw':40,'ns':48,'k':K,'kc':Kc,'shorts':nt0*3}
def put(k,a):
    a=np.ascontiguousarray(a);st=a.nbytes//o;pad=(-st)%4
    if pad:a=np.c_[a,np.zeros((o,pad),a.dtype)];a=np.ascontiguousarray(a);st+=pad
    en=bytes(mo.encode_vertex_buffer(np.frombuffer(a.tobytes(),'<f4'),o,st));s[k]=[len(blob),len(en),st];blob.extend(en+b'\0'*(-len(en)%4))
put('p',np.c_[np.round(GR[od]*1e4),np.clip(rim[od]*1e4,0,32000)].astype('<i2'));put('j',J[od].astype('u1'));put('w',Wq[od].astype('u1'))
ba=ba.reshape(K,n,3)[:,od];BA=ba.transpose(1,0,2).reshape(o,-1)
for i in range(0,3*K,60):put('b%d'%(i//60),BA[:,i:i+60])
put('c',np.c_[np.round(cm[od]*127).astype('i1'),cb[:,od].T])
f=Ts.astype(np.uint32).ravel();en=bytes(mo.encode_index_buffer(f,len(f),o));s['i']=[len(blob),len(en),len(f)];blob+=en+b'\0'*(-len(en)%4)
s['co']=np.round(co,7).tolist();s['cc']=np.round(cc,6).tolist()
# skin that is well under the cloth can be left out
z=np.load('v11/body.npz');from_=XA;from scipy.spatial import cKDTree
from numpy.linalg import norm
hid=np.ones(len(z['A']),bool);SV,SJ,SW=z['V'],z['J'],z['W']
for M,x in PO[::2]:       # left out only where the cloth covers it in every moment, away from the edges
    b=np.einsum('vk,vkij->vij',SW,M[SJ]);y=np.einsum('vij,vj->vi',b[:,:,:3],SV)+b[:,:,3];c=np.zeros(len(y),bool)
    for a in(slice(0,n0),slice(n0,n)):
        d,i=cKDTree(x[a]).query(y,k=1,distance_upper_bound=.05,workers=4);k=np.isfinite(d);c[k]|=rim[a][i[k]]>.022
    hid&=c
hid[(SV[:,1]<.57)|((SW*np.isin(SJ,[9,10,11,18,19,20])).sum(1)>.4)]=0
h=np.packbits(hid);s['hid']=[len(blob),len(h)];blob+=h.tobytes()+b'\0'*(-len(h)%4)
open(D+'cloth.bin','wb').write(blob);json.dump(s,open(D+'cloth.meta','w'),separators=(',',':'));print('bytes',len(blob),{k:v[1] for k,v in s.items() if isinstance(v,list) and len(v)==3 and isinstance(v[0],int)},'meta',len(json.dumps(s)),'hidden',hid.mean().round(3))
