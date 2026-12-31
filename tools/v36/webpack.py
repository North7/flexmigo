# one movement worked out by the solver, packed for the page. webpack.py <P> <move> <tag> <loop start> <loop length> <Kskin> <Kcloth> <control points> <out dir>
import sys,json,os,numpy as np,meshoptimizer as mo;from scipy.spatial import cKDTree;from scipy.sparse import coo_matrix,diags
P,mv,tag,st,N,KS,KC,NC,OUT=sys.argv[1:10];FEM=bool(os.environ.get('FEM'));st,N,KS,KC,NC=map(int,(st,N,KS,KC,NC));O=P+'/dl/root/out/';keys=np.load(O+mv+'_drive.npz')['fr'];Mt=np.load('v19/sim/track_%s.npz'%mv)['M'];os.makedirs(OUT,exist_ok=True)
g=np.load(P+'/../web/pageskin.npz' if os.path.exists(P+'/../web/pageskin.npz') else '../web/pageskin.npz');p,J,W,ix,f,k=[g[q] for q in('p','J','W','ix','f','k')];HW=(W/255.*np.isin(J,[11,20])).sum(1)
# weights eased along the skin: the page's own change over within a few mm at the elbow, and a height kept against such a jump cannot be carried by few control points
D=np.zeros((len(p),25));[np.add.at(D,(np.arange(len(p)),J[:,q]),W[:,q]/255.) for q in range(4)];e=np.concatenate([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]);A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(p),)*2).tocsr();A.data[:]=1;A=diags(1/np.asarray(A.sum(1)).ravel())@A
for _ in range(60):D=.4*D+.6*(A@D)
J=np.argsort(-D,1)[:,:4];W=np.take_along_axis(D,J,1);W/=W.sum(1,keepdims=True);W=np.floor(W*255).astype(int);W[:,0]+=255-W.sum(1);J[W==0]=0;SJ,SW=J.copy(),W.copy();W=W/255.
S=np.load(O+tag+'_skin.npy',mmap_mode='r');C=np.concatenate([np.load(O+tag+'L_shorts.npy'),np.load(O+tag+'L_shirt.npy')],1).astype(float);print('solver frames',len(S),'keys',len(keys));V=np.load('v11/body.npz')['V'].astype(float);ph=np.load('../../web/pageskin_f.npz')['p'] if FEM else p
def nrm(X,T):
    c=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);v=np.zeros_like(X);[np.add.at(v,T[:,q],c) for q in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-15)
bn=nrm(V,g['F']);b0=(k[:,:,None]*V[f]).sum(1);q=(k[:,:,None]*bn[f]).sum(1);h=((ph-b0)*q).sum(1)   # height of the page's skin over the coarser one, kept while it bends
at=lambda A,fr:(lambda x,i:(A[i]*(1-(x-i))+A[min(i+1,len(A)-1)]*(x-i)).astype(float))(*(lambda x:(x,int(np.floor(x))))(np.interp(fr,keys,np.arange(1,len(keys)+1))))
ks=[int(q) for q in keys if st<=q<st+N];tk=[(q-st)/N for q in ks];NF=len(ks);bl=.12*N;ex=keys[-1]-st-N;print('moments',NF,'run past the loop',ex)
def loop(A,fr):   # fade from what the second round gave into the first, so the loop has no jump
    t=fr-st;x=at(A,fr)
    if t<min(bl,ex):u=t/min(bl,ex);u=u*u*(3-2*u);x=u*x+(1-u)*at(A,fr+N)
    return x
