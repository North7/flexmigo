# python -I v29/trial.py <walker now> <walker to write> <isa_element_parts.txt> "femur|rectus femoris|..."
import sys,json,numpy as np,meshoptimizer as mo
from scipy.spatial import cKDTree
SRC,DST=sys.argv[1].rstrip('/')+'/',sys.argv[2].rstrip('/')+'/'
K=json.load(open(SRC+'walk.json'));buf=open(SRC+'body.bin','rb').read();M=json.load(open('m.json'));NAMES=[n[0] for n in K['names']];assert NAMES==[m['name'] for m in M]
def rd(L,k):o,l,st=L[k];n=L['count'];return np.frombuffer(np.ascontiguousarray(mo.decode_vertex_buffer(n,st,buf[o:o+l])).tobytes(),'u1')[:n*st].reshape(n,st).copy()
FJ=json.load(open(SRC+'fem.json'));FR=np.frombuffer(open(SRC+'fem.bin','rb').read(),'<i2').reshape(-1,3);fo=np.r_[0,np.cumsum(FJ['n'])];assert fo[-1]==len(FR)
LY=[]
for q,L in enumerate(K['layers']):
    p=rd(L,'p').view('<i2').reshape(-1,4);o,l,k=L['i'];f=np.asarray(mo.decode_index_buffer(k,4,buf[o:o+l])).reshape(-1).view('<u4').reshape(-1,3).astype('i8')
    assert FJ['n'][q+1]==L['count'];LY.append(dict(P=p[:,:3].astype('i4'),ID=p[:,3].astype('i4'),N=rd(L,'n'),C=rd(L,'c'),J=rd(L,'j'),W=rd(L,'w'),F=f,H=FR[fo[q+1]:fo[q+2]].astype('i4')))
ZA=[i for i,m in enumerate(M) if m['source']!='BodyParts3D'];assert len(ZA)==60
def simplify(v,f,nv):   # down to about nv points
    v32=np.ascontiguousarray(v,'f4');i32=np.ascontiguousarray(f.ravel(),'u4');dst=np.zeros_like(i32);tgt=int(nv*6)//3*3
    n=mo.simplify(dst,i32,v32,target_index_count=tgt,target_error=.02);f2=dst[:n].reshape(-1,3);u,inv=np.unique(f2,return_inverse=True);return v[u],inv.reshape(-1,3)
def taubin(v,f,it=int(__import__('os').environ.get('TAUB','40'))):   # release 3.0 was cut from voxels and its surfaces are stepped: smoothed without shrinking (Taubin), before thinning
    import scipy.sparse as sp
    n=len(v);e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();A=((A+A.T)>0).astype(float);d=np.asarray(A.sum(1)).ravel();L=sp.diags(1/np.maximum(d,1))@A;v=v.copy()
    for _ in range(it):
        v=v+.5*(L@v-v);v=v-.53*(L@v-v)
    return v
def outward(v,f):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];vol=np.einsum('ij,ij->i',a,np.cross(b,c)).sum();return f if vol>0 else f[:,::-1]
def vnorm(v,f):
    n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):np.add.at(n,f[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
# --- trial (2026-12-31): a few structures built again straight from the official BodyParts3D 4.0 element files, in place of Ecorche's edited copies ---
sys.path[:0]=['v29'];from bp4lib import *
T=table(sys.argv[3]);FT=np.load('v29/fit.npz');idx=lambda n:NAMES.index(n)
SHEET=('external oblique','serratus anterior')   # thin sheets: in the official files they are closed shells a few millimetres thick whose two faces cross once thinned (dark flecks). Same treatment as the latissimus: smooth, keep the outer face, even out colour, shade from a smoother copy
def radial(p):r=np.c_[p[:,0],0*p[:,0],p[:,2]-.02];return r/np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-9)
def sheet(v,f):
    import scipy.sparse as sp,scipy.sparse.csgraph as cg
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12);f=f[(fn*radial(v[f].mean(1))).sum(1)>-.15];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
    e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];G=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(v),)*2);nc,lab=cg.connected_components(G,directed=False);sz=np.bincount(lab);f=f[(sz[lab[f]]>=60).all(1)];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
    for _ in range(12):
        e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];es=np.sort(e,1);uq,ct=np.unique(es,axis=0,return_counts=True);be=uq[ct==1];acc=np.zeros_like(v);cnt=np.zeros(len(v))
        np.add.at(acc,be[:,0],v[be[:,1]]);np.add.at(acc,be[:,1],v[be[:,0]]);np.add.at(cnt,be[:,0],1);np.add.at(cnt,be[:,1],1);b=cnt==2;v[b]=.5*v[b]+.5*acc[b]/2
    return v,f
