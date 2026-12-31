# <move>.bin + cloth meta for one more movement, on the garment mesh already shipped in cloth.bin. args: move simout N NF K Kc
import numpy as np,sys,json,meshoptimizer as mo
sys.path.insert(0,'v11');from kp import posed
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
mv,so=sys.argv[1:3];TAG=sys.argv[8] if len(sys.argv)>8 else '';N,NF,K,Kc=map(int,sys.argv[3:7]);D='v9/';lead=int(sys.argv[7]) if len(sys.argv)>7 else 100
q=np.load('v19/hang.npz')
T=q['T'];nA=len(q['X']);US=np.unique(T);mp=-np.ones(nA,int);mp[US]=np.arange(len(US));T=mp[T];GW=q['GW'][US];n=len(US);n0=int((US<int(q['n0'])).sum());nt0=int(q['nt0']);rim=q['rim'][US]
J=np.argsort(-GW,1)[:,:4];w=np.take_along_axis(GW,J,1);w/=w.sum(1,keepdims=True);Wq=np.floor(w*255).astype(int);Wq[:,0]+=255-Wq.sum(1);w=Wq/255.
def order(t):
    f=t.astype(np.uint32).ravel();x=np.zeros_like(f);mo.optimize_vertex_cache(x,f,len(f),n);return x.reshape(-1,3)
Ts=np.r_[order(T[:nt0]),order(T[nt0:])];_,fi=np.unique(Ts.ravel(),return_index=True);od=Ts.ravel()[np.sort(fi)];o=len(od)
B0=open('v19/cloth.bin','rb').read();M0=json.load(open('v19/cloth.meta'));assert M0['count']==o
def dec(k):
    a,l,st=M0[k];d=np.zeros(o*st,'u1').reshape(o,st);x=mo.decode_vertex_buffer(o,st,B0[a:a+l]);return np.frombuffer(np.ascontiguousarray(x).tobytes(),'u1').reshape(o,st)