seam=np.linalg.norm(at(S,st+N)-at(S,st),axis=1)*1e3;print('one round later, skin mm',np.quantile(seam,[.5,.99,1]).round(2),'cloth mm',np.quantile(np.linalg.norm(at(C,st+N)-at(C,st),axis=1)*1e3,[.5,.99,1]).round(2))
# control points of the skin: a thinned mesh whose corners are corners of the page's own skin
i32=np.ascontiguousarray(ix.astype('<u4').ravel());o_=np.zeros_like(i32);r=mo.simplify(o_,i32,np.ascontiguousarray(p.astype('<f4')),len(i32),len(p),12,NC*6,1.0);r=r[0] if isinstance(r,tuple) else r;ct=o_[:r].reshape(-1,3).astype(int);cu=np.unique(ct);mp=-np.ones(len(p),int);mp[cu]=np.arange(len(cu));ct=mp[ct];Q=p[cu];pn=nrm(p,ix);cn=nrm(Q,ct);print('control points',len(cu))
_,c=cKDTree(Q[ct].mean(1)).query(p,k=24);best=np.full(len(p),1e9);bt=np.zeros((len(p),3),int);bk=np.zeros((len(p),3))
for q_ in range(24):
    t=ct[c[:,q_]];a,b,d=Q[t[:,0]],Q[t[:,1]],Q[t[:,2]];e,f_,w=b-a,d-a,p-a;dt=lambda u,v:(u*v).sum(1);ee,ff,ef=dt(e,e),dt(f_,f_),dt(e,f_);d1,d2=dt(e,w),dt(f_,w);D=ee*ff-ef**2+1e-20;v=(ff*d1-ef*d2)/D;u=(ee*d2-ef*d1)/D
    kk=np.maximum(np.stack([1-v-u,v,u],1),0);kk/=kk.sum(1,keepdims=True);r_=np.linalg.norm((kk[:,:,None]*Q[t]).sum(1)-p,axis=1)+.02*np.maximum(-(cn[t[:,0]]*pn).sum(1),0);m=r_<best;best[m]=r_[m];bt[m]=t[m];bk[m]=kk[m]
bq=np.round(bk*255).astype(int);bq[:,0]=255-bq[:,1]-bq[:,2];bk=bq/255.;G=coo_matrix((bk.ravel(),(np.repeat(np.arange(len(p)),3),bt.ravel())),(len(p),len(cu))).tocsr();GtG=(G.T@G+1e-3*diags(np.ones(len(cu)))).tocsc();from scipy.sparse.linalg import splu;LU=splu(GtG)
if FEM:_f=json.load(open('$FLEXMIGO/walker/fem.json'));SC0=np.array(_f['s']);C10=np.array(_f['c1']);C00=np.array(json.load(open('$FLEXMIGO/walker/walk.json'))['c0'])
# clothes: the very garment mesh the page already has (cloth.bin), so nothing of it is sent again
H=np.load('v19/hang.npz');H=dict(H)
if FEM:   # distance to the garment's edge, straight across the cloth and not along the mesh, or the seam drawn at 12 mm from it runs in steps
    for lo_,hi_,T_ in((0,int(H['n0']),H['T'][:int(H['nt0'])]),(int(H['n0']),len(H['X']),H['T'][int(H['nt0']):])):
        e_=np.sort(np.r_[T_[:,:2],T_[:,1:],T_[:,[0,2]]],1);u_,c_=np.unique(e_,axis=0,return_counts=True);b_=u_[c_==1];a_=H['GR'][b_[:,0]];d_=H['GR'][b_[:,1]]-a_;q_=np.where(H['rim'][lo_:hi_]<.05)[0]+lo_
        for i_ in q_:w_=H['GR'][i_]-a_;t_=np.clip((w_*d_).sum(1)/((d_*d_).sum(1)+1e-12),0,1);H['rim'][i_]=np.linalg.norm(w_-t_[:,None]*d_,axis=1).min()
T=H['T'];n=len(H['X']);n0=int(H['n0']);nt0=int(H['nt0'])
def order(m,T,cnt):x=np.ascontiguousarray(T.astype('<u4').ravel());y=np.zeros_like(x);mo.optimize_vertex_cache(y,x,len(x),cnt);return y.reshape(-1,3)
T2=np.r_[order(mo,T[:nt0],n),order(mo,T[nt0:],n)];_,fi=np.unique(T2.ravel(),return_index=True);od=T2.ravel()[np.sort(fi)]
if not FEM:
    wk='$FLEXMIGO/walker/';cb_=open(wk+'cloth.bin','rb').read();M0=json.load(open('v19/cloth.meta'));assert M0['count']==len(od)==n
    def dec(k):a,l,s_=M0[k];return np.frombuffer(np.ascontiguousarray(mo.decode_vertex_buffer(n,s_,cb_[a:a+l])).tobytes(),'u1').reshape(n,s_).copy()
    GR=np.zeros((n,3));GR[od]=dec('p').view('<i2')[:,:3]/1e4;CJ=np.zeros((n,4),int);CJ[od]=dec('j');cw=np.zeros((n,4));cw[od]=dec('w')/255.;print('garment on the page against the one simulated, mm',np.abs(GR-H['GR']).max().round(5)*1e3)