RAWSHEET=bool(__import__('os').environ.get('RAWSHEET'))
WANT=sys.argv[4].split('|');ZA=[];add={0:[],1:[],2:[]};kept=set()
for base in WANT:
    for side in('Left ','Right '):
        nm=side+base if side+base in NAMES else base
        if idx(nm) in ZA:continue
        i=idx(nm);m=M[i];q=[k for k,Lq in enumerate(LY) if (Lq['ID']==i).any()][0];L=LY[q];sel=np.where(L['ID']==i)[0];fids=sorted(set(x[1] for x in T[m['fma']]))
        V=[];Fc=[];o=0
        for fid in fids:
            v,f=obj(fid);V.append(float(FT['s'])*v@FT['R'].T+FT['t']);Fc.append(f+o);o+=len(v)
        v=np.concatenate(V);f=np.concatenate(Fc);raw=len(v)
        # the official files repeat points along seams: weld them, or thinning tears the surface there
        u,inv=np.unique(np.round(v*1e5).astype('i8'),axis=0,return_inverse=True);v=u*1e-5;f=inv.ravel()[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
        sh=base in SHEET and not RAWSHEET
        if sh:v=taubin(v,f,40);v,f=simplify(v,f,int(len(sel)*1.5));f=outward(v,f);v,f=sheet(v,f)
        else:v,f=simplify(v,f,len(sel));f=outward(v,f)
        op=L['P'][sel]*1e-4;d,j=cKDTree(op).query(v,k=4);w=1/(d+1e-4)**2;w/=w.sum(1,keepdims=True);j0=j[:,0]
        Wd=np.zeros((len(sel),25));np.add.at(Wd,(np.repeat(np.arange(len(sel)),4),L['J'][sel].ravel().astype(int)),L['W'][sel].ravel()/255.);Wn=np.einsum('vk,vkb->vb',w,Wd[j])
        top=np.argsort(-Wn,1)[:,:4];tw=np.take_along_axis(Wn,top,1);tw/=tw.sum(1,keepdims=True);w8=np.round(tw*255).astype(int);w8[:,0]+=255-w8.sum(1);top=np.where(w8>0,top,top[:,:1])
        hd=(L['H'][sel]-L['P'][sel]).astype(float);hn=np.einsum('vk,vkc->vc',w,hd[j]);n=vnorm(taubin(v,f,60) if sh else v,f)
        Cn=np.einsum('vk,vkc->vc',w,L['C'][sel][j].astype(float));Cn[:,3]=L['C'][sel][j0][:,3];Bn=(w*L['N'][sel][j][:,:,3]).sum(1)
        if sh:
            dq,jq=cKDTree(op).query(v,k=24);Cn[:,3]=L['C'][sel][jq][:,:,3].min(1)   # depth order: of the two faces of the old sheet, the outer one's value
            dq,jq=cKDTree(v).query(v,k=40);wq=np.exp(-.5*(dq/.007)**2);wq/=wq.sum(1,keepdims=True);Cn[:,:3]=np.einsum('vk,vkc->vc',wq,Cn[jq][:,:,:3]);Bn=(wq*Bn[jq]).sum(1)
        add[q].append(dict(P=np.round(v*1e4).astype('i4'),ID=np.full(len(v),i,'i4'),N=np.c_[np.round(n*127).astype('i1').view('u1'),np.round(Bn).astype('u1')],C=np.round(Cn).astype('u1'),J=top.astype('u1'),W=w8.astype('u1'),F=f,H=np.round(v*1e4+hn).astype('i4')))
        ZA.append(i);kept.add(i);dd=cKDTree(op).query(v)[0];print('%-34s %-18s official %6d points -> %5d (was %5d); new to old surface median %.2f mm, most %.2f mm'%(nm,'+'.join(fids),raw,len(v),len(sel),1e3*np.median(dd),1e3*dd.max()))
blob=bytearray();out=[];fem=[FR[:fo[1]]]
# handb.bin says which points of each layer follow which finger bone, by point number: the numbers move when pieces leave, so it is rewritten with them
HB=bytearray(open(SRC+'handb.bin','rb').read());hv=np.frombuffer(bytes(HB),'<u4',1)[0];ho=4;HBo=[]
for l in range(hv):
    k=int(np.frombuffer(bytes(HB[ho:ho+4]),'<u4')[0]);HBo.append((ho+4,k));ho+=4+k*8
def enc(a):
    a=np.ascontiguousarray(a);n=len(a);raw=a.tobytes();st=len(raw)//n;e=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st));assert np.asarray(mo.decode_vertex_buffer(n,st,e)).tobytes()[:len(raw)]==raw
    r=[len(blob),len(e),st];blob.extend(e+b'\0'*(-len(e)%4));return r
for q,L in enumerate(LY):
    keep=~np.isin(L['ID'],ZA);rm=np.cumsum(keep)-1;F=L['F'][keep[L['F']].all(1)];F=rm[F];A={k:L[k][keep] for k in('P','ID','N','C','J','W','H')}
    for a in add[q]:
        o=len(A['P']);F=np.r_[F,a['F']+o]
        for k in('P','ID','N','C','J','W','H'):A[k]=np.concatenate([A[k],a[k]])
    n=len(A['P']);assert np.abs(A['P']).max()<32767 and np.abs(A['H']).max()<32767
    # order the points and triangles for the cache, as before
    f=np.ascontiguousarray(F.ravel(),'u4');x=np.zeros_like(f);mo.optimize_vertex_cache(x,f,len(f),n);u,fi=np.unique(x,return_index=True);od=u[np.argsort(fi)];assert len(od)==n,(len(od),n);rmap=np.zeros(n,'u4');rmap[od]=np.arange(n);f=rmap[x].astype('u4')
    for k in A:A[k]=A[k][od]
    o_,k_=HBo[q];ix=np.frombuffer(bytes(HB[o_:o_+k_*4]),'<u4').astype(int);assert keep[ix].all();HB[o_:o_+k_*4]=rmap[rm[ix]].astype('<u4').tobytes()
    s={'count':n};s['p']=enc(np.c_[A['P'],A['ID']].astype('<i2'));s['n']=enc(A['N'].astype('u1'));s['c']=enc(A['C'].astype('u1'));s['j']=enc(A['J'].astype('u1'));s['w']=enc(A['W'].astype('u1'))
    e=bytes(mo.encode_index_buffer(f,len(f),n));s['i']=[len(blob),len(e),len(f)];blob.extend(e+b'\0'*(-len(e)%4));out.append(s);fem.append(A['H'].astype('<i2'));print('layer',q,'points',L['P'].shape[0],'->',n,'triangles',len(L['F']),'->',len(f)//3)
fem.append(FR[fo[4]:]);K['layers']=out;FJ['n']=[FJ['n'][0]]+[s['count'] for s in out]+[FJ['n'][4]];assert len(set(FJ['n']))==5,'two shapes with the same number of points: the page tells them apart by it'
open(DST+'handb.bin','wb').write(HB);open(DST+'body.bin','wb').write(blob);json.dump(K,open(DST+'walk.json','w'),ensure_ascii=False,separators=(',',':'));open(DST+'fem.bin','wb').write(np.concatenate(fem).astype('<i2').tobytes());json.dump(FJ,open(DST+'fem.json','w'),separators=(',',':'))
print('body.bin',len(buf),'->',len(blob),'| fem.bin points',len(FR),'->',sum(len(x) for x in fem))