p=dec('p').copy().view('<i2')[:,:3]/1e4;a_,b_=dec('j').astype(int),dec('w').astype(int);d_=np.zeros((o,25));e_=np.zeros((o,25));[(np.add.at(d_,(np.arange(o),a_[:,k]),b_[:,k]),np.add.at(e_,(np.arange(o),J[od][:,k]),Wq[od][:,k])) for k in range(4)];print('weights as shipped, off by',np.abs(d_-e_).max());J=J.copy();J[od]=a_;Wq[od]=b_;w=Wq/255.;base=np.zeros((n,3));base[od]=p
m=np.memmap('v19/sim/'+so+'.out','<f4','r');Z=np.asarray(m[:len(m)//(3*nA)*3*nA].reshape(-1,nA,3)[:,US]);Mt=np.load('v19/sim/track_%s.npz'%mv)['M'];print(mv,len(Z),len(Mt))
import os
if os.environ.get('MIX'):   # upper shirt from a second run in which the hem was carried
    m2=np.memmap(D+os.environ['MIX']+'.out','<f4','r');Z2=np.asarray(m2[:len(m2)//(3*nA)*3*nA].reshape(-1,nA,3)[:,US]);L_=min(len(Z),len(Z2));yy=q['GR'][US][:,1];u=np.clip((yy-1.04)/.14,0,1);u=u*u*(3-2*u);u[:n0]=0;Z=Z[:L_]*(1-u)[None,:,None]+Z2[:L_]*u[None,:,None];print('mix',np.linalg.norm(Z2[lead,(yy>1.08)&(yy<1.12)]-np.asarray(m[:len(m)//(3*nA)*3*nA].reshape(-1,nA,3)[lead,US][(yy>1.08)&(yy<1.12)]),axis=1).max().round(3))
e=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0);dg=np.bincount(e.ravel(),minlength=n).astype(float)[:,None]
S=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();sm=lambda x:.5*x+.5*(S@x)/dg
def nrm(x):
    c=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]);v=np.zeros((n,3));[np.add.at(v,T[:,k],c) for k in range(3)];return v/np.linalg.norm(v,axis=1,keepdims=True)
cy=(len(Z)-lead-1)//N;st=lead+(cy-1)*N;ex=len(Z)-1-st-N;print('cycles',cy,'extra',ex,'seam mm',(np.quantile(np.linalg.norm(Z[st+N]-Z[st],axis=1),[.5,.95,1])*1000).round(1))
g=lambda f:(Z[int(f)]*(1-f%1)+Z[min(int(f)+1,len(Z)-1)]*(f%1)).astype(float);gm=lambda f:Mt[int(f)]*(1-f%1)+Mt[min(int(f)+1,len(Mt)-1)]*(f%1)
R=[];C=[];PO=[]
z=np.load('v11/body.npz');SV,SJ,SW,SF=z['V'],z['J'],z['W'],z['F']
grp=np.zeros(25,int);grp[[3,4,5,6,7]]=1;grp[[12,13,14,15,16]]=2
GRc=q['GR'][US]
ss=lambda v,a,b:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
LA=ss(GRc[n0:,1],1.21,1.03)*(1 if mv=='bsquat' else ss(GRc[n0:,2],-.085,-.02))
def lap(M,x,B,y,s,sn,gb):
    # sitting upright: the front of the shirt lies on the belly and the lap instead of being caught in the hip crease. How much depends on how far the hip is bent
    f2=[np.degrees(np.arctan2(-(M[0][:3,:3].T@M[k_][:3,:3])[1,2],(M[0][:3,:3].T@M[k_][:3,:3])[1,1])) for k_ in(3,12)];f2=[max(0,-q_) for q_ in f2];wl=ss(GRc[n0:,0],-.05,.05);a=LA*(wl*ss(f2[0],30,62)+(1-wl)*ss(f2[1],30,62));fl=max(f2);FLX.append(round(float(fl)))
    z0=(np.einsum('vij,vj->vi',B[:,:,:3],GRc)+B[:,:,3])[n0:]
    z=x[n0:]*(1-a)[:,None]+z0*a[:,None];on=a>.002
    if not on.any():return x[n0:]
    yn=nrm(np.r_[y,z])[:n0];ty=cKDTree(y);k=np.where(gb!=2)[0];tb=cKDTree(s[k])
    deep=float(ss(abs(fl),75,115));NI=26+int(50*deep)
    for it in range(NI):
        if it<NI-4:q=(np.minimum(a*3,1)*(.6+.3*deep if it<NI-10 else .35))[:,None];z=z*(1-q)+q*(LS[1]@z)
        P=np.zeros_like(z);i=np.where(on)[0];d,j=ty.query(z[i],k=14 if deep else 3,workers=2);cr=((yn[j]*yn[j[:,:1]]).sum(2).min(1)<-.1)&(deep>0);j=j[:,:3];g=((z[i][:,None]-y[j])*yn[j]).sum(2).min(1);h=(g<.006)&(d[:,0]<.05)&~cr;P[i[h]]=yn[j[h,0]]*(.006-g[h])[:,None]
        d,j=tb.query(z[i],k=3,workers=2);j=k[j];g=((z[i][:,None]-s[j])*sn[j]).sum(2).min(1);h=(g<.009)&(d[:,0]<.05)&~cr;Q=np.zeros_like(z);Q[i[h]]=sn[j[h,0]]*(.009-g[h])[:,None];u=np.linalg.norm(Q,axis=1)>np.linalg.norm(P,axis=1);P[u]=Q[u];z=z+spread(P,1)*np.minimum(a*3,1)[:,None]
    d,j=ty.query(z,k=3);g=((z[:,None]-y[j])*yn[j]).sum(2).min(1);INS.append((int((on&(g<0)&(d[:,0]<.03)).sum()),int(on.sum())));return z
FLX=[]
def spread(P,a):
    m=np.linalg.norm(P,axis=1);P=P*np.minimum(1,.02/np.maximum(m,1e-9))[:,None];m=np.minimum(m,.02)
    for _ in range(4):
        Q=LS[a]@P;mq=np.linalg.norm(Q,axis=1);u=mq>m;P[u]=Q[u];m=np.maximum(m,mq)
    return P
def follow(M,x):
    # squeezed between thigh and belly the simulated shorts get pushed through the leg, so here they ride on the body: skinned, sagging a little underneath, kept off the skin
    B=np.einsum('vk,vkij->vij',w,M[J]);y=(np.einsum('vij,vj->vi',B[:,:,:3],GRc)+B[:,:,3])[:n0]
    s=posed(M,SV,SJ.astype(int),SW);c=np.cross(s[SF[:,1]]-s[SF[:,0]],s[SF[:,2]]-s[SF[:,0]]);sn=np.zeros_like(s);[np.add.at(sn,SF[:,k],c) for k in range(3)];sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-12
    gb=grp[SJ[np.arange(len(SJ)),SW.argmax(1)]];gc=grp[J[:n0,0]];full=np.r_[y,x[n0:]];nn=nrm(full)[:n0]
    y=y+np.c_[0*nn[:,0],-1*np.ones(n0),0*nn[:,0]]*(np.clip(-nn[:,1]-.1,0,1)*np.clip(rim[:n0]/.05,.35,1)*.022*(gc>0))[:,None]
    tr=[(cKDTree(s[gb==k]),np.where(gb==k)[0]) for k in range(3)]
    def spread(P,a):
        m=np.linalg.norm(P,axis=1);P=P*np.minimum(1,.02/np.maximum(m,1e-9))[:,None];m=np.minimum(m,.02)
        for _ in range(4):
            Q=LS[a]@P;mq=np.linalg.norm(Q,axis=1);u=mq>m;P[u]=Q[u];m=np.maximum(m,mq)
        return P
    for it in range(12):
        if it<9:y=.5*y+.5*(LS[0]@y)
        P=np.zeros_like(y)
        for k in range(3):
            i=np.arange(n0) if mv in WIDE else np.where(gc==k)[0];d,j=tr[k][0].query(y[i],k=3,workers=2);ii=tr[k][1][j];g=((y[i][:,None]-s[ii])*sn[ii]).sum(2).min(1);h=(g<.007)&(d[:,0]<.035)&((gc[i]==k)|(g>-.03))   # knees wide apart: the cloth between the legs belongs to the pelvis but the thighs come through it, so every part of the body may push it out;P[i[h]]=sn[ii[h,0]]*(.007-g[h])[:,None]   # knees wide apart: the inner leg of the shorts starts deeper inside the thigh
        y=y+spread(P,0)
    kn=[]
    for r_ in range(5):   # shorts crushed at the crease of the hip: smoothed there only, then laid on the skin again
        nn=nrm(np.r_[y,x[n0:]])[:n0];h=1-_st(.55,.88,np.linalg.norm(LS[0]@(LS[0]@nn),axis=1));h*=rim[:n0]>.012;kn.append(int((h>.5).sum()))
        if kn[-1]==0:break
        for _ in range(5):h=np.maximum(h,(LS[0]@h)*1.12).clip(0,1)
        for _ in range(14):y=y+(.7*h)[:,None]*(LS[0]@y-y)
        P=np.zeros_like(y)
        for k in range(3):
            i=np.where((gc==k)&(h>.05))[0]
            if len(i)==0:continue
            d,j=tr[k][0].query(y[i],k=1,workers=2);ii=tr[k][1][j];g=((y[i]-s[ii])*sn[ii]).sum(1);q=(g<.006)&(d<.03);P[i[q]]=sn[ii[q]]*(.006-g[q])[:,None]
        for _ in range(3):P=.5*P+.5*(LS[0]@P)
        y=y+P
    KN.append(kn[::len(kn)-1] if len(kn)>1 else kn)
    # the shirt lies over the shorts. Only the part joined to the body of the shirt may show; a hem caught between thigh and belly stays tucked under the shorts instead of coming out the other side
    if mv in NEWF:   # the simulated shirt stands as it is; only kept off the redrawn shorts
        z=x[n0:].copy();yn=nrm(np.r_[y,z])[:n0];ty=cKDTree(y);lo=np.where(GRc[n0:,1]<1.14)[0]
        z00=z.copy();D=np.zeros_like(z)
        for it in range(12):   # where the shorts fold back on themselves their direction means nothing: left to the neighbours
            d,j=ty.query(z[lo],k=12,workers=2);cr=(yn[j]*yn[j[:,:1]]).sum(2).min(1)<.25;j=j[:,:3];g=((z[lo][:,None]-y[j])*yn[j]).sum(2).min(1);h=(g<.004)&(g>-.035)&(d[:,0]<.04)&~cr;P=np.zeros_like(z);P[lo[h]]=yn[j[h,0]]*np.minimum(.006-g[h],.012)[:,None]
            if not h.any():break
            D=D+spread(P,1)
            for _ in range(3 if it<8 else 1):D=.4*D+.6*(LS[1]@D)
            z=z00+D
        lw=1-_st(1.08,1.16,GRc[n0:,1])
        for r_ in range(4):   # a side of the shirt caught in the crease of the hip: crumpled spots are eased out
            nn=nrm(np.r_[y,z])[n0:];h=(1-_st(.5,.85,np.linalg.norm(LS[1]@(LS[1]@nn),axis=1)))*lw
            if (h>.5).sum()<12:break
            for _ in range(6):h=np.maximum(h,(LS[1]@h)*1.12).clip(0,1)
            for _ in range(16):z=z+(.7*h)[:,None]*(LS[1]@z-z)
            d,j=ty.query(z,k=1,workers=2);g=((z-y[j])*yn[j]).sum(1);q=(g<.005)&(g>-.03)&(d<.035)&(h>.02);P=np.zeros_like(z);P[q]=yn[j[q]]*(.005-g[q])[:,None]
            for _ in range(3):P=.4*P+.6*(LS[1]@P)
            z=z+P
        for it in range(5):   # last shallow points, straight out
            d,j=ty.query(z[lo],k=3,workers=2);g=((z[lo][:,None]-y[j])*yn[j]).sum(2).min(1);h=(g<.0025)&(g>-.014)&(d[:,0]<.02);P=np.zeros_like(z);P[lo[h]]=yn[j[h,0]]*np.minimum(.0035-g[h],.004)[:,None]
            if not h.any():break
            z=z+spread(P,1)
        return np.r_[y,z]
    if mv not in('press','twist'):return np.r_[y,lap(M,x,B,y,s,sn,gb)]
    z=x[n0:].copy();yn=nrm(np.r_[y,z])[:n0];ty=cKDTree(y)
    def depth(z):
        d,j=ty.query(z,k=3,workers=2);return d[:,0],j[:,0],((z[:,None]-y[j])*yn[j]).sum(2)
    d,j,g=depth(z);out=(g.min(1)>-.010)|(d>.09);G1=LS[1];lab=connected_components(diags(out.astype(float))@G1@diags(out.astype(float)),directed=False)[1];out&=lab==np.bincount(lab[out]).argmax()
    for it in range(8):
        d,j,g=depth(z);P=np.zeros_like(z);h=out&(g.min(1)<.005)&(d<.05);P[h]=yn[j[h]]*(.005-g.min(1)[h])[:,None];P=spread(P,1)*out[:,None]
        h=~out&(g.max(1)>-.010);P[h]=yn[j[h]]*np.maximum(-.010-g.max(1)[h],-.05)[:,None];z=z+P
        if it<5:near=(np.clip(1-(d-.02)/.03,0,1)*.5*out)[:,None];z=z*(1-near)+near*(LS[1]@z)
    d,j,g=depth(z);INS.append((int((out&(g.min(1)<0)&(d<.05)).sum()),int((~out).sum()),int((~out&(g.max(1)>0)).sum())));return np.r_[y,z]
# smoothing weights inside each garment; points on an edge only follow the edge, so hems stay even
WIDE=('wristcurl','revwrist','forearmrot','sumo','goblet','warrior2','tree')
NEWF=('bsquat','situp','row','climber','legraise','crunch','deadbug','squat','lunge','rdl','bentrow','dbrow','revfly','thrust','backext','pulldown','legext','hipabd','hipadd','birddog','abwheel','wristcurl','revwrist','forearmrot','frontsquat','splitsquat','deadlift','kbswing','cablefly','sapulldown','dbpress','skull','goblet','sumo','bridge','goodmorning','incdb','cgbench','uprow','bbcurl','chair','tree','warrior2','warrior1','downdog','cobra')
FOL=NEWF+('birddog','abwheel','crunch','situp','twist','deadbug','legraise','climber','pulldown','row','press','legext','hipabd','hipadd','bsquat');INS=[];uq,ct=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0,return_counts=True);bd=uq[ct==1];isb=np.zeros(n,bool);isb[bd.ravel()]=1
ee=np.r_[uq[~isb[uq[:,0]]],uq[~isb[uq[:,1]]][:,::-1],bd,bd[:,::-1]];LL=coo_matrix((np.ones(len(ee)),(ee[:,0],ee[:,1])),(n,n)).tocsr();from scipy.sparse import diags
LL=diags(1/np.maximum(np.asarray(LL.sum(1)).ravel(),1))@LL;LS=[LL[:n0][:,:n0].tocsr(),LL[n0:][:,n0:].tocsr()]
_st=lambda a,b,q:(lambda u:u*u*(3-2*u))(np.clip((q-a)/(b-a),0,1))
def calm(x):   # only where the cloth is crushed into a knot: normals of neighbours point every way there
    for r_ in range(3):
        nn=nrm(x);h=1-_st(.80,.97,np.linalg.norm(LL@nn,axis=1));h[:n0]=0
        for _ in range(3):h=np.maximum(h,(LL@h)*1.15).clip(0,1)
        for _ in range(8):x=x+(.6*h)[:,None]*(LL@x-x)
    CM.append(int((h>.5).sum()));return x
