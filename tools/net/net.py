# 全身一張連續的網：張開手腳→包一層平順表面→左半身排四邊形→鏡射→帶回原姿勢。 blender -b --python net.py -- 格子mm
import bpy,numpy as np,json,time,sys,openvdb as vdb,collections
from mathutils.bvhtree import BVHTree
arg=lambda k,d:type(d)(sys.argv[sys.argv.index(k)+1]) if k in sys.argv else d
SEEDS=[int(x) for x in arg('--seeds','3').split(',')];PROBE='--probe' in sys.argv
CELL=float(sys.argv[sys.argv.index('--')+1])*1e-3
S='$WORK/net/';t0=time.time();say=lambda *a:print('##',f'{time.time()-t0:.1f}s',*a,flush=True)
N=json.load(open(S+'out/names.json'));B=json.loads(json.load(open(S+'q/bones.json'))['res']);c0=np.array(B['c0']);NB=len(c0)
AX=np.fromfile(S+'out/ax.bin',np.float32).reshape(3,-1,4);hid=AX[1,:,0]>.5;win=AX[1,:,1]>.5
V,NR,F,A=[],[],[],[];o=0
for l in(0,1,2,3):
    P=np.fromfile(S+f'out/L{l}.pos',np.int32).reshape(-1,4);f=np.fromfile(S+f'out/L{l}.idx',np.uint32).reshape(-1,3).astype(int);a=np.fromfile(S+f'out/A{l}.bin',np.float32).reshape(len(P),-1)
    V.append(P[:,:3]*1e-4);NR.append(np.fromfile(S+f'out/L{l}.nor',np.float32).reshape(-1,3));A.append(np.c_[a,P[:,3]]);F.append(f+o);o+=len(P)
V,NR,F,A=map(np.concatenate,(V,NR,F,A));A=np.nan_to_num(A.astype(np.float64))
W=np.zeros((len(V),NB));J=np.rint(A[:,:4]).astype(int)
for i in range(4):np.add.at(W,(np.arange(len(V)),J[:,i]),A[:,4+i])
W/=W.sum(1,keepdims=True)
pid=A[F[:,0],-1].astype(int);c=V[F].mean(1);st=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
cut=win[pid]&(c[:,2]>.05)&(c[:,1]<1.30)&(abs(c[:,0])<.026+(.079-.026)*st(.88,1.12,c[:,1]))
wr0=c0[11];a0=(c0[11]-c0[9])/np.linalg.norm(c0[11]-c0[9]);ca=c.copy();ca[:,0]=abs(ca[:,0]);hh=np.where((ca[:,0]>.19)&(ca[:,1]<1.),((ca-wr0)*a0).sum(1),-9);sk=pid==634
ok=~hid[pid]&~cut&(c[:,1]<1.60)&np.where(sk,hh>-.016,hh<.004);F=F[ok];pid=pid[ok]
nrm=lambda x:x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
# 張開：腿 9 度、手 32 度
def rz(C,d):
    d=np.radians(d);M=np.eye(4);R=np.array([[np.cos(d),-np.sin(d),0],[np.sin(d),np.cos(d),0],[0,0,1]]);M[:3,:3]=R;M[:3,3]=C-R@C;return M
MB=np.tile(np.eye(4),(NB,1,1))
for a,b,j,d in((3,8,3,9),(12,17,12,-9),(8,12,8,32),(17,21,17,-32)):MB[a:b]=rz(c0[j],d)
def skin(W,P,inv=False):
    M=np.einsum('ij,jkl->ikl',W,MB);M=np.linalg.inv(M) if inv else M;return np.einsum('ikl,il->ik',M[:,:3,:3],P)+M[:,:3,3]
