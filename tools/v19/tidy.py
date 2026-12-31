# second pass over a shipped movement's clothes (from v19/sim/<move>.xs.npz, see dec.py): the collar keeps its ring, cloth is lifted over skin that came through beside the neck, a crumpled hem is eased.
# python v19/tidy.py <move> [collar] [hem]   -> v19/sim/<move>.xs.npz (new), v19/mov/<move>.bin + .cloth.json ; then hid.sh <move> and put.py
import numpy as np,sys,json,meshoptimizer as mo
sys.path.insert(0,'v11');from kp import posed
from scipy.sparse import coo_matrix,diags
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as gf
mv=sys.argv[1];DO=sys.argv[2:]
q=np.load('v19/hang.npz');T=q['T'];nA=len(q['X']);US=np.unique(T);mp=-np.ones(nA,int);mp[US]=np.arange(len(US));T=mp[T];n=len(US);n0=int((US<int(q['n0'])).sum());nt0=int(q['nt0']);rim=q['rim'][US];GRc=q['GR'][US]
def order(t):
    f=t.astype(np.uint32).ravel();x=np.zeros_like(f);mo.optimize_vertex_cache(x,f,len(f),n);return x.reshape(-1,3)
Ts=np.r_[order(T[:nt0]),order(T[nt0:])];_,fi=np.unique(Ts.ravel(),return_index=True);od=Ts.ravel()[np.sort(fi)];o=len(od)
B0=open('v19/cloth.bin','rb').read();M0=json.load(open('v19/cloth.meta'))
def dec(k):
    a,l,st=M0[k];x=mo.decode_vertex_buffer(o,st,B0[a:a+l]);return np.frombuffer(np.ascontiguousarray(x).tobytes(),'u1').reshape(o,st)
p=dec('p').copy().view('<i2')[:,:3]/1e4;J=np.zeros((n,4),int);Wq=np.zeros((n,4));J[od]=dec('j');Wq[od]=dec('w');w=Wq/255.;base=np.zeros((n,3));base[od]=p
e=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0);dg=np.bincount(e.ravel(),minlength=n).astype(float)[:,None]
S_=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();sm=lambda x:.5*x+.5*(S_@x)/dg
def nrm(x):
    c=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]);v=np.zeros((n,3));[np.add.at(v,T[:,k],c) for k in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-12)
uq,ct=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0,return_counts=True);bd=uq[ct==1];isb=np.zeros(n,bool);isb[bd.ravel()]=1
ee=np.r_[uq[~isb[uq[:,0]]],uq[~isb[uq[:,1]]][:,::-1],bd,bd[:,::-1]];LL=coo_matrix((np.ones(len(ee)),(ee[:,0],ee[:,1])),(n,n)).tocsr();LL=diags(1/np.maximum(np.asarray(LL.sum(1)).ravel(),1))@LL;LS=[LL[:n0][:,:n0].tocsr(),LL[n0:][:,n0:].tocsr()];L1=LS[1]
st=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(v,float)-a)/(b-a),0,1))
z=np.load('v11/body.npz');SV,SJ,SW,SF=z['V'],z['J'].astype(int),z['W'],z['F'];saw=(SW*np.isin(SJ,[8,9,10,11,17,18,19,20])).sum(1)
def snrm(s):
    c=np.cross(s[SF[:,1]]-s[SF[:,0]],s[SF[:,2]]-s[SF[:,0]]);v=np.zeros_like(s);[np.add.at(v,SF[:,k],c) for k in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-12)
def spread(P,L=L1,cap=.02):
    m=np.linalg.norm(P,axis=1);P=P*np.minimum(1,cap/np.maximum(m,1e-9))[:,None];m=np.minimum(m,cap)
    for _ in range(4):
        Q=L@P;mq=np.linalg.norm(Q,axis=1);u=mq>m;P[u]=Q[u];m=np.maximum(m,mq)
    return P
