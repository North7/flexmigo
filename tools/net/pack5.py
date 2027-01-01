import numpy as np,json
S='$WORK/net/';z=np.load(S+'q/net_out.npz');P,f,nq,nf,ne,o,w,lab,ti,bc,nn,F,near,A=[z[k] for k in('rest','sf','nq','nf','ne','o','w','lab','ti','bc','n','F','near','A')];nq,nf,ne=int(nq),int(nf),int(ne);N=json.load(open(S+'out/names.json'))
AF=np.concatenate([np.fromfile(S+f'out/AF{l}.bin',np.float32).reshape(-1,3) for l in(0,1,2,3)])
E=np.unique(np.sort(np.concatenate([f[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);n=len(P);dg=np.bincount(E.ravel(),minlength=n)[:,None]
av=lambda x:np.stack([np.bincount(E[:,0],x[E[:,1],i],n)+np.bincount(E[:,1],x[E[:,0],i],n) for i in range(x.shape[1])],1)/dg
ip=lambda X:np.einsum('ij,ijk->ik',bc,X[F[ti]]);aF=ip(AF);be=ip(A[:,20:21])
for _ in range(8):aF=.5*aF+.5*av(aF)
for _ in range(4):be=.5*be+.5*av(be)
g=np.zeros(len(N)+1);g[A[:,-1].astype(int)]=A[:,24];gi=g[lab]*0
# 每個小四邊形轉成從原來的點開始：點、邊中點、面中心、邊中點
for k in range(4):
    m=f[:,0]>=nq;f[m]=np.roll(f[m],-1,1)
assert (f[:,0]<nq).all() and (f[:,2]>=nq+ne).all(),'順序不對'
if np.einsum('ij,ij->i',np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),nn[f[:,0]]).mean()<0:f=f[:,[0,3,2,1]]
src=np.r_[np.arange(nq),np.arange(nq,nq+ne),np.arange(nq,nq+ne),np.arange(nq+ne,n)];uv=np.zeros((len(src),2));uv[nq:nq+ne,0]=.5;uv[nq+ne:nq+2*ne,1]=.5;uv[nq+2*ne:]=.5
q=np.c_[f[:,0],f[:,1],f[:,2]+ne,f[:,3]+ne];ix=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
neut=[i for i,x in enumerate(N) if x[0]=='Left tibialis anterior'][0]
C=dict(position=P*1e4,normal=nn,aJ=o,aW=w,aFg=A[near,8:12],aFh=A[near,12:16],aBelly=be,aC=np.c_[np.full((n,3),150),gi],aId=np.full((n,1),neut),aTuck=np.zeros((n,1)),aF=aF)
y=np.load(S+'q/own.npz');OW,OL=y['W'],y['L'];T_=src[ix]
def wt(t,lb):return (OW[t]*(OL[t]==lb[...,None,None])).sum(-1)   # 每個角對某一塊的佔有率
cand=np.concatenate([np.where(OW[T_[:,k]]>1e-3,OL[T_[:,k]],-1) for k in range(3)],1);sc=np.stack([np.where(cand[:,i]>=0,wt(T_,cand[:,i]).max(1),-1) for i in range(12)],1)
best=np.full((len(T_),3),-1);ws=np.zeros((len(T_),3,3))
for k in range(3):
    i=sc.argmax(1);ok=sc.max(1)>0;lb=np.where(ok,cand[np.arange(len(T_)),i],-1);best[:,k]=lb;ws[:,k]=np.where(ok[:,None],wt(T_,lb),0);sc[cand==lb[:,None]]=-1
vi,vl,vm=[],[],[]
for k in range(3):
    o1,o2=[(1,2),(0,2),(0,1)][k];need=(best[:,k]>=0)&(ws[:,k]>=ws[:,o1]-.002).any(1)&(ws[:,k]>=ws[:,o2]-.002).any(1)&(ws[:,k].max(1)>0);vi.append(ix[need]);vl.append(np.repeat(best[need,k],3).reshape(-1,3));vm.append(np.stack([ws[need,k],ws[need,o1],ws[need,o2]],2))
vi,vl,vm=np.concatenate(vi),np.concatenate(vl),np.concatenate(vm);pure=(vm[:,:,0]>vm[:,:,1:].max(2)+.0).all(1)&(vm[:,:,1:].max((1,2))<.02);vm[pure]=[1,0,0]
key=np.c_[vi.reshape(-1,1),vl.reshape(-1,1),np.rint(vm.reshape(-1,3)*4000)];u,inv=np.unique(key,axis=0,return_inverse=True);ix=inv.reshape(-1,3);s0=u[:,0].astype(int);src,uv=src[s0],uv[s0];lb=u[:,1].astype(int);own=u[:,2:]/4000

# ---- 給產品的小檔：基本點（每個位置一份）＋展開表（同一個位置在不同格子、不同肌肉時各一份）＋三角形；差分後 gzip
import gzip
def part(v):   # 每個座標拆成位元交錯，讓相近的點排在一起
    v=v.astype(np.uint64)&0x3ff
    for s,m in((16,0x30000ff),(8,0x300f00f),(4,0x30c30c3),(2,0x9249249)):v=(v|(v<<np.uint64(s)))&np.uint64(m)
    return v
R0=np.rint(P*1e4).astype(int);g_=((R0-R0.min(0))>>5);mo=part(g_[:,0])|(part(g_[:,1])<<np.uint64(1))|(part(g_[:,2])<<np.uint64(2));od=np.argsort(mo,kind='stable');rk=np.empty(n,int);rk[od]=np.arange(n)
def octa(v):
    v=v/abs(v).sum(1,keepdims=True);a=v[:,:2].copy();m=v[:,2]<0;a[m]=(1-abs(v[m][:,[1,0]]))*np.where(v[m][:,:2]>=0,1,-1);return np.rint(a*1023).astype(int)
def wq(w_):   # 權重四捨五入後總和仍是 255
    q=np.floor(w_/w_.sum(1,keepdims=True)*255).astype(int);r=w_/w_.sum(1,keepdims=True)*255-q
    for k in range(3):
        m=q.sum(1)<255;j=r.argmax(1);q[m,j[m]]+=1;r[np.arange(len(q)),j]=-1
    q[np.arange(len(q)),q.argmax(1)]+=255-q.sum(1);return q
J=o.astype(int).copy();Wq=wq(np.asarray(w,float));J[Wq==0]=0;s_=np.lexsort((J.T)[::-1]) if 0 else None
# 同一點的骨頭照編號排，差分才小；0 權重放最後
k_=np.argsort(np.where(Wq>0,J,999),1);J=np.take_along_axis(J,k_,1);Wq=np.take_along_axis(Wq,k_,1)
fg=lambda a:np.rint(np.asarray(a,float)*(1 if np.max(a)>1.5 else 255)).astype(int)
base=[('p',np.rint(P*1e4),2),('n',octa(nn),2),('j',J,1),('w',Wq,1),('g',fg(A[near,8:12]),1),('h',fg(A[near,12:16]),1),('b',np.clip(np.rint(be*255),0,255),1),('f',np.rint(aF),2)]
print('範圍',{k:(int(np.min(x)),int(np.max(x))) for k,x,_ in base})
# 展開表照基本點的新順序排；三角形照最小的點排
r=rk[src];oo=np.lexsort((lb,uv[:,1],uv[:,0],r));inv=np.empty(len(oo),int);inv[oo]=np.arange(len(oo));r=r[oo];code=(uv[oo,0]*2+uv[oo,1]*4).astype(int);L_=lb[oo];O_=np.rint(own[oo]*4000).astype(int);tx=inv[ix]
m=tx.argmin(1);tx=np.stack([tx[np.arange(len(tx)),(m+i)%3] for i in range(3)],1);tx=tx[np.lexsort((tx[:,2],tx[:,1],tx[:,0]))]
LB=np.unique(L_);L_=np.searchsorted(LB,L_)
def enc(x,b):
    x=np.asarray(x).astype(np.int64).reshape(len(x),-1);out=[]
    for c in range(x.shape[1]):
        d=np.diff(x[:,c],prepend=0);z=((d<<1)^(d>>63)) if b>1 else (d&255);
        for k in range(b):out.append(((z>>(8*k))&255).astype(np.uint8).tobytes())
    return b''.join(out)
secs=[];buf=[]
def add(k,x,b):
    x=np.asarray(x);e=enc(x,b);secs.append([k,len(x),x.reshape(len(x),-1).shape[1],b]);buf.append(e);print(k,len(e)//1000,'KB ->',len(gzip.compress(e,9))//1000)
for k,x,b in base:add(k,np.asarray(x)[od],b)
add('r',r,1);add('u',code,1);add('l',L_,1);add('o',O_,2)
add('t0',tx[:,0],2);add('t1',tx[:,1]-tx[:,0],3);add('t2',tx[:,2]-tx[:,0],3)
H=json.dumps(dict(s=secs,n=n,N=len(r),T=len(tx),names=[N[i][0] if i<len(N) else None for i in LB])).encode();raw=len(H).to_bytes(4,'little')+H+b''.join(buf);gz=gzip.compress(raw,9,mtime=0);open(S+'w/net.gz','wb').write(gz)
print('## 基本點',n,'展開',len(r),'三角形',len(tx),'原始 MB',len(raw)/1e6,'壓縮後 MB',len(gz)/1e6)