V=skin(W,V);f_=V[F];n_=nrm(np.einsum('ikl,il->ik',np.einsum('ij,jkl->ikl',W,MB)[:,:3,:3],nrm(NR)))
# 大三角形照法線鼓圓
own=np.arange(len(F));nV,nN=V,n_;W0=np.zeros((len(F),3,3))+np.eye(3);f=F.copy()
for lv in range(3):
    e=np.linalg.norm(nV[f]-nV[np.roll(f,-1,1)],axis=2).max(1);big=e>.007
    if not big.any():break
    g=f[big];m=[]
    for i,j in((0,1),(1,2),(2,0)):
        a,b,na,nb=nV[g[:,i]],nV[g[:,j]],nN[g[:,i]],nN[g[:,j]];c_=(a+b)/2;d=.5*(((c_-a)*na).sum(1)[:,None]*na+((c_-b)*nb).sum(1)[:,None]*nb);h=np.linalg.norm(d,axis=1,keepdims=True);d*=np.minimum(1,.004/np.maximum(h,1e-9));m.append(len(nV)+np.arange(len(g)));nV=np.r_[nV,c_-d];nN=np.r_[nN,nrm(na+nb)]
    a,b,c_=g.T;x,y,w=m;wb=W0[big];wm=[(wb[:,i]+wb[:,j])/2 for i,j in((0,1),(1,2),(2,0))]
    nf=np.concatenate([np.c_[a,x,w],np.c_[x,b,y],np.c_[w,y,c_],np.c_[x,y,w]]);nw=np.concatenate([np.stack(q,1) for q in((wb[:,0],wm[0],wm[2]),(wm[0],wb[:,1],wm[1]),(wm[2],wm[1],wb[:,2]),(wm[0],wm[1],wm[2]))])
    f=np.r_[f[~big],nf];W0=np.r_[W0[~big],nw];own=np.r_[own[~big],np.tile(own[big],4)]
bvh0=BVHTree.FromPolygons(nV.tolist(),f.tolist());V0,fS=nV,f
# 脖子根部的開口用一顆藏在裡面的塞子堵住，免得包進胸腔
for s in(1,-1):
    a,b=np.meshgrid(np.linspace(0,2*np.pi,33)[:-1],np.linspace(.02,np.pi-.02,17));s_=np.stack([np.sin(b)*np.cos(a),np.cos(b),np.sin(b)*np.sin(a)],-1).reshape(-1,3)*[.036,.032,.036]+[s*.05,1.403,.012];i,j=np.meshgrid(np.arange(32),np.arange(16));A_,B_,C_,D_=[((j+y)*32+(i+x)%32).ravel()+len(nV) for x,y in((0,0),(1,0),(1,1),(0,1))];nV=np.r_[nV,s_];f=np.r_[f,np.c_[A_,B_,C_],np.c_[A_,C_,D_]]
bvh=BVHTree.FromPolygons(nV.tolist(),f.tolist());say('原始表面',len(f))
# 手、腳用小一點的球
wr=skin(np.eye(NB)[[11]],c0[[11]])[0];el=skin(np.eye(NB)[[9]],c0[[9]])[0];ax=(wr-el)/np.linalg.norm(wr-el);an=skin(np.eye(NB)[[6]],c0[[6]])[0]
def zone(p):
    q=p.copy();q[...,0]=abs(q[...,0]);h=((q-wr)*ax).sum(-1)*(q[...,0]>.3)-9*(q[...,0]<=.3);return st(-.035,-.005,h),st(.095,.065,q[...,1]),h
def aver(E,n):
    dg=np.maximum(np.bincount(E.ravel(),minlength=n),1)[:,None];return lambda x:np.stack([np.bincount(E[:,0],x[E[:,1],i],n)+np.bincount(E[:,1],x[E[:,0],i],n) for i in range(x.shape[1])],1)/dg
def nor(p,qd):
    n=np.cross(p[qd[:,2]]-p[qd[:,0]],p[qd[:,3]]-p[qd[:,1]]);return nrm(np.stack([np.bincount(qd.ravel(),np.repeat(n[:,i],4),len(p)) for i in range(3)],1))