def off(s,sn,x,e=.003):
    aw=saw;PT=[]
    hw_=(SW*np.isin(SJ,[11,20])).sum(1)>.5   # the hand here is the open one; the page draws it closed round a bar, so it must not push the cloth about
    for q_ in((aw>.45)&~hw_,aw<=.55):
        id_=np.where(q_)[0];rf=q_[SF].any(1)&~q_[SF].all(1);ed=np.zeros(len(s),bool);ed[SF[rf].ravel()]=1;PT.append((cKDTree(s[id_]),id_,ed))
    z=x[n0:].copy()
    for it in range(14):
        P=np.zeros_like(z);big=np.zeros(len(z))
        for tr,id_,ed in PT:
            d,j=tr.query(z,k=4,distance_upper_bound=.05);ok=np.isfinite(d);j=id_[np.minimum(j,len(id_)-1)];g=np.where(ok,((z[:,None]-s[j])*sn[j]).sum(2),1.).max(1);h=(g<e-.001)&(g>-.04)&ok[:,0]&~ed[j[:,0]]
            u=h&(e-g>big);P[u]=sn[j[u,0]]*np.minimum(e-g[u],.015)[:,None];big[u]=e-g[u]
        if not (big>e+.0005).any():break
        z=z+spread(P)*(1. if it>8 else .7)
    return np.r_[x[:n0],z]
# the openings of the shirt, told apart on the resting garment
G=GRc[n0:];bs=isb[n0:];neck=bs&(G[:,1]>1.36)&(np.hypot(G[:,0],G[:,2])<.14);hem=bs&(G[:,1]<1.02)&~neck;print('rim points: neck',int(neck.sum()),'hem',int(hem.sum()),'sleeves',int((bs&~neck&~hem).sum()))
dn=cKDTree(G[neck]).query(G)[0];dh=cKDTree(G[hem]).query(G)[0]
sdn=cKDTree(G[neck]).query(SV)[0];NS=np.where((sdn<.27)&(SV[:,1]>1.18))[0] if 'wide' in DO else np.where((saw<.7)&(sdn<.13)&(SV[:,1]>1.28))[0]   # wide: the front of the shoulders too (arms held back, trunk bent over)   # skin of neck, trapezius and collar bones: mostly left drawn, so the cloth has to stay outside it
a=np.load('v19/sim/%s.xs.npz'%mv);X=a['X'].astype(float);Ms=a['M'];NF=len(X);mvd=[]
SK=[posed(M,SV,SJ,SW) for M in Ms];SN=[snrm(s) for s in SK]
if 'collar' in DO:
    sm_=(1-st(.015,.05,dn))*.6;up=np.where(dn<(.27 if 'wide' in DO else .14))[0]
    L2=L1@L1;nearc=1-st(.05,.09,dn);HC=[]
    for k in range(NF):   # cloth caught between the neck and a raised shoulder, crumpled or tucked in under itself
        nn=nrm(X[k])[n0:];h=(1-st(.55,.90,np.linalg.norm(L2@nn,axis=1)))*nearc;h[h<.15]=0
        for _ in range(5):h=np.maximum(h,(L1@h)*1.10).clip(0,1)
        HC.append(h*nearc)
    cc0=[int((h>.5).sum()) for h in HC];HC=np.clip(gf(np.array(HC),1.5,axis=0,mode='wrap')*1.25,0,1) if 'flat' in DO else np.zeros((NF,len(dn)));print('collar: crumpled points',cc0[::5])
    for k in range(NF):
        x=X[k];zz=x[n0:].copy();hc=HC[k]
        if hc.max()>.05:
            for _ in range(22):zz+=(.8*hc)[:,None]*(L2@zz-zz)
        for _ in range(10):zz+=sm_[:,None]*(L1@zz-zz)      # kinks in the ring of the collar eased out, along the rim and just under it
        s,sn=SK[k],SN[k];tr=cKDTree(s[NS]);z1=zz.copy()
        for it in range(9 if 'push' in DO else 0):   # lifted over skin of the neck and the top of the shoulder that came through it; small amounts only
            d,j=tr.query(zz[up],k=6,distance_upper_bound=.025);ok=np.isfinite(d);j=NS[np.minimum(j,len(NS)-1)];v=zz[up][:,None]-s[j];hgt=(v*sn[j]).sum(2);lat=np.sqrt(np.maximum((v*v).sum(2)-hgt**2,0));cn=nrm(np.r_[x[:n0],zz])[n0:][up];need=np.where(ok&(lat<.009)&(hgt>-.03)&((cn[:,None]*sn[j]).sum(2)>.35),.003-hgt,-1);b_=need.argmax(1);nd=need[np.arange(len(up)),b_];hh=nd>.0005
            if not hh.any():break
            P=np.zeros_like(zz);P[up[hh]]=sn[j[np.arange(len(up)),b_][hh]]*np.minimum(nd[hh],.008)[:,None];P=spread(P,cap=.008);zz=zz+P
        D=zz-z1
        for _ in range(2):D=.5*D+.5*(L1@D)
        zz=z1+D
        y=off(s,sn,np.r_[x[:n0],zz]);mvd.append(np.linalg.norm(y-x,axis=1).max());X[k]=y
    print('collar: moved up to mm',(np.array(mvd)[::6]*1000).round())
