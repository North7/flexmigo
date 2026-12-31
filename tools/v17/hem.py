# deep hip bend: the lower shirt stays with the trunk and gathers at the waist; its hem runs from the belly fold down over the hip to the seat, never under the thigh.
# reads the shipped <move>.json + .bin, redoes the lower shirt, writes both again. python v17/hem.py <move> <in> <out>
import sys,json,numpy as np,meshoptimizer as mo
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
mv,IN,OUT=sys.argv[1:4]
r=np.load('v11/cloth_w.npz');q=np.load('v11/sim/situp_cloth.npz');T=q['T'];nA=len(q['X']);US=np.unique(T);mp=-np.ones(nA,int);mp[US]=np.arange(len(US));T=mp[T];GW=q['GW'][US];n=len(US);n0=int((US<int(q['n0'])).sum());nt0=int(q['nt0']);rim=q['rim'][US];GRc=q['GR'][US]
def order(t):
    f=t.astype(np.uint32).ravel();x=np.zeros_like(f);mo.optimize_vertex_cache(x,f,len(f),n);return x.reshape(-1,3)
Ts=np.r_[order(T[:nt0]),order(T[nt0:])];_,fi=np.unique(Ts.ravel(),return_index=True);od=Ts.ravel()[np.sort(fi)];o=len(od)
B0=open('v11/web/cloth.bin','rb').read();M0=json.load(open('v11/meta.json'))['cloth']
def dec_(m,buf,k):
    a,l,st=m[k];d=np.zeros(o*st,'u1').reshape(o,st);x=mo.decode_vertex_buffer(o,st,buf[a:a+l]);return np.frombuffer(np.ascontiguousarray(x).tobytes(),'u1').reshape(o,st)
p=dec_(M0,B0,'p').copy().view('<i2')[:,:3]/1e4;J=np.zeros((n,4),int);Wq=np.zeros((n,4));J[od]=dec_(M0,B0,'j');Wq[od]=dec_(M0,B0,'w');w=Wq/255.;base=np.zeros((n,3));base[od]=p
d=json.load(open(IN+'/%s.json'%mv));S=d['cloth'];buf=open(IN+'/%s.bin'%mv,'rb').read();K,Kc,NF=S['k'],S['kc'],S['nf'];BA=np.concatenate([dec_(S,buf,'b%d'%(i//60)).view('i1')[:,:min(60,3*K-i)] for i in range(0,3*K,60)],1);ba=np.zeros((K,n,3));ba[:,od]=BA.reshape(o,K,3).transpose(1,0,2)
R=(np.array(S['co'])@ba.reshape(K,-1)).reshape(-1,n,3);assert len(R)==NF
c_=dec_(S,buf,'c').view('i1')[:,:1+Kc].astype(float);C0=np.zeros((NF,n));C0[:,od]=c_[:,0]/127+np.array(S['cc'])@c_[:,1:].T
c0=np.array([K0 for K0 in json.load(open(sys.argv[4]))['c0']])
F=np.array(d['frames']);nf=F.shape[1]
def pose(u):
    u=u%1*nf;i=int(u)%nf;j=(i+1)%nf;f=u-int(u);a,b=F[:,i],F[:,j];s=np.sign((a[:,:4]*b[:,:4]).sum(1))[:,None];Q=a[:,:4]*(1-f)+b[:,:4]*s*f;m=Ro.from_quat(Q).as_matrix();P=a[:,4:]*(1-f)+b[:,4:]*f;A=np.concatenate([m,(P-np.einsum('bij,bj->bi',m,c0[:len(m)]))[:,:,None]],2);return A if len(A)==25 else np.concatenate([A,np.repeat(A[1:2],25-len(A),0)])   # older files: the shoulder girdle goes with the chest
ss=lambda v,a,b:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(v,float)-a)/(b-a),0,1))
def nrm(x):
    c=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]);v=np.zeros((n,3));[np.add.at(v,T[:,k],c) for k in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-12)
z=np.load('v11/body.npz');SV,SJ,SW,SF=z['V'],z['J'].astype(int),z['W'],z['F']
skin=lambda M:(lambda B:np.einsum('vij,vj->vi',B[:,:,:3],SV)+B[:,:,3])(np.einsum('vk,vkij->vij',SW,M[SJ]))
uq,ct=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0,return_counts=True);bd=uq[ct==1];isb=np.zeros(n,bool);isb[bd.ravel()]=1
ee=np.r_[uq[~isb[uq[:,0]]],uq[~isb[uq[:,1]]][:,::-1],bd,bd[:,::-1]];LL=coo_matrix((np.ones(len(ee)),(ee[:,0],ee[:,1])),(n,n)).tocsr();LL=diags(1/np.maximum(np.asarray(LL.sum(1)).ravel(),1))@LL;LS=[LL[:n0][:,:n0].tocsr(),LL[n0:][:,n0:].tocsr()]
ea=np.r_[uq,uq[:,::-1]];dg=np.bincount(uq.ravel(),minlength=n).astype(float)[:,None];AD=coo_matrix((np.ones(len(ea)),(ea[:,0],ea[:,1])),(n,n)).tocsr();sm=lambda x:.5*x+.5*(AD@x)/dg
def spread(P,L):
    m=np.minimum(np.linalg.norm(P,axis=1),.02)
    for _ in range(4):
        Q=L@P;mq=np.linalg.norm(Q,axis=1);u=mq>m;P[u]=Q[u];m=np.maximum(m,mq)
    return P