CM=[];KN=[]
OF=[]
def off(M,x,e=.003):   # shirt that sank a little into the skin (a raised arm squeezes the fold in front of the armpit) comes back out to the surface; anything deeper is a fault of the run and is left alone to be seen
    s=posed(M,SV,SJ.astype(int),SW);c=np.cross(s[SF[:,1]]-s[SF[:,0]],s[SF[:,2]]-s[SF[:,0]]);sn=np.zeros_like(s);[np.add.at(sn,SF[:,k],c) for k in range(3)];sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-12
    # arm and trunk are looked at one by one: raised, their skins run through each other in front of the armpit, and cloth that is outside the one can be deep in the other
    aw=(SW*np.isin(SJ,[8,9,10,11,17,18,19,20])).sum(1);PT=[]
    hw_=(SW*np.isin(SJ,[11,20])).sum(1)>.5   # the hand here is the open one; the page draws it closed round a bar, so it must not push the cloth about
    for q_ in((aw>.45)&~hw_,aw<=.55):
        id_=np.where(q_)[0];rf=q_[SF].any(1)&~q_[SF].all(1);ed=np.zeros(len(s),bool);ed[SF[rf].ravel()]=1;PT.append((cKDTree(s[id_]),id_,ed))
    z=x[n0:].copy();first=0
    for it in range(14):
        P=np.zeros_like(z);big=np.zeros(len(z));bad=0
        for tr,id_,ed in PT:
            d,j=tr.query(z,k=4,distance_upper_bound=.05,workers=2);ok=np.isfinite(d);j=id_[np.minimum(j,len(id_)-1)];g=np.where(ok,((z[:,None]-s[j])*sn[j]).sum(2),1.).max(1);h=(g<e-.001)&(g>-.04)&ok[:,0]&~ed[j[:,0]];bad+=int((h&(g<-.003)).sum())
            u=h&(e-g>big);P[u]=sn[j[u,0]]*np.minimum(e-g[u],.015)[:,None];big[u]=e-g[u]
        first=first or bad
        if not (big>e+.0005).any():break
        z=z+spread(P,1)*(1. if it>8 else .7)
    OF.append((first,bad));return np.r_[x[:n0],z]
