# The 60 pieces of the body that came from Z-Anatomy leave it (2026-12-31): six trunk muscles are put back from BodyParts3D release 3.0 (v28/warp.py -> v28/new.npz),
# the rotatores, the thoracolumbar fascia and the face muscles (hidden under the mannequin head) are dropped. Every piece keeps its number, so names, groups and muscle data stay as they are.
# New points take bone weights, belly and tint from the nearest points of the piece they replace (those are our own rigging data, looked up by place), and her shape from the shift of the same neighbours.
# python v28/swap.py <walker with the old body (v28/before)> <walker to write>     writes body.bin, walk.json (layers), fem.bin, fem.json, handb.bin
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
NEW=np.load('v28/new.npz');idx=lambda n:NAMES.index(n)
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
# Layers. The pieces from release 3.0 were carried over by the bones, so where they lie on muscles of release 4.0 the two can cross by a few millimetres.
# A new piece is moved, never an old one: out along the trunk's radius until what belongs under it is under it, in until what belongs over it is over it; the move is spread smoothly and both faces of a sheet take the same one.
import re
AP=np.concatenate([L['P'] for L in LY])*1e-4;AI=np.concatenate([L['ID'] for L in LY]);AF=np.concatenate([L['F']+o for L,o in zip(LY,np.r_[0,np.cumsum([len(L['P']) for L in LY])[:-1]])])
def cloud(pat):   # points and triangle centres of the old pieces whose names match, left half
    ids=[i for i,n in enumerate(NAMES) if re.search(pat,n,re.I) and i not in ZA and M[i]['side']!='right'];m=np.isin(AI,ids);f=AF[m[AF].all(1)];return np.r_[AP[m],AP[f].mean(1)]
def radial(p):r=np.c_[p[:,0],0*p[:,0],p[:,2]-.02];return r/np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-9)
def clear(v,f,U,sign,margin=.0015,reach=.007,cap=.008):
    import scipy.sparse as sp
    r=radial(v);tr=cKDTree(U);need=np.zeros(len(v))
    for i,nb in enumerate(tr.query_ball_point(v,.03)):
        if not nb:continue
        d=U[nb]-v[i];a=d@r[i];t=np.linalg.norm(d-a[:,None]*r[i],axis=1);ok=t<reach
        if ok.any():need[i]=max(0.,(sign*a[ok]).max()+margin) if (sign*a[ok]).max()>-margin else 0.
    need=np.minimum(need,cap);n=len(v);e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();A=((A+A.T)>0).astype(float)
    # spread in space, not along the mesh: the two faces of a thin sheet are neighbours in space only. Widest need within 2 cm, then a soft average of that (8 mm), so the move has no steps in it
    t2=cKDTree(v);NB=t2.query_ball_point(v,.02);D0=np.array([need[nb].max() for nb in NB]);D=np.zeros(len(v))
    for i,nb in enumerate(NB):
        w=np.exp(-.5*((v[nb]-v[i])**2).sum(1)/.008**2);D[i]=(w*D0[nb]).sum()/w.sum()
    return v+sign*r*D[:,None],int((need>0).sum()),float(need.max()*1e3)
UNDER={'Left latissimus dorsi':'iliocostalis|longissimus|spinalis|serratus posterior|serratus anterior|external oblique|intercostal|rib$|rib |vertebra|hip bone|sacrum|scapula|infraspinatus|teres minor',
       'Left rectus abdominis':'rib$|rib |costal cartilage|sternum|xiphoid|hip bone|pubi'}