# where each point of the lower shirt goes: standing-body height squeezed so that the hem ends on the line, the spare cloth stands off in soft rolls
G=GRc[n0:];ctr=np.array([0,-.01]);rd=np.hypot(G[:,0],G[:,2]-ctr[1]);cz=(G[:,2]-ctr[1])/rd;ph=np.arctan2(G[:,0],G[:,2]-ctr[1]);out=np.c_[G[:,0]/rd,0*rd,(G[:,2]-ctr[1])/rd];TOP=1.19
wt=GW[n0:]*0;wt[:,0]=GW[n0:,0]+GW[n0:,[3,12]].sum(1);wt[:,1]=GW[n0:,1];wt/=np.maximum(wt.sum(1,keepdims=True),1e-6)
arm=GW[n0:][:,[8,9,10,11,17,18,19,20]+[k for k in(21,22,23,24) if k<GW.shape[1]]].sum(1);mask=ss(G[:,1],TOP,1.06)*ss(arm,.35,.08);wl=ss(G[:,0],-.05,.05)
SG=np.where((SJ[np.arange(len(SJ)),SW.argmax(1)]<2))[0]
def hip(M,k):
    A=M[0][:3,:3].T@M[k][:3,:3];return max(0,np.degrees(np.arctan2(A[1,2]*-1,A[1,1]))*-1)
def gather(M,x):
    f=[hip(M,3),hip(M,12)];fl=wl*f[0]+(1-wl)*f[1];a=mask*ss(fl,68,98)
    if a.max()<.003:return x,f,0
    e=ss(fl,95,130);yF=.992+.030*e;yS=.940;yB=.900;line=np.where(cz>0,yS+(yF-yS)*np.interp(cz,[0,.75,1],[0,.92,1]),yS+(yB-yS)*np.interp(-cz,[0,.75,1],[0,.92,1]));h0=.883
    t=np.clip((G[:,1]-h0)/(TOP-h0),0,1);u=t+.0;Y=line+(TOP-line)*u;sq=(line-h0)/(TOP-h0);amp=.030*np.clip(sq,0,.5)*np.sin(np.pi*np.clip(t*1.15,0,1))**.8
    roll=.5+.5*np.sin(2*np.pi*(t*2.7+.10*np.sin(2.*ph+.6)+.06*np.sin(5*ph)));Z=G.copy();Z[:,1]=np.where(G[:,1]<TOP,Y,G[:,1]);Z+=out*(.004+amp*(.35+1.*roll))[:,None]
    B=np.einsum('vb,bij->vij',wt,M);z0=np.einsum('vij,vj->vi',B[:,:,:3],Z)+B[:,:,3];z=x[n0:]*(1-a)[:,None]+z0*a[:,None];on=np.where(a>.002)[0]
    s=skin(M);c=np.cross(s[SF[:,1]]-s[SF[:,0]],s[SF[:,2]]-s[SF[:,0]]);sn=np.zeros_like(s);[np.add.at(sn,SF[:,k],c) for k in range(3)];sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-12
    ty=cKDTree(x[:n0]);tb=cKDTree(s[SG]);yn=nrm(x)[:n0]
    for it in range(16):
        k=(np.minimum(a*2,1)*(.30 if it<12 else .12))[:,None];z=z*(1-k)+k*(LS[1]@z);zn=nrm(np.r_[x[:n0],z])[n0:];P=np.zeros_like(z)
        for tr,pt,nn,g0 in((tb,s[SG],sn[SG],.009),(ty,x[:n0],yn,.005)):
            D,j=tr.query(z[on],k=3);dt=((z[on][:,None]-pt[j])*nn[j]).sum(2).min(1);h=(dt<g0)&(D[:,0]<.045)&((nn[j[:,0]]*zn[on]).sum(1)>.25);v=g0-dt;w_=np.linalg.norm(P[on],axis=1);h&=v>w_;P[on[h]]=nn[j[h,0]]*np.minimum(v[h],.03)[:,None]
        z=z+spread(P,LS[1])*np.minimum(a*3,1)[:,None]
        if it in(3,6,9,11):   # hanging cloth comes down on the seat and the hip instead of standing off like card
            D,j=ty.query(z[on]);v=z[on]-x[:n0][j];dt=(v*yn[j]).sum(1);pull=np.clip(dt-.014,0,.06)*.55*(D<.09)*ss(G[on,1],1.02,.93)*((yn[j]*zn[on]).sum(1)>.2);Q=np.zeros_like(z);Q[on]=-yn[j]*pull[:,None]
            for _ in range(3):Q=.5*Q+.5*(LS[1]@Q)
            z=z+Q*np.minimum(a*2,1)[:,None]
    return np.r_[x[:n0],z],f,float(np.abs(z-x[n0:]).max())