XS=[]
for k in range(NF):
    t=k/NF*N;x=g(st+t);bl=N*.12
    if ex>N*.12:                       # the run goes on past one cycle: fade from that into the start
        if t<bl:u=t/bl;u=u*u*(3-2*u);x=u*x+(1-u)*g(st+N+t)
    elif t>N-bl and cy>1:u=(t-(N-bl))/bl;u=u*u*(3-2*u);x=(1-u)*x+u*g(st+t-N)
    M=gm(st+t);x=follow(M,x) if mv in FOL else x;x=calm(x) if mv in('chair','warrior1','downdog','ohp','pullup','pulldown','chinup','legraise','ohext','deadbug') else x;x=off(M,x);XS.append((M,x))
def cover():
    # skin the shirt should lie on and that shows all the same (the cloth went into the fold between arm and chest): bring the very piece of cloth that belongs there back over it and let its surroundings follow. Same amount in every frame, so nothing jumps
    r0=SV;tg=cKDTree(GRc[n0:]);d,i=tg.query(r0,k=1);own=(d<.05)&(rim[n0:][i]>.035)&(r0[:,1]>1.12)&((SW*np.isin(SJ,[10,11,19,20])).sum(1)<.3);op=np.zeros(len(r0));ks=range(0,NF,3)
    for k in ks:
        M,x=XS[k];y=posed(M,SV,SJ.astype(int),SW);c_=np.cross(y[SF[:,1]]-y[SF[:,0]],y[SF[:,2]]-y[SF[:,0]]);sn=np.zeros_like(y);[np.add.at(sn,SF[:,q_],c_) for q_ in range(3)];sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-12
        i=np.where(own)[0];tr=cKDTree(x[n0:]);near=np.min([tr.query(y[i]+sn[i]*t_,k=1,distance_upper_bound=.05,workers=2)[0] for t_ in(0,.008,.018,.032,.05)],0);op[i]+=near>.013
    o_=op>=max(2,.15*len(ks))
    for _ in range(2):o_[SF[o_[SF].any(1)].ravel()]=1
    o_&=own;print('shirt brought back over',int(o_.sum()),'skin points')
    if o_.sum()<12:return
    d,_=cKDTree(r0[o_]).query(GRc[n0:]);core=(d<.012)&(rim[n0:]>.02);a=core.astype(float)
    for k in range(NF):
        M,x=XS[k];B=np.einsum('vk,vkij->vij',w,M[J]);z0=(np.einsum('vij,vj->vi',B[:,:,:3],GRc)+B[:,:,3])[n0:];T_=z0-x[n0:];D=np.where(core[:,None],T_,0)
        for _ in range(60):D=(LS[1]@D)*.975;D[core]=T_[core]*.7+D[core]*.3
        y=x.copy();y[n0:]+=D;XS[k]=(M,off(M,y))