else:
    GW=H['GW'].astype(float);CJ=np.argsort(-GW,1)[:,:4];cw=np.take_along_axis(GW,CJ,1);cw/=cw.sum(1,keepdims=True);cw=np.floor(cw*255);cw[:,0]+=255-cw.sum(1);CJ[cw==0]=0;cw/=255.
    B_=np.einsum('vk,vk->v',cw,SC0[CJ]);t_=np.einsum('vk,vkc->vc',cw,C10[CJ]-SC0[CJ][:,:,None]*C00[CJ]);GR=np.round((H['GR'].astype(float)-t_)/B_[:,None]*1e4)/1e4
uq,cc=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0,return_counts=True);
A_=coo_matrix((np.ones(2*len(uq)),(np.r_[uq[:,0],uq[:,1]],np.r_[uq[:,1],uq[:,0]])),(n,n)).tocsr();dg=np.asarray(A_.sum(1)).ravel();sm=lambda x:.5*x+.5*(A_@x)/dg[:,None]
def back(x,M,J,w,r):B=np.einsum('vk,vkij->vij',w,M[J]);return np.einsum('vij,vj->vi',np.linalg.inv(B[:,:,:3]),x-B[:,:,3])-r
def fwd(o,M,J,w,r):B=np.einsum('vk,vkij->vij',w,M[J]);return np.einsum('vij,vj->vi',B[:,:,:3],r+o)+B[:,:,3]
# the page's own pose at that moment, so that nothing is lost between its bones and the track the solver was driven by
wd=os.environ.get('WK','$FLEXMIGO/walker').rstrip('/')+'/'
if FEM:sys.path.insert(0,P+'/t');import fem_pose as FW;fj=json.load(open(wd+'fem.json'));LF=(fj['lift'].get(mv) or [0]);UP=fj['lift'].get(mv+'Up',0) or 0;C1=np.array(fj['c1']);SC=np.array(fj['s']);GX=(fj.get('grip')or{}).get(mv,0)
PF=np.array(json.load(open(wd+mv+'.json'))['frames']);JC=np.array(json.load(open(wd+'walk.json'))['c0'])
def page(fr):
    x=((fr-st)/N%1)*PF.shape[1];i=int(x);e=x-i;a,b=PF[:,i%PF.shape[1]],PF[:,(i+1)%PF.shape[1]];qa,qb=a[:,:4],b[:,:4].copy();c=(qa*qb).sum(1);qb[c<0]*=-1;c=np.abs(c).clip(0,1);th=np.arccos(c);sn=np.sin(th);w1=np.where(sn>1e-3,np.sin((1-e)*th)/np.maximum(sn,1e-9),1-e)[:,None];w2=np.where(sn>1e-3,np.sin(e*th)/np.maximum(sn,1e-9),e)[:,None];q=qa*w1+qb*w2;q/=np.linalg.norm(q,axis=1,keepdims=True);t=a[:,4:]*(1-e)+b[:,4:]*e
    X,Y,Z,W_=q.T;R=np.stack([1-2*(Y*Y+Z*Z),2*(X*Y-Z*W_),2*(X*Z+Y*W_),2*(X*Y+Z*W_),1-2*(X*X+Z*Z),2*(Y*Z-X*W_),2*(X*Z-Y*W_),2*(Y*Z+X*W_),1-2*(X*X+Y*Y)],1).reshape(-1,3,3)
    if FEM:
        x=((fr-st)/N%1)*len(LF);i=int(x);R,t,_=FW.her(R,t,(LF[i%len(LF)]*(1-x+i)+LF[(i+1)%len(LF)]*(x-i))*1e-3,UP,1.,GX,mv in FW.FLOOR);R=R*SC[:,None,None]
    return np.concatenate([R,(t-np.einsum('bij,bj->bi',R,JC))[:,:,None]],2)