def nub(x):   # a pinch of the shorts squeezed out between the legs or at the hip: only where neighbours point every way
    y=x.copy()
    for _ in range(4):
        nn=nrm(y);h=1-ss(np.linalg.norm(LL@nn,axis=1),.80,.96);h[n0:]=0;h[isb]=0
        for _ in range(4):h=np.maximum(h,(LL@h)*1.12).clip(0,1);h[n0:]=0
        for _ in range(12):y=y+(.7*h)[:,None]*(LL@y-y)
    return y
R2=[];C=[];lg=[];PO=[]
for k in range(NF):
    M=pose(k/NF);B=np.einsum('vk,vkij->vij',w,M[J]);x=np.einsum('vij,vj->vi',B[:,:,:3],base+R[k])+B[:,:,3];x1=nub(x);x1,f,mx=(x1,(0,0),0) if mv=='twist' else gather(M,x1);PO.append(x1)
    if k%6==0:lg.append((round(f[0]),round(f[1]),round(mx,3)))
    R2.append(np.einsum('vij,vj->vi',np.linalg.inv(B[:,:,:3]),x1-B[:,:,3])-base);ch=np.linalg.norm(x1-x,axis=1)
    nn=nrm(x1);y=x1;c=0
    for i in range(1,41):
        y=sm(y)
        if i in(5,40):c=c+((y-x1)*nn).sum(1)*(260 if i==5 else 75)
    u=ss(ch,.001,.006);C.append(C0[k]*(1-u)+u*np.clip(.5-c*.5,0,1))
print(mv,'hip L R, moved m',lg);R=np.array(R2);C=np.array(C)
def pca(A,K):
    U,s,Vt=np.linalg.svd(A.reshape(len(A),-1),full_matrices=False);K=min(K,len(s));Vk=Vt[:K]*s[:K,None];sc=np.maximum(np.abs(Vk).max(1),1e-9)/127;return U[:,:K]*sc,np.round(Vk/sc[:,None]).astype('i1')
K2=8;co,ba=pca(R,K-K2);c2,b2=pca(R-(co@ba.astype(float)).reshape(R.shape),K2);co=np.c_[co,c2];ba=np.r_[ba,b2];er=np.linalg.norm((co@ba.astype(float)).reshape(R.shape)-R,axis=2)*1000;print('err mm',np.quantile(er,[.5,.95,.999]).round(2),'largest',np.abs(R).max().round(3))
cm=C.mean(0);cc,cb=pca(C-cm,Kc);blob=bytearray();s={'k':K,'kc':Kc,'nf':NF}
def put(k,a):
    a=np.ascontiguousarray(a);pad=(-a.shape[1])%4
    if pad:a=np.ascontiguousarray(np.c_[a,np.zeros((o,pad),a.dtype)])
    en=bytes(mo.encode_vertex_buffer(np.frombuffer(a.tobytes(),'<f4'),o,a.shape[1]));s[k]=[len(blob),len(en),a.shape[1]];blob.extend(en+b'\0'*(-len(en)%4))
BA=ba.reshape(K,n,3)[:,od].transpose(1,0,2).reshape(o,-1)
for i in range(0,3*K,60):put('b%d'%(i//60),BA[:,i:i+60])
put('c',np.c_[np.round(cm[od]*127).astype('i1'),cb[:,od].T]);s['co']=np.round(co,7).tolist();s['cc']=np.round(cc,6).tolist()
a,l=S['hid'];s['hid']=[len(blob),l];blob+=buf[a:a+l]+b'\0'*(-l%4)
extra=set(S)-set(s);print('other keys',extra);[s.setdefault(k,S[k]) for k in extra]
d['cloth']=s;open(OUT+'/%s.bin'%mv,'wb').write(blob);json.dump(d,open(OUT+'/%s.json'%mv,'w'),ensure_ascii=False,separators=(',',':'));print('bytes',len(blob),'was',len(buf))