from scipy.ndimage import gaussian_filter1d as _gf
def bridge():   # cloth caught where two parts of the body run into each other (shoulder against neck, arm against chest): it is lifted out and spans the gap in one clean fold
    up=_st(1.10,1.18,GRc[n0:,1]);L2=LS[1]@LS[1];H=[];first=[]
    for M,x in XS:
        nn=nrm(x)[n0:];h=(1-_st(.55,.90,np.linalg.norm(L2@nn,axis=1)))*up;h[h<.15]=0
        for _ in range(7):h=np.maximum(h,(LS[1]@h)*1.10).clip(0,1)
        H.append(h);first.append(int((h>.5).sum()))
    H=_gf(np.array(H),1.6,axis=0,mode='wrap')*1.25;H=np.clip(H,0,1);left=[]
    for k,(M,x) in enumerate(XS):
        h=H[k];x=x.copy()
        if h.max()<.05:left.append(0);continue
        for r_ in range(3):
            for _ in range(24 if r_==0 else 10):x[n0:]+=(.8*h)[:,None]*(L2@x[n0:]-x[n0:])
            x=off(M,x)
        for _ in range(3):x[n0:]+=(.5*h)[:,None]*(LS[1]@x[n0:]-x[n0:])
        XS[k]=(M,x);nn=nrm(x)[n0:];left.append(int(((np.linalg.norm(L2@nn,axis=1)<.7)*up>.5).sum()))
    print('caught cloth before',first[::4],'after',left[::4])