OVER={'Left latissimus dorsi':'trapezius','Left rectus abdominis':'external oblique'}   # the internal oblique and the transversus lie wholly under the external oblique and are left where the bones put them
# what goes in: piece name on the left side -> the old pieces it stands for (the new multifidus is one mesh for the old three)
SH=np.load('v17/shell.npz');SV=SH['V'].astype(float);SF=SH['F'];SN=vnorm(SV,SF);ST=cKDTree(SV)
def inside(v,keep=.0035,solid=False):   # the see-through shell was grown from the old muscles: whatever of the new ones stands out of it is drawn back in, the pull spread over a centimetre so that no step is left
    mv=0;mx=0.
    for _ in range(3):
        d,i=ST.query(v,k=3);e=((v[:,None]-SV[i])*SN[i]).sum(2).mean(1);ex=np.where(d[:,0]<.03,np.maximum(e+keep,0),0)
        if not (ex>0).any():break
        mv=max(mv,int((ex>0).sum()));mx=max(mx,float(ex.max()));tr=cKDTree(v);g=np.zeros(len(v))
        for k,nb in enumerate(tr.query_ball_point(v,.02)):
            nb=np.array(nb);w=np.exp(-.5*(np.linalg.norm(v[nb]-v[k],axis=1)/.008)**2);g[k]=(w*ex[nb]).sum()/w.sum()
        if solid:   # a piece with thickness: its front was pulled further than its back and the two faces crossed (dark slits low on the rectus abdominis, 2026-12-31). The whole thickness now moves together: the largest pull within 2.5 cm, evened out
            NB=tr.query_ball_point(v,.025);D0=np.array([ex[nb].max() for nb in NB])
            for k,nb in enumerate(NB):
                nb=np.array(nb);w=np.exp(-.5*(np.linalg.norm(v[nb]-v[k],axis=1)/.010)**2);g[k]=(w*D0[nb]).sum()/w.sum()
            v=v-g[:,None]*SN[i[:,0]];continue
        v=v-np.maximum(ex,g)[:,None]*SN[i[:,0]]
    return v,mv,mx
PLAN={'Left latissimus dorsi':['Left latissimus dorsi'],'Left rectus abdominis':['Left rectus abdominis'],'Left internal oblique':['Left internal oblique'],'Left transversus abdominis':['Left transversus abdominis'],
      'Left quadratus lumborum':['Left quadratus lumborum'],'Left multifidus':['Left multifidus cervicis','Left multifidus thoracis','Left multifidus lumborum']}
add={0:[],1:[],2:[]};kept=set()
lay_of={};
for q,L in enumerate(LY):
    for i in np.unique(L['ID']):lay_of[int(i)]=q
