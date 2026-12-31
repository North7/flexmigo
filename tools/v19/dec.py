# the clothes of a shipped movement back as points in space: v19/page/<move>.json + .bin -> v19/sim/<move>.xs.npz (X, M per shipped frame). python v19/dec.py <move>...
import sys,json,numpy as np,meshoptimizer as mo
from scipy.spatial.transform import Rotation as Ro
q=np.load('v19/hang.npz');T=q['T'];nA=len(q['X']);US=np.unique(T);mp=-np.ones(nA,int);mp[US]=np.arange(len(US));T=mp[T];n=len(US);nt0=int(q['nt0'])
def order(t):
    f=t.astype(np.uint32).ravel();x=np.zeros_like(f);mo.optimize_vertex_cache(x,f,len(f),n);return x.reshape(-1,3)
Ts=np.r_[order(T[:nt0]),order(T[nt0:])];_,fi=np.unique(Ts.ravel(),return_index=True);od=Ts.ravel()[np.sort(fi)];o=len(od)
B0=open('v19/cloth.bin','rb').read();M0=json.load(open('v19/cloth.meta'))
def dec_(m,buf,k):
    a,l,st=m[k];x=mo.decode_vertex_buffer(o,st,buf[a:a+l]);return np.frombuffer(np.ascontiguousarray(x).tobytes(),'u1').reshape(o,st)
p=dec_(M0,B0,'p').copy().view('<i2')[:,:3]/1e4;J=np.zeros((n,4),int);Wq=np.zeros((n,4));J[od]=dec_(M0,B0,'j');Wq[od]=dec_(M0,B0,'w');w=Wq/255.;base=np.zeros((n,3));base[od]=p
c0=np.array(json.load(open('v19/page/walk.json'))['c0'])
for mv in sys.argv[1:]:
    d=json.load(open((__import__('os').environ.get('DECDIR','v19/page')+'/%s.json'%mv)));S=d['cloth'];buf=open((__import__('os').environ.get('DECDIR','v19/page')+'/%s.bin'%mv),'rb').read();K,NF=S['k'],S['nf'];BA=np.concatenate([dec_(S,buf,'b%d'%(i//60)).view('i1')[:,:min(60,3*K-i)] for i in range(0,3*K,60)],1);ba=np.zeros((K,n,3));ba[:,od]=BA.reshape(o,K,3).transpose(1,0,2)
    R=(np.array(S['co'])@ba.reshape(K,-1)).reshape(-1,n,3);assert len(R)==NF;F=np.array(d['frames']);nf=F.shape[1]
    def pose(u):
        u=u%1*nf;i=int(u)%nf;j=(i+1)%nf;f=u-int(u);a,b=F[:,i],F[:,j];s=np.sign((a[:,:4]*b[:,:4]).sum(1))[:,None];Q=a[:,:4]*(1-f)+b[:,:4]*s*f;m=Ro.from_quat(Q).as_matrix();P=a[:,4:]*(1-f)+b[:,4:]*f;A=np.concatenate([m,(P-np.einsum('bij,bj->bi',m,c0[:len(m)]))[:,:,None]],2);return A if len(A)==25 else np.concatenate([A,np.repeat(A[1:2],25-len(A),0)])
    X=[];Ms=[]
    for k in range(NF):
        M=pose(k/NF);B=np.einsum('vk,vkij->vij',w,M[J]);X.append(np.einsum('vij,vj->vi',B[:,:,:3],base+R[k])+B[:,:,3]);Ms.append(M)
    np.savez('v19/sim/%s%s.xs.npz'%(mv,__import__('os').environ.get('DECTAG','')),X=np.array(X,'f4'),M=np.array(Ms));print(mv,NF,nf,'frames')