bridge()
if os.environ.get("COVER"):cover()
np.savez("v19/sim/%s.xs.npz"%mv,X=np.array([x for _,x in XS],"f4"),M=np.array([m_ for m_,_ in XS]))
if os.environ.get("DUMP"):np.savez("v19/sim/%s.xs.npz"%mv,X=np.array([x for _,x in XS],"f4"),M=np.array([m_ for m_,_ in XS]));print("bytes dumped",len(XS));sys.exit()
for k in range(NF):
    M,x=XS[k];B=np.einsum('vk,vkij->vij',w,M[J]);R.append(np.einsum('vij,vj->vi',np.linalg.inv(B[:,:,:3]),x-B[:,:,3])-base);nn=nrm(x);y=x;c=0;PO.append((M,x))
    for i in range(1,41):
        y=sm(y)
        if i in(5,40):c=c+((y-x)*nn).sum(1)*(260 if i==5 else 75)
    C.append(np.clip(.5-c*.5,0,1))
print('shirt: still inside, tucked, tucked but showing',INS[::4],FLX[::4]);R=np.array(R);C=np.array(C);print('knots in shorts before/after',KN[::4],'\ncalmed points',CM[::4],'sunk in, after',OF[::4]);print('largest offset m',np.abs(R).max().round(3),'over range',(np.abs(R)>.327).sum());print('offset mm',np.quantile(np.linalg.norm(R,axis=2)*1000,[.5,.95,.999]).round(0),'nan',np.isnan(R).sum())
def pca(A,K):
    U,s,Vt=np.linalg.svd(A.reshape(len(A),-1),full_matrices=False);Vk=Vt[:K]*s[:K,None];sc=np.abs(Vk).max(1)/127;return U[:,:K]*sc,np.round(Vk/sc[:,None]).astype('i1')