import os
ST=S+'q/st1.npz'
if os.path.exists(ST) and '--new' not in sys.argv:z_=np.load(ST);p,qd=z_['p'],z_['qd']
else:
    vx=.003;u,inv=np.unique(f,return_inverse=True);p=nV[u]/vx;g=vdb.FloatGrid.createLevelSetFromPolygons(p.astype(np.float32),triangles=inv.reshape(-1,3).astype(np.uint32),halfWidth=.0115/vx+1)
    lo=np.floor(nV[u].min(0)/vx).astype(int)-5;hi=np.ceil(nV[u].max(0)/vx).astype(int)+5;D=np.zeros(hi-lo,np.float32);g.copyToArray(D,ijk=tuple(int(x) for x in lo));D=abs(D)*vx
    G_=np.stack(np.meshgrid(*[np.arange(lo[i],hi[i])*vx for i in range(3)],indexing='ij'),-1);zh,zf,_=zone(G_);RB=.011+(.0030-.011)*zh+(.006-.011)*zf*(1-zh);r=.003-.0014*zh-.001*zf*(1-zh);del G_
    # 六個方向都被擋住的地方算身體裡面
    so=D<.0035;ins=np.ones(D.shape,bool)
    for a in(0,1,2):
        for s in(1,-1):ins&=np.moveaxis(np.logical_or.accumulate(np.moveaxis(so,a,0)[::s],0)[::s],0,a)
    X=np.arange(lo[0],hi[0])*vx;Y=np.arange(lo[1],hi[1])*vx;ins&=((abs(X)<.15)[:,None,None]&((Y>.86)&(Y<1.50))[None,:,None])
    out=np.zeros(D.shape,bool);free=(D>=np.minimum(RB,D.max()-1e-5))&~ins;out[0]=free[0]
    for k in range(60):
        n0=out.sum()
        for a in(0,1,2):
            for s in(1,-1):
                o_=np.moveaxis(out,a,0)[::s];q=np.moveaxis(free,a,0)[::s]
                for i in range(1,len(o_)):o_[i]|=o_[i-1]&q[i]
        if out.sum()==n0:break
    free=(D>=r)&~ins;bud=RB-r
    for k in range(5):
        g_=out.copy()
        for a in(0,1,2):
            a_=np.moveaxis(g_,a,0);b_=np.moveaxis(out,a,0);a_[1:]|=b_[:-1];a_[:-1]|=b_[1:]
        out=out|(g_&free&(bud>k*vx))
    G=np.where(out,D-r,np.minimum(D-r,-.02*vx)).astype(np.float32);G[~out&(free|ins)]=-.5*vx
    h=vdb.FloatGrid();h.background=float(G.max());h.copyFromArray(G,ijk=tuple(int(x) for x in lo));pt,tr,qd=h.convertToPolygons(isovalue=0.,adaptivity=0.);p=np.asarray(pt,float)*vx;qd=np.asarray(qd).astype(int).reshape(-1,4);say('包好',len(p))
    # 只留最大的一塊
    E=np.unique(np.sort(np.concatenate([qd[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);l=np.arange(len(p))
    while 1:
        m=np.minimum(l[E[:,0]],l[E[:,1]]);l2=l.copy();np.minimum.at(l2,E[:,0],m);np.minimum.at(l2,E[:,1],m);l2=l2[l2]
        if (l2==l).all():break
        l=l2
    big=np.bincount(l).argmax();qd=qd[l[qd[:,0]]==big];uu,i=np.unique(qd,return_inverse=True);p=p[uu];qd=i.reshape(-1,4)
    E=np.unique(np.sort(np.concatenate([qd[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0)
    av=aver(E,len(p))
    for _ in range(3):p=.5*p+.5*av(p)
    n=nor(p,qd)
    if (p*n).sum()<0:qd=qd[:,::-1];n=-n
    for _ in range(3):n=nrm(n+av(n))
    zh,zf,_=zone(p);r=.003-.0014*zh-.001*zf*(1-zh);d=np.zeros(len(p))
    for i in range(len(p)):
        h_=bvh.ray_cast(p[i]+n[i]*.002,-n[i],r[i]*2.2+.002);d[i]=((p[i]-h_[0])@n[i]) if h_[0] is not None else r[i]
    d=np.clip(d,r*.35,r*1.6)
    for _ in range(4):d=.5*d+.5*av(d[:,None])[:,0]
    p=p-n*d[:,None];k=(1-.75*zh)[:,None]
    for _ in range(20):p=p+.55*k*(av(p)-p);p=p-.56*k*(av(p)-p)
    np.savez(ST,p=p,qd=qd)
E=np.unique(np.sort(np.concatenate([qd[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);av=aver(E,len(p));px=p.copy();px[:,0]=abs(px[:,0]);sh=c0[8]
ball=lambda c,a,b:1-st(a,b,np.linalg.norm(px-np.array(c),axis=1))
fl=np.maximum(ball((.065,1.435,.0),.045,.085),ball((sh[0]+.005,sh[1]-.085,.0),.035,.075));on=fl>0;say('填平範圍',on.sum())
for _ in range(90):
    n=nor(p,qd)if _%15==0 else n
    d=av(p)-p;h=(d*n).sum(1,keepdims=True);p=p+fl[:,None]*.6*(d-h*n+np.where(h>0,h,h*.35)*n)
say('表面',len(p));tri=np.r_[qd[:,[0,1,2]],qd[:,[0,2,3]]]
# 左半身；手腳先放大再排格子，排完縮回去，格子就比較小
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;import bmesh
def scale(p,inv=False):
    q=p.copy();h=((p-wr)*ax).sum(1)*(p[:,0]>.3)-9*(p[:,0]<=.3);return q
me=bpy.data.meshes.new('m');me.from_pydata(p.tolist(),[],qd.tolist());bm=bmesh.new();bm.from_mesh(me);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces[:])
bmesh.ops.dissolve_degenerate(bm,dist=2e-5,edges=bm.edges[:])
for it in range(12):
    bad={v for e in bm.edges if len(e.link_faces)>2 or len(e.link_faces)==0 for v in e.verts}|{v for v in bm.verts if not v.link_faces or (not v.is_manifold and not (v.is_boundary and sum(e.is_boundary for e in v.link_edges)==2))}|{v for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous for v in e.verts}
    say('瑕疵點',len(bad))
    if not bad:break
    if it==0:say([tuple(round(c,3) for c in v.co) for v in list(bad)[:8]])
    bmesh.ops.delete(bm,geom=list(bad),context='VERTS');es=[e for e in bm.edges if e.is_boundary and not all(abs(v.co.x)<1e-4 or v.co.y>1.57 for v in e.verts)]
    bmesh.ops.holes_fill(bm,edges=es,sides=60);bmesh.ops.triangulate(bm,faces=[x for x in bm.faces if len(x.verts)>3])
bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
# 只留最大的一塊
seen=set();best=[]
for f0 in bm.faces:
    if f0 in seen:continue
    st_=[f0];seen.add(f0);c=[]
    while st_:
        x=st_.pop();c.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y not in seen:seen.add(y);st_.append(y)
    best=c if len(c)>len(best) else best
ks=set(best);bmesh.ops.delete(bm,geom=[x for x in bm.faces if x not in ks],context='FACES');say('半身',len(bm.faces),'邊界邊',sum(e.is_boundary for e in bm.edges))
# 放大係數沿著手臂往外慢慢變大（用積分，保證不會翻面）
HS,FS=1.75,1.25
def warp(q):
    q=q.copy();h=((q-wr)*ax).sum(1)*(q[:,0]>.3)-9*(q[:,0]<=.3);s=1+(HS-1)*st(-.04,.03,h);b=q-wr;al=(b*ax).sum(1);per=b-al[:,None]*ax;tb=np.linspace(-.04,.3,400);cu=np.cumsum(1+(HS-1)*st(-.04,.03,tb))*(tb[1]-tb[0]);cu=cu-.04-cu[0];al2=np.where(al>-.04,np.interp(al,tb,cu),al);k=h>-.04;q[k]=(wr+per*s[:,None]+al2[:,None]*ax)[k]
    k=q[:,1]<.10;s=1+(FS-1)*st(.10,.06,q[:,1]);tb=np.linspace(-.02,.10,300);cu=np.cumsum((1+(FS-1)*st(.10,.06,tb))[::-1])[::-1]*(tb[1]-tb[0]);y=.10-np.interp(q[:,1],tb,cu);q2=np.c_[an[0]+(q[:,0]-an[0])*s,y,an[2]+(q[:,2]-an[2])*s];q[k]=q2[k];return q
bm.verts.ensure_lookup_table();hp=np.array([v.co[:] for v in bm.verts]);hf=np.array([[v.index for v in x.verts] for x in bm.faces]);bm.verts.index_update();hf=np.array([[v.index for v in x.verts] for x in bm.faces]);hw=warp(hp)
me=bpy.data.meshes.new('h');me.from_pydata((hw*100).tolist(),[],hf.tolist());ob=bpy.data.objects.new('h',me);sc.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
area=sum(x.area for x in me.polygons);base=me.copy()
def run(seed):
    ob.data=base.copy();bpy.ops.object.quadriflow_remesh(target_faces=int(area/CELL**2/1e4),mode='FACES',seed=seed,use_preserve_boundary=True);me=ob.data
    q=np.array([v.co[:] for v in me.vertices])/100;qf=np.array([list(x.vertices) for x in me.polygons if len(x.vertices)==4])
    E_=np.sort(np.concatenate([qf[:,[i,(i+1)%4]] for i in range(4)]),1);E_,c_=np.unique(E_,axis=0,return_counts=True);b_=np.zeros(len(q),bool);b_[E_[c_==1].ravel()]=True;dg=np.bincount(E_.ravel(),minlength=len(q));tor=(q[:,1]>.9)&(q[:,1]<1.5)&(q[:,0]<.17)
    oth=(b_&(q[:,0]>.002)&(q[:,1]<1.55)).sum();sb_=((dg!=4)&~b_);fr=(sb_&tor&(q[:,2]>.03)).sum();ms=((dg!=3)&b_&tor).sum();mf=((dg!=3)&b_&tor&(q[:,2]>.03)).sum();al=sb_.sum();nr=(sb_&tor&(q[:,0]<.05)).sum()
    print('## 起點',seed,'面',len(qf),'中線歪',oth,'中線錯位',ms,'其中正面',mf,'壞點',int((~np.isfinite(q)).any(1).sum()),'軀幹正面特殊點',fr,'靠中線',nr,'全部',al,flush=True);return q,qf
if PROBE:
    for s_ in SEEDS:
        run(s_)
    sys.exit()
q,qf=run(SEEDS[0])
# 從放大的空間帶回來
tb=BVHTree.FromPolygons(hw.tolist(),hf.tolist());back=np.zeros_like(q)
def bary(p,a,b,c):
    e1,e2,e3=b-a,c-a,p-a;d11,d12,d22,d31,d32=e1@e1,e1@e2,e2@e2,e3@e1,e3@e2;dn=max(d11*d22-d12*d12,1e-22);v,w=(d22*d31-d12*d32)/dn,(d11*d32-d12*d31)/dn;x=np.clip([1-v-w,v,w],0,1);return x/x.sum()
for i,x in enumerate(q):y,_,t,_=tb.find_nearest(x);b=bary(np.array(y),*hw[hf[t]]);back[i]=b@hp[hf[t]]
q=back;Eq=np.sort(np.concatenate([qf[:,[i,(i+1)%4]] for i in range(4)]),1);Eu,ct=np.unique(Eq,axis=0,return_counts=True);bd=np.zeros(len(q),bool);bd[Eu[ct==1].ravel()]=True;mid=bd&(abs(q[:,0])<.004);q[mid,0]=0;say('中線點',mid.sum(),'其他邊界',(bd&~mid).sum())
# 鏡射
m=q*[-1,1,1];idx=np.where(mid,np.arange(len(q)),len(q)+np.arange(len(q)));q=np.r_[q,m];qf=np.r_[qf,idx[qf][:,::-1]];uu,i=np.unique(qf,return_inverse=True);q=q[uu];qf=i.reshape(-1,4)
Eu=np.unique(np.sort(np.concatenate([qf[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);av=aver(Eu,len(q));sb=BVHTree.FromPolygons(p.tolist(),tri.tolist());zh,zf,_=zone(q);k=(.5*(1-.6*zh))[:,None]
deg=np.bincount(qf.ravel(),minlength=len(q));top=q[:,1]>1.575
for _ in range(14):
    x=q+k*(av(q)-q);x[top]=q[top];x[abs(q[:,0])<1e-6,0]=0;q=np.array([sb.find_nearest(y)[0][:] for y in x])
for _ in range(4):
    x=q+k*(av(q)-q);x[top]=q[top];x[abs(q[:,0])<1e-6,0]=0;q=x;x=q-1.02*k*(av(q)-q)*.6;x[top]=q[top];x[abs(q[:,0])<1e-6,0]=0;q=x
qx=q.copy();qx[:,0]=abs(qx[:,0]);ar=(1-st(.04,.075,np.linalg.norm(qx-np.array([c0[8][0]+.01,c0[8][1]-.085,.0]),axis=1)))[:,None]*.6
for _ in range(14):q=q+ar*(av(q)-q)
say('特殊點（不是四條線交會）',(deg!=4).sum(),'/',len(q));np.savez(S+'q/net.npz',q=q,qf=qf,p=p,tri=tri)
# 細分一次（Catmull-Clark），線和面都變成圓滑曲線
me=bpy.data.meshes.new('q');me.from_pydata(q.tolist(),[],qf.tolist());ob=bpy.data.objects.new('q',me);sc.collection.objects.link(ob);md=ob.modifiers.new('s','SUBSURF');md.levels=md.render_levels=1;md.boundary_smooth='PRESERVE_CORNERS';dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg).to_mesh()
sp=np.array([v.co[:] for v in e.vertices]);sf=np.array([list(x.vertices) for x in e.polygons]);nq,nf=len(q),len(qf);say('細分',len(sp),len(sf))
# 哪些是原來的點、邊中點、面中心：看每個小四邊形含哪一種
kind=np.full(len(sp),1);d2=np.bincount(sf.ravel(),minlength=len(sp));
from mathutils.kdtree import KDTree
print('## 前幾個面',sf[:4].tolist(),nq,nf,len(Eu))
np.savez(S+'q/sub.npz',sp=sp,sf=sf,nq=nq,nf=nf,ne=len(Eu))
# 帶資料：骨架權重、哪一塊、女生位移
sn=nor(sp,sf);sn=sn if (sn*sp).sum()>0 else -sn;ti=np.zeros(len(sp),int);bc=np.zeros((len(sp),3));ds=np.zeros(len(sp))
for i,x in enumerate(sp):
    y,_,t,ds[i]=bvh0.find_nearest(x);bc[i]=bary(np.array(y),*V0[fS[t]])@W0[t];ti[i]=own[t]
Es=np.unique(np.sort(np.concatenate([sf[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);av=aver(Es,len(sp));w=np.einsum('ij,ijk->ik',bc,W[F[ti]])
zh2=zone(sp)[0][:,None]
for _ in range(60):w=w+(.5*(1-zh2)+.0*zh2)*(av(w)-w)
for _ in range(6):w=w+.5*zh2*(av(w)-w)
o_=np.argsort(-w,1)[:,:4];w4=np.take_along_axis(w,o_,1);w4/=w4.sum(1,keepdims=True);wd=np.zeros_like(w);np.put_along_axis(wd,o_,w4,1)
rest=skin(wd,sp,True);lab=pid[ti];u_,l=np.unique(lab,return_inverse=True);n=len(sp)
# 太小的零星色塊併到旁邊
co=np.arange(n);se=Es[l[Es[:,0]]==l[Es[:,1]]]
while 1:
    m=np.minimum(co[se[:,0]],co[se[:,1]]);c2=co.copy();np.minimum.at(c2,se[:,0],m);np.minimum.at(c2,se[:,1],m);c2=c2[c2]
    if (c2==co).all():break
    co=c2
l=l.copy();sm=np.bincount(co,minlength=n)[co]<90;say('零星點併掉',sm.sum());l[sm]=-1
for _ in range(60):
    if not (l<0).any():break
    for a,b in(Es.T,Es.T[::-1]):k=(l[a]<0)&(l[b]>=0);l[a[k]]=l[b[k]]
lab=u_[l];vn=nor(rest,sf);vn=vn if (vn*rest).sum()>0 else -vn
np.savez(S+'q/net_out.npz',rest=rest,sf=sf,nq=nq,nf=nf,ne=len(Eu),o=o_,w=w4,lab=lab,ti=ti,bc=bc,n=vn,F=F,near=F[ti,bc.argmax(1)],ds=ds,A=A);
W3=np.zeros((n,4));L3=np.full((n,4),-1)
for j in range(len(u_)):
    x=(l==j).astype(np.float64)
    if x.sum()<12:continue
    for _ in range(16):y=(np.bincount(Es[:,0],x[Es[:,1]],n)+np.bincount(Es[:,1],x[Es[:,0]],n))/4.;x=.5*x+.5*y
    c=x>W3.min(1);a=W3.argmin(1);W3[c,a[c]]=x[c];L3[c,a[c]]=u_[j]
np.savez(S+'q/own.npz',W=W3,L=L3);say('離原始表面 mm',np.percentile(ds*1e3,(50,90,99)).round(2),'完')