for nm,olds in PLAN.items():
    v=NEW[nm+'|V'];f=NEW[nm+'|F'];oid=[idx(o) for o in olds];q=lay_of[oid[0]];L=LY[q];om=np.isin(L['ID'],oid);nv=int(om.sum()*1.15)
    v=taubin(v,f,120 if nm in UNDER else 40);v,f=simplify(v,f,int(nv*(1.5 if 'latissimus' in nm else 1)));f=outward(v,f)
    for it in range(3):
        if nm in UNDER:v,c1,m1=clear(v,f,cloud(UNDER[nm]),+1);print('   %s over what lies under it: pass %d moved %d points, most %.1f mm'%(nm,it,c1,m1))
        if nm in OVER:v,c2,m2=clear(v,f,cloud(OVER[nm]),-1);print('   %s under %s: pass %d moved %d points, most %.1f mm'%(nm,OVER[nm],it,c2,m2))
    if nm in UNDER:v=taubin(v,f,10)
    v,c3,m3=inside(v,solid='latissimus' not in nm);print('   %s: %d points drawn back inside the shell, most %.1f mm'%(nm,c3,m3*1e3))
    if 'latissimus' in nm:   # a sheet a few millimetres thick: once thinned, its inner face came through the outer one in dozens of dark flecks. Only the outer face is kept (the inner one is never seen: it lies on the ribs and the back muscles)
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12);keepf=(fn*radial(v[f].mean(1))).sum(1)>float(__import__('os').environ.get('LATCUT','-.15'))
        f=f[keepf];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
        # the cut leaves a saw-toothed rim: small islands go, and the rim is drawn out into a smooth line
        import scipy.sparse as sp,scipy.sparse.csgraph as cg
        e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];G=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(v),)*2);nc,lab=cg.connected_components(G,directed=False);sz=np.bincount(lab);print('   pieces after the cut (points):',sorted(sz[sz>3].tolist(),reverse=True)[:8]);f=f[(sz[lab[f]]>=60).all(1)];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
        for _ in range(12):
            e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];es=np.sort(e,1);uq,ct=np.unique(es,axis=0,return_counts=True);be=uq[ct==1];acc=np.zeros_like(v);cnt=np.zeros(len(v))
            np.add.at(acc,be[:,0],v[be[:,1]]);np.add.at(acc,be[:,1],v[be[:,0]]);np.add.at(cnt,be[:,0],1);np.add.at(cnt,be[:,1],1);b=cnt==2;v[b]=.5*v[b]+.5*acc[b]/2
        print('   %s: outer face only, %d points %d triangles'%(nm,len(v),len(f)))
    for side in(0,1):
        ids=oid if side==0 else [idx(o.replace('Left','Right')) for o in olds];y=v*[1,1,1] if side==0 else v*[-1,1,1];ff=f if side==0 else f[:,::-1]
        sel=np.where(np.isin(L['ID'],ids))[0];op=L['P'][sel]*1e-4;tr=cKDTree(op);d,j=tr.query(y,k=4);w=1/(d+1e-4)**2;w/=w.sum(1,keepdims=True)
        Wd=np.zeros((len(sel),25));np.add.at(Wd,(np.repeat(np.arange(len(sel)),4),L['J'][sel].ravel().astype(int)),L['W'][sel].ravel()/255.);Wn=np.einsum('vk,vkb->vb',w,Wd[j])
        top=np.argsort(-Wn,1)[:,:4];tw=np.take_along_axis(Wn,top,1);tw/=tw.sum(1,keepdims=True);w8=np.round(tw*255).astype(int);w8[:,0]+=255-w8.sum(1);top=np.where(w8>0,top,top[:,:1])
        hk=np.where(~np.isin(L['ID'],ZA)|np.isin(L['ID'],ids))[0];hp=L['P'][hk]*1e-4;hd=(L['H'][hk]-L['P'][hk]).astype(float);dd,jj=cKDTree(hp).query(y,k=48);ww=np.exp(-.5*(dd/.012)**2)+1e-9;hn=np.einsum('vk,vkc->vc',ww/ww.sum(1,keepdims=True),hd[jj])   # her shape: the shift of everything within about a centimetre, evenly weighted (taking it from the four nearest old points left the new surface rough on her)
        n=vnorm(taubin(y,ff,int(__import__('os').environ.get('NSM','80'))) if 'latissimus' in nm else y,ff);j0=j[:,0]   # the sheet cut from voxels keeps fine ripples that catch the light: its shading is taken from a smoother copy of itself, the shape stays
        Cn=L['C'][sel][j0].astype(float);Bn=L['N'][sel][j0][:,3].astype(float)
        if 'latissimus' in nm:   # in release 3.0 the muscle and its flat tendon over the loins are one piece: the tendon part is tinted pale, as tendons are elsewhere on the body (its edge runs from beside the spine at the lower ribs out to the hip crest)
            # colour and belly were looked up point by point from a piece that had two faces of different shade: on a single sheet that came out mottled, so both are evened out over about a centimetre first
            dq,jq=cKDTree(y).query(y,k=40);wq=np.exp(-.5*(dq/.007)**2);wq/=wq.sum(1,keepdims=True);Cn[:,:3]=np.einsum('vk,vkc->vc',wq,Cn[jq][:,:,:3]);Bn=(wq*Bn[jq]).sum(1)
            ax=np.abs(y[:,0]);xb=np.interp(y[:,1],[.96,1.02,1.12,1.22,1.27],[.115,.095,.060,.028,.0]);tn=np.clip((xb-ax)/.022+.5,0,1);tn=tn*tn*(3-2*tn)
            Cn[:,:3]=Cn[:,:3]*(1-tn[:,None])+np.array([150.,132,108])*tn[:,None];Bn=Bn*(1-tn)
        add[q].append(dict(P=np.round(y*1e4).astype('i4'),ID=L['ID'][sel][j0],N=np.c_[np.round(n*127).astype('i1').view('u1'),np.round(Bn).astype('u1')],C=np.round(Cn).astype('u1'),J=top.astype('u1'),W=w8.astype('u1'),F=ff,H=np.round(y*1e4+hn).astype('i4')))
        kept.update(ids);print('%-28s %s: %5d points for %5d before (pieces %s)'%(nm,'LR'[side],len(y),len(sel),sorted(set(L['ID'][sel][j0].tolist()))))
print('dropped:',sorted(NAMES[i] for i in ZA if i not in kept and M[i]['side']=='left'))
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