K2=8;co,ba=pca(R,K-K2);c2,b2=pca(R-(co@ba.astype(float)).reshape(R.shape),K2);co=np.c_[co,c2];ba=np.r_[ba,b2]   # the last few carry what rounding lost in the first
er=np.linalg.norm((co@ba.astype(float)).reshape(R.shape)-R,axis=2)*1000;print('err mm',np.quantile(er,[.5,.95,.999]).round(2))
cm=C.mean(0);cc,cb=pca(C-cm,Kc);blob=bytearray();s={'k':K,'kc':Kc,'nf':NF}
def put(k,a):
    a=np.ascontiguousarray(a);pad=(-a.shape[1])%4
    if pad:a=np.ascontiguousarray(np.c_[a,np.zeros((o,pad),a.dtype)])
    en=bytes(mo.encode_vertex_buffer(np.frombuffer(a.tobytes(),'<f4'),o,a.shape[1]));s[k]=[len(blob),len(en),a.shape[1]];blob.extend(en+b'\0'*(-len(en)%4))
BA=ba.reshape(K,n,3)[:,od].transpose(1,0,2).reshape(o,-1)
for i in range(0,3*K,60):put('b%d'%(i//60),BA[:,i:i+60])
put('c',np.c_[np.round(cm[od]*127).astype('i1'),cb[:,od].T]);s['co']=np.round(co,7).tolist();s['cc']=np.round(cc,6).tolist()
z=np.load('v11/body.npz');SV,SJ,SW=z['V'],z['J'],z['W'];hid=np.ones(len(z['A']),bool);AJ=[8,9,10,11,17,18,19,20];caw=(w*np.isin(J,AJ)).sum(1)[n0:];saw=(SW*np.isin(SJ,AJ)).sum(1);RL=np.where(caw>.35,.11,.055)   # deep inside a sleeve; just under the collar and hem
# skin around the shoulder that belongs under the shirt: where arm and chest are pressed into each other it may come in front of the cloth, so it is judged by the piece of cloth it wore at the start
C0=np.array(json.load(open('v11/web/walk.json'))['c0']);arm_out=np.zeros(len(SV),bool)
for s_,a_,b_ in((1,8,9),(-1,17,18)):   # how far down the upper arm: past the armpit the arm is always drawn, whatever the sleeve does
    u_=C0[b_]-C0[a_];L_=np.linalg.norm(u_);t_=(SV-C0[a_])@(u_/L_);q_=SV-C0[a_]-t_[:,None]*(u_/L_);pit=(-q_[:,1]*.7-q_[:,0]*s_*.7)/(np.linalg.norm(q_,axis=1)+1e-9);arm_out|=(saw>.4)&(SV[:,0]*s_>0)&(t_>np.where(pit>.3,.15,.07))
print('arm always drawn',int(arm_out.sum()),'of',int((saw>.4).sum()))
_d,_i=cKDTree(GRc[n0:]).query(SV,k=1);nk=(np.hypot(SV[:,0],SV[:,2]-C0[2][2])<.125)&(SV[:,1]>1.385);print('joints',C0[2].round(3),C0[8].round(3),'round the neck',int(nk.sum()));own=(_d<.05)&(~nk|(rim[n0:][_i]>.09))&(rim[n0:][_i]>np.where(caw[_i]>.35,.12,.055))&(SV[:,1]>1.2);bad=np.zeros(len(SV));FR=[]
# chest and upper back seen through the neck when the collar hangs open: drawn as soon as the cloth ever leaves them
peek=np.where((np.abs(SV[:,0])<.115)&(SV[:,1]>1.17)&(saw<.4))[0];gapm=np.zeros(len(peek))
# knees wide apart: the leg of the shorts stands open at the inner thigh and one looks into it. Thigh skin that the shorts ever leave by more than 16 mm is drawn
peek2=np.where((SV[:,1]>.50)&(SV[:,1]<.99)&(saw<.4))[0] if mv in WIDE else np.zeros(0,int);gap2=np.zeros(len(peek2))
for M,x in PO[::3]:
    y=posed(M,SV,SJ.astype(int),SW);c=np.zeros(len(y),bool)
    for a in(slice(0,n0),slice(n0,n)):
        d,i=cKDTree(x[a]).query(y,k=1,distance_upper_bound=.05,workers=2);k=np.isfinite(d);c[k]|=rim[a][i[k]]>(RL[i[k]] if a.start else .06 if mv in FOL else .022)
        if a.start:k2=k&nk;c[k2]=rim[a][i[k2]]>.09
    gapm=np.maximum(gapm,cKDTree(x[n0:]).query(y[peek],k=1,workers=2)[0])
    if len(peek2):gap2=np.maximum(gap2,cKDTree(x[:n0]).query(y[peek2],k=1,workers=2)[0])
    # nothing outside this point: looking out along the skin's normal no cloth comes by, and none lies on it either. The neck or a sleeve has slid off here, so the skin has to show
    c_=np.cross(y[SF[:,1]]-y[SF[:,0]],y[SF[:,2]]-y[SF[:,0]]);sn=np.zeros_like(y);[np.add.at(sn,SF[:,k],c_) for k in range(3)];sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-12
    i=np.where(c&hid)[0];tr=cKDTree(x);near=np.min([tr.query(y[i]+sn[i]*t_,k=1,distance_upper_bound=.05,workers=2)[0] for t_ in(-.045,-.034,-.024,-.015,-.007,0,.006,.012,.02,.03,.045,.06)],0);op=np.zeros(len(y),bool);op[i]=near>.013
    if op.any():f_=op[SF].any(1);op[SF[f_].ravel()]=1
    far=np.linalg.norm(x[n0:][_i]-y,axis=1)>.14;bad+=own&far&op;hid&=(c&~op)|(own&~far)
hid[(SV[:,1]<.57)|arm_out]=0;hid[peek[gapm>.014]]=0;hid[peek2[gap2>.016]]=0;print('seen inside the legs of the shorts',int((gap2>.016).sum()),'of',len(peek2));print('seen through the collar',int((gapm>.014).sum()),'of',len(peek))
print('skin under the shirt kept hidden',int((own&hid).sum()),'of',int(own.sum()));h=np.packbits(hid);s['hid']=[len(blob),len(h)];blob+=h.tobytes()+b'\0'*(-len(h)%4)
open('v19/mov/%s.bin'%(mv+TAG),'wb').write(blob);json.dump(s,open('v19/mov/%s.cloth.json'%(mv+TAG),'w'),separators=(',',':'));print('bytes',len(blob),'hidden',hid.mean().round(3))