PG={fr:page(fr) for fr in ks};print('page bones against the track, mm',max(np.abs((PG[f_][:,:,:3]@JC[:,:,None])[:,:,0]+PG[f_][:,:,3]-(Mt[f_][:,:,:3]@(C1 if FEM else JC)[:,:,None])[:,:,0]-Mt[f_][:,:,3]).max() for f_ in ks)*1e3)
Rs=[];Rc=[];Cv=[];Ys=[];Yc=[]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from flips import settle_all,graph;GA=graph(ix,len(p))   # skin pressed together in a fold crumples: triangles turned over are eased flat, hands left alone
for fr in ks:
    M=PG[fr];s=loop(S,fr);sn=nrm(s,g['F']);y=(k[:,:,None]*s[f]).sum(1);q=(k[:,:,None]*sn[f]).sum(1);y=y+h[:,None]*q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-12);Ys.append(y)
    x=loop(C,fr);Yc.append(x);Rc.append(back(x,M,CJ,cw,GR));nn=nrm(x,T);y=x;c_=0
    for i in range(1,41):
        y=sm(y)
        if i in(5,40):c_=c_+((y-x)*nn).sum(1)*(260 if i==5 else 75)
    Cv.append(np.clip(.5-c_*.5,0,1))
Ys=settle_all(Ys,ix,p,np.clip(HW*20,0,1));Rs=[LU.solve(G.T@back(Ys[i],PG[fr],J,W,p)) for i,fr in enumerate(ks)]   # where skin lies on skin the two sides touch and do not pass through each other
# deep folds (hip, elbow, knee, armpit) are finer than the control points: the skin points there get one of their own. The list is shared by every movement of a body (own_<body>.npy next to the output)
from flips import turned
nb=coo_matrix((np.ones(3*len(ix)),(np.r_[ix[:,0],ix[:,1],ix[:,2]],np.r_[ix[:,1],ix[:,2],ix[:,0]])),(len(p),)*2).tocsr();nb=nb+nb.T;fo=OUT+'/../own_%s.npy'%('f' if FEM else 'm');nc0=len(cu);cu0=cu.copy();own=np.load(fo) if os.path.exists(fo) else np.zeros(0,int);YS=[turned(Ys[i],ix,GA) for i in range(0,len(ks),3)]
fold=np.zeros(len(p),bool)   # skin lying on skin: there half a millimetre decides which side shows
for i in range(0,len(ks),6):
    n_=nrm(Ys[i],ix);d_,j_=cKDTree(Ys[i]).query(Ys[i],k=16,distance_upper_bound=.004);k_=j_<len(p);j_=np.where(k_,j_,0);fold|=(k_&(np.linalg.norm(p[j_]-p[:,None],axis=2)>.012)&((n_[j_]*n_[:,None]).sum(2)<-.2)).any(1)
for rd in range(3):
    e0=np.max([np.linalg.norm(fwd(G@Rs[i],PG[fr],J,W,p)-Ys[i],axis=1)*1e3 for i,fr in enumerate(ks)],axis=0);o_=(e0>2.2)|(fold&(e0>.35)&(HW<.5))
    for a_,i in enumerate(range(0,len(ks),3)):   # and where the packed skin would crumple though the solved one does not
        t_=turned(fwd(G@Rs[i],PG[ks[i]],J,W,p),ix,GA)&~YS[a_];o_[ix[t_].ravel()]=True
    o_&=HW<.5 if rd else np.ones(len(p),bool);o_=(o_|(np.asarray(nb@o_.astype(float)).ravel()>0));own=np.unique(np.r_[np.where(o_)[0],own]).astype(int);own=own[~np.isin(own,cu0)];print('own points, round',rd,len(own))
    cu=np.r_[cu0,own];bt[own]=(nc0+np.arange(len(own)))[:,None];bq[own]=[255,0,0];bk=bq/255.
    G=coo_matrix((bk.ravel(),(np.repeat(np.arange(len(p)),3),bt.ravel())),(len(p),len(cu))).tocsr();LU=splu((G.T@G+1e-3*diags(np.ones(len(cu)))).tocsc());Rs=[LU.solve(G.T@back(Ys[i],PG[fr],J,W,p)) for i,fr in enumerate(ks)]