if 'hem' in DO:
    lw=1-st(.07,.12,dh);H=[]
    for k in range(NF):
        nn=nrm(X[k])[n0:];h=(1-st(.55,.90,np.linalg.norm(L1@(L1@nn),axis=1)))*lw;h[h<.15]=0
        for _ in range(6):h=np.maximum(h,(L1@h)*1.12).clip(0,1)
        H.append(h)
    cnt=[int((h>.5).sum()) for h in H];H=np.clip(gf(np.array(H),1.5,axis=0,mode='wrap')*1.25,0,1);left=[]
    for k in range(NF):
        h=H[k]*lw;x=X[k];zz=x[n0:].copy()
        if h.max()>.05:
            for _ in range(18):zz+=(.75*h)[:,None]*(L1@zz-zz)
            y=x[:n0];yn=nrm(np.r_[y,zz])[:n0];ty=cKDTree(y);lo=np.where(h>.02)[0]
            for it in range(5):   # and stays on the outside of the shorts
                d,j=ty.query(zz[lo],k=3);g=((zz[lo][:,None]-y[j])*yn[j]).sum(2).min(1);u=(g<.004)&(g>-.03)&(d[:,0]<.04)
                if not u.any():break
                P=np.zeros_like(zz);P[lo[u]]=yn[j[u,0]]*np.minimum(.006-g[u],.012)[:,None];zz=zz+spread(P)
            X[k]=off(SK[k],SN[k],np.r_[y,zz])
        nn=nrm(X[k])[n0:];left.append(int((((1-st(.55,.90,np.linalg.norm(L1@(L1@nn),axis=1)))*lw)>.5).sum()))
    print('hem: crumpled points before',cnt[::5],'after',left[::5])
if 'sleeve' in DO:   # the rim of a sleeve crumpled where it is caught under the arm: eased out along the rim and just inside it
    dsl=cKDTree(G[bs&~neck&~hem]).query(G)[0];lw=1-st(.035,.07,dsl);H=[]
    for k in range(NF):
        nn=nrm(X[k])[n0:];h=(1-st(.60,.92,np.linalg.norm(L1@(L1@nn),axis=1)))*lw;h[h<.15]=0
        for _ in range(5):h=np.maximum(h,(L1@h)*1.12).clip(0,1)
        H.append(h)
    cnt=[int((h>.5).sum()) for h in H];H=np.clip(gf(np.array(H),1.5,axis=0,mode='wrap')*1.25,0,1);left=[]
    for k in range(NF):
        h=H[k]*lw;x=X[k];zz=x[n0:].copy()
        if h.max()>.05:
            for _ in range(30):zz+=(.8*h)[:,None]*(L1@zz-zz)
            X[k]=off(SK[k],SN[k],np.r_[x[:n0],zz])
        nn=nrm(X[k])[n0:];left.append(int((((1-st(.60,.92,np.linalg.norm(L1@(L1@nn),axis=1)))*lw)>.5).sum()))
    print('sleeve: crumpled points before',cnt[::5],'after',left[::5])
    ssl=cKDTree(G[bs&~neck&~hem]).query(SV)[0];NA=np.where((saw>.5)&(ssl<.07))[0];ua=np.where(dsl<.06)[0];mv2=[]
    for k in range(NF):   # and the rim itself lifted out of the arm where it had sunk into the skin
        x=X[k];zz=x[n0:].copy();z1=zz.copy();s,sn=SK[k],SN[k];tr=cKDTree(s[NA])
        for it in range(8):
            d,j=tr.query(zz[ua],k=6,distance_upper_bound=.025);ok=np.isfinite(d);j=NA[np.minimum(j,len(NA)-1)];v=zz[ua][:,None]-s[j];hgt=(v*sn[j]).sum(2);lat=np.sqrt(np.maximum((v*v).sum(2)-hgt**2,0));cn=nrm(np.r_[x[:n0],zz])[n0:][ua];need=np.where(ok&(lat<.009)&(hgt>-.02)&((cn[:,None]*sn[j]).sum(2)>.35),.003-hgt,-1);b_=need.argmax(1);nd=need[np.arange(len(ua)),b_];hh=nd>.0005
            if not hh.any():break
            P=np.zeros_like(zz);P[ua[hh]]=sn[j[np.arange(len(ua)),b_][hh]]*np.minimum(nd[hh],.008)[:,None];zz=zz+spread(P,cap=.008)
        D=zz-z1
        for _ in range(2):D=.5*D+.5*(L1@D)
        X[k]=np.r_[x[:n0],z1+D];mv2.append(np.abs(D).max())
    print('sleeve: rim lifted by up to mm',(np.array(mv2)[::5]*1000).round(1))
