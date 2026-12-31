# finer mesh at knees, ankles, elbows, wrists; old vertices keep their number so the clothes' hidden list still fits
import json,sys,numpy as np,meshoptimizer as mo
z=np.load('v8/skin.npz');V,N,F,J,W,D=[z[k].copy() for k in 'VNFJWD'];n0=len(V)
s0=json.loads(open('v8/skin.meta').read().rsplit(' ',1)[0]);bl=open('v8/skin.bin','rb').read()
def dec(k,dt,c):
    o,l,st=s0[k];return np.asarray(mo.decode_vertex_buffer(n0,st,bl[o:o+l])).tobytes()
p=np.frombuffer(dec('p',0,0),'<i2').reshape(-1,4);nb=np.frombuffer(dec('n',0,0),'u1').reshape(-1,4);gid=p[:,3].astype(int);ao=nb[:,3].astype(float);assert abs(p[:,:3]/1e4-V).max()<1e-4
V=V.astype(float);N=N.astype(float);WW=np.zeros((n0,21));np.add.at(WW,(np.arange(n0)[:,None],J.astype(int)),W/255.)
def reg(q):y=q[:,1];a=abs(q[:,0])>.155;return (~a&(((y>.36)&(y<.57))|(y<.17)))|(a&(((y>1.05)&(y<1.195))|((y>.70)&(y<.96))))
_E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);_,_c=np.unique(_E,axis=0,return_counts=True);_f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);print('before open',(_c==1).sum(),'flipped',((_f*N[F].sum(1)).sum(1)<0).sum(),file=sys.stderr)
for it in range(4):
    E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);U,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.reshape(3,-1).T
    m=(V[U[:,0]]+V[U[:,1]])/2;L=np.linalg.norm(V[U[:,0]]-V[U[:,1]],axis=1);mk=reg(m)&(L>np.where((m[:,1]<.17)|((abs(m[:,0])>.155)&(m[:,1]<.96)),.0075,.0060))
    if not mk.any():break
    ne=np.full(len(U),-1);ne[mk]=np.arange(mk.sum())+len(V);a,b=U[mk].T;M=m[mk]
    M=M-.375*(((M-V[a])*N[a]).sum(1)[:,None]*N[a]+((M-V[b])*N[b]).sum(1)[:,None]*N[b]);q=N[a]+N[b];q/=np.linalg.norm(q,axis=1,keepdims=True)
    V=np.r_[V,M];N=np.r_[N,q];WW=np.r_[WW,(WW[a]+WW[b])/2];D=np.r_[D,(D[a]+D[b])/2];ao=np.r_[ao,(ao[a]+ao[b])/2];gid=np.r_[gid,gid[a]]
    e=ne[inv];c=(e>=0).sum(1);out=[F[c==0]]
    f,x=F[c==3],e[c==3];out+=[np.c_[f[:,0],x[:,0],x[:,2]],np.c_[x[:,0],f[:,1],x[:,1]],np.c_[x[:,2],x[:,1],f[:,2]],x]
    for k in range(3):
        r=[k,(k+1)%3,(k+2)%3];s=(c==1)&(e[:,k]>=0);f,x=F[s][:,r],e[s][:,k];out+=[np.c_[f[:,0],x,f[:,2]],np.c_[x,f[:,1],f[:,2]]]
        s=(c==2)&(e[:,k]<0);f,x=F[s][:,r],e[s][:,r]      # edges 1 and 2 split
        out+=[np.c_[x[:,1],f[:,2],x[:,2]],np.c_[f[:,0],f[:,1],x[:,1]],np.c_[f[:,0],x[:,1],x[:,2]]]
    F=np.concatenate(out)
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);_,c=np.unique(E,axis=0,return_counts=True)
print('verts',n0,'->',len(V),'tris',len(F),'open edges',(c==1).sum(),'bad',(c>2).sum(),'flipped',((fn*N[F].sum(1)).sum(1)<0).sum(),'zero',(np.linalg.norm(fn,axis=1)<1e-12).sum(),file=sys.stderr)
o=np.argsort(-WW,1)[:,:4];w4=np.take_along_axis(WW,o,1);w4/=w4.sum(1,keepdims=True);qw=np.floor(w4*255+.5).astype(int);qw[:,0]+=255-qw.sum(1);J2=o.astype('u1');W2=qw.astype('u1');J2[:n0]=J;W2[:n0]=W
np.savez('v8/skin2.npz',V=V,N=N,F=F,J=J2,W=W2,D=D)
n=len(V);blob=bytearray();s={'count':n}
def put(k,a):
    raw=np.ascontiguousarray(a).tobytes();st=len(raw)//n;e=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st));assert np.asarray(mo.decode_vertex_buffer(n,st,e)).tobytes()[:len(raw)]==raw;s[k]=[len(blob),len(e),st];blob.extend(e+b'\0'*(-len(e)%4))
put('p',np.c_[np.round(V*1e4),gid].astype('<i2'));put('n',np.c_[np.round(N*127).astype(int)&255,ao.astype(int)].astype('u1'));put('j',J2);put('w',W2)
f=F.astype(np.uint32).ravel();g=f.copy();g=np.zeros_like(f);mo.optimize_vertex_cache(g,f,len(f),n);e=bytes(mo.encode_index_buffer(g,len(g),n));s['i']=[len(blob),len(e),len(g)];blob+=e+b'\0'*(-len(e)%4)
open('v8/skin2.bin','wb').write(blob);json.dump({'skin':s},open('v8/meta2.json','w'));print(json.dumps(s),len(blob))