np.save(fo,own);print('points of their own',len(own),'control points now',len(cu))
Rs,Rc,Cv=map(np.array,(Rs,Rc,Cv));print('largest offset m, skin',np.abs(Rs).max().round(3),'cloth',np.abs(Rc).max().round(3))
def pca(A,K):
    U,s,Vt=np.linalg.svd(A.reshape(len(A),-1),full_matrices=False);Vk=Vt[:K]*s[:K,None];sc=np.abs(Vk).max(1)/127+1e-30;return U[:,:K]*sc,np.round(Vk/sc[:,None]).astype('i1')
def two(R,K):
    K=min(K,NF);co,ba=pca(R,K-8);c2,b2=pca(R-(co@ba.astype(float)).reshape(R.shape),8);co=np.round(np.c_[co,c2],7);ba=np.r_[ba,b2];return co,ba,(co@ba.astype(float)).reshape(R.shape)
cs,bs,Es=two(Rs,KS);co,bc,Ec=two(Rc,KC);er=[];ec=[];lay=[]
# cloth has a thickness and cannot be inside the skin: where the packed skin comes out through the packed cloth, the cloth there is set that much further out for the whole movement
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from peek import peek
arm=(W*np.isin(J,[9,10,11,18,19,20])).sum(1)>.5;nG=nrm(GR,T);out_=np.zeros(n);Rc0=Rc.copy()
for rd in range(4):
    need=np.zeros(n);cnt=[]
    for i,fr in enumerate(ks):
        k_,d_,t_,_=peek(fwd(G@Es[i],PG[fr],J,W,p),ix,fwd(Ec[i],PG[fr],CJ,cw,GR),T,.006);g_=~arm[k_];cnt.append((g_.sum(),d_[g_].max()*1e3 if g_.any() else 0))
        for q in range(3):np.maximum.at(need,T[t_[g_],q],d_[g_]+.0003)
    print('skin out through the cloth, round',rd,'points a moment, most',max(c[0] for c in cnt),'deepest mm %.1f'%max(c[1] for c in cnt),'cloth points moved',(need>0).sum())
    if rd==3 or not need.any():break
    out_+=need;o_=out_.copy()
    for _ in range(2):o_=np.maximum(o_,.6*sm(o_[:,None])[:,0])
    Rc=Rc0+(o_[:,None]*nG)[None];co,bc,Ec=two(Rc,KC)
Yc=[fwd(Rc[i],PG[fr],CJ,cw,GR) for i,fr in enumerate(ks)]
for i,fr in enumerate(ks):
    er.append(np.linalg.norm(fwd(G@Es[i],PG[fr],J,W,p)-Ys[i],axis=1)*1e3);ec.append(np.linalg.norm(fwd(Ec[i],PG[fr],CJ,cw,GR)-Yc[i],axis=1)*1e3)