np.savez('v19/sim/%s.xs.npz'%mv,X=X.astype('f4'),M=Ms)
S=json.load(open('v19/page/%s.json'%mv))['cloth'];buf=open('v19/page/%s.bin'%mv,'rb').read();K,Kc=S['k'],S['kc'];R=[];C=[]
for k in range(NF):
    M=Ms[k];x=X[k];B=np.einsum('vk,vkij->vij',w,M[J]);R.append(np.einsum('vij,vj->vi',np.linalg.inv(B[:,:,:3]),x-B[:,:,3])-base);nn=nrm(x);y=x;c=0
    for i in range(1,41):
        y=sm(y)
        if i in(5,40):c=c+((y-x)*nn).sum(1)*(260 if i==5 else 75)
    C.append(np.clip(.5-c*.5,0,1))
R=np.array(R);C=np.array(C);print('largest offset m',np.abs(R).max().round(3))
def pca(A,K):
    U,s,Vt=np.linalg.svd(A.reshape(len(A),-1),full_matrices=False);K=min(K,len(s));Vk=Vt[:K]*s[:K,None];sc=np.maximum(np.abs(Vk).max(1),1e-9)/127;return U[:,:K]*sc,np.round(Vk/sc[:,None]).astype('i1')
K2=8;co,ba=pca(R,K-K2);c2,b2=pca(R-(co@ba.astype(float)).reshape(R.shape),K2);co=np.c_[co,c2];ba=np.r_[ba,b2];er=np.linalg.norm((co@ba.astype(float)).reshape(R.shape)-R,axis=2)*1000;print('err mm',np.quantile(er,[.5,.95,.999]).round(2))
assert len(ba)==K,(len(ba),K)
cm=C.mean(0);cc,cb=pca(C-cm,Kc);blob=bytearray();s={'k':K,'kc':Kc,'nf':NF}
def put(k,a):
    a=np.ascontiguousarray(a);pad=(-a.shape[1])%4
    if pad:a=np.ascontiguousarray(np.c_[a,np.zeros((o,pad),a.dtype)])
    en=bytes(mo.encode_vertex_buffer(np.frombuffer(a.tobytes(),'<f4'),o,a.shape[1]));s[k]=[len(blob),len(en),a.shape[1]];blob.extend(en+b'\0'*(-len(en)%4))
BA=ba.reshape(K,n,3)[:,od].transpose(1,0,2).reshape(o,-1)
for i in range(0,3*K,60):put('b%d'%(i//60),BA[:,i:i+60])
put('c',np.c_[np.round(cm[od]*127).astype('i1'),cb[:,od].T]);s['co']=np.round(co,7).tolist();s['cc']=np.round(cc,6).tolist()
a_,l_=S['hid'];s['hid']=[len(blob),l_];blob+=buf[a_:a_+l_]+b'\0'*(-l_%4);extra=set(S)-set(s);[s.setdefault(k,S[k]) for k in extra]
open('v19/mov/%s.bin'%mv,'wb').write(blob);json.dump(s,open('v19/mov/%s.cloth.json'%mv,'w'),separators=(',',':'));print('bytes',len(blob),'was',len(buf),'other keys',extra)