er,ec=np.array(er),np.array(ec);print('skin on the page against solver, mm',np.quantile(er,[.5,.95,.999,1]).round(2),'cloth',np.quantile(ec,[.5,.95,.999,1]).round(2));e0=np.array([np.linalg.norm(fwd(G@Rs[i],PG[fr],J,W,p)-Ys[i],axis=1)*1e3 for i,fr in enumerate(ks)]);print('of it from the control points',np.quantile(e0,[.5,.95,.999,1]).round(2));bad=er.max(0)>3;print('worse than 3 mm:',bad.sum(),'where',p[bad][::max(1,bad.sum()//12)].round(2).tolist());hd=HW>.5;print('hands',np.quantile(er[:,hd],[.5,.95,1]).round(2))
def blobber():
    B=bytearray();s={}
    def raw(k,b,*m):s[k]=[len(B),len(b),*m];B.extend(b+b'\0'*(-len(b)%4))
    def vb(k,a):
        a=np.ascontiguousarray(a);pad=(-a.shape[1])%4;a=np.ascontiguousarray(np.c_[a,np.zeros((len(a),pad),a.dtype)]) if pad else a;raw(k,bytes(mo.encode_vertex_buffer(np.frombuffer(a.tobytes(),'<f4'),len(a),a.shape[1])),a.shape[1])
    def ib(k,T,cnt):x=np.ascontiguousarray(T.astype('<u4').ravel());raw(k,bytes(mo.encode_index_buffer(x,len(x),cnt)),len(x))
    return B,s,vb,ib
def basis(vb,ba,K,od):
    a=ba.reshape(K,-1,3)[:,od].transpose(1,0,2).reshape(len(od),-1);[vb('b%d'%(i//60),a[:,i:i+60]) for i in range(0,3*K,60)]
by=lambda a:np.ascontiguousarray(a).view('u1').reshape(len(a),-1)
# shared by every movement: how the page's skin hangs on its control points, and the garment mesh
B,s,vb,ib=blobber();m1=order(mo,ct,nc0);_,fi=np.unique(m1.ravel(),return_index=True);so=np.r_[m1.ravel()[np.sort(fi)],np.arange(nc0,len(cu))];inv=np.zeros(len(cu),int);inv[so]=np.arange(len(so));vb('map',np.c_[by(inv[bt].astype('<u2')),bq[:,1:].astype('u1')]);vb('sj',SJ.astype('u1'));vb('sw',SW.astype('u1'));s['skinCount']=len(p)
if FEM:vb('gp',np.c_[np.round(GR[od]*1e4),np.clip(np.round(H['rim'][od]*1e4),0,32767)].astype('<i2').view('u1').reshape(n,8));vb('gj',CJ[od].astype('u1'));vb('gw',np.round(cw[od]*255).astype('u1'));io=np.zeros(n,int);io[od]=np.arange(n);ib('gi',io[T2],n);s['clothCount']=n;s['shorts']=int(nt0*3)
assert len(so)==len(cu);open(OUT+'/base.bin','wb').write(B);json.dump(s,open(OUT+'/base.json','w'));print('shared file',len(B))
B,s,vb,ib=blobber();ba={};K1=bs.shape[0];K2=bc.shape[0]
B1,s1,vb1,_=B,ba,vb,ib;basis(vb,bs,K1,so);sk=dict(s);s.clear();basis(vb,bc,K2,od);cm=Cv.mean(0);cc,cb=pca(Cv-cm,12);vb('c',np.c_[np.round(cm[od]*127).astype('i1'),cb[:,od].T]);cl=dict(s)
sk.update(k=K1,nf=NF,count=len(cu),co=cs.tolist());cl.update(k=K2,kc=12,nf=NF,count=n,co=np.round(co,7).tolist(),cc=np.round(cc,6).tolist());o_={'tk':tk,'skin':sk,'cloth':cl}
if os.environ.get('POSE'):   # the corrected pose goes along
    d_=json.load(open(wd+mv+'.json'));o_['pose']={'frames':d_['frames'],'bar':d_['bar']}
    if FEM:o_['pose'].update(lift=fj['lift'].get(mv),up=fj['lift'].get(mv+'Up',0),grip=GX)
json.dump(o_,open(OUT+'/%s.json'%mv,'w'),separators=(',',':'));open(OUT+'/%s.bin'%mv,'wb').write(B)
print('movement file',len(B),'of it skin',sum(v[1] for q_,v in sk.items() if q_[0]=='b'),'clothes',sum(v[1] for q_,v in cl.items() if isinstance(v,list) and q_[0] in 'bc' and len(v)==3 and q_ not in('co','cc')),'json',os.path.getsize(OUT+'/%s.json'%mv));np.savez(OUT+'/../check_%s.npz'%mv,skin=np.array(Ys[::4],'f4'),cloth=np.array(Yc,'f4')[::4],skinp=np.array([fwd(G@Es[i],PG[fr],J,W,p) for i,fr in enumerate(ks)][::4],'f4'),clothp=np.array([fwd(Ec[i],PG[fr],CJ,cw,GR) for i,fr in enumerate(ks)][::4],'f4'),ks=ks[::4],T=T,ix=ix,n0=n0,p=p,tk=np.array(tk)[::4])
