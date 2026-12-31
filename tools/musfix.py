# muscles: let the share of each bone change smoothly through space, so thin sheets and neighbours stay in order when joints bend
import json,re,sys,time,numpy as np,meshoptimizer as mo
from scipy.spatial import cKDTree
S=sys.argv[1];t0=time.time()
src=open('rig.py').read();ns={'re':re,'np':np};exec(src[src.index('RULES=['):src.index('def side(m)')],ns);rule=ns['rule']
K=json.load(open('v8/before/walk.json'));SQ=json.load(open(S+'/squat.json'));B0=open('v8/before/body.bin','rb').read();M=json.load(open('m.json'));C0=np.array(K['c0']).reshape(-1,3)
def dec(L,k):o,l,st=L[k];return np.asarray(mo.decode_vertex_buffer(L['count'],st,B0[o:o+l])).view('u1').reshape(L['count'],st).copy()
D=[]
for L in K['layers']:
    p=dec(L,'p').view('<i2').reshape(-1,4);o,l,m=L['i'];f=np.asarray(mo.decode_index_buffer(m,4,B0[o:o+l])).view('<u4').reshape(-1,3).astype(int)
    D.append(dict(V=p[:,:3]/1e4,s=p[:,3].astype(int),N=dec(L,'n')[:,:3].view('i1')/127.,J=dec(L,'j'),W=dec(L,'w'),F=f))
def full(d):
    W=np.zeros((len(d['V']),21))
    for k in range(4):np.add.at(W,(np.arange(len(W)),d['J'][:,k]),d['W'][:,k]/255.)
    return W
P=np.concatenate([d['V'] for d in D[1:]]);s=np.concatenate([d['s'] for d in D[1:]]);NN=np.concatenate([d['N'] for d in D[1:]]);W=np.concatenate([full(d) for d in D[1:]])
info={i:(set(rule(m['name']).split()),{'left':0,'right':1}.get(m['side'],2)) for i,m in enumerate(M)}
BI_={b:i for i,b in enumerate(K['bones'])};ids=np.unique(s);R=np.zeros((len(M),)*2,bool)
for a in ids:
    for b in ids:
        A,B=info[a],info[b];R[a,b]=(A[1]==B[1] or 2 in(A[1],B[1])) and bool(A[0]&B[0])
# the hanging arm lies against the ribs: its own muscles must not borrow from the trunk beside it
arm={i for i in ids if 'hum' in info[i][0] and ('ulna' in info[i][0] or 'coracobrachialis' in M[i]['name'])};girdle={i for i in ids if re.search('deltoid',M[i]['name'])}
for a in arm:
    for b in ids:
        if b not in arm and b not in girdle:
            R[a,b]&=False;R[b,a]&=False
# biceps, triceps and coracobrachialis hold on to the shoulder blade only at their top end
W_o=W.copy();am=np.isin(s,list(arm));kk=np.clip((P[:,1]-1.285)/.125,0,1);kk=np.where(am,kk*kk*(3-2*kk),1.);mvd=W[:,:3].sum(1)*(1-kk);W[:,:3]*=kk[:,None];sR=np.array([info[i][1] for i in range(len(M))])[s]==1
W[np.arange(len(W)),np.where(sR,BI_['humR'],BI_['humL'])]+=mvd
sg=np.array([.026 if info[i][0]&{'AX'} and i not in arm else .018 if i in arm else .020 if info[i][0]&{'thigh','hum'} else .010 for i in range(len(M))])[s]
# one point per 5 mm cell and muscle, so dense meshes do not outvote thin ones
key=np.c_[np.round(P/.005).astype(int),s];_,u=np.unique(key,axis=0,return_index=True);tr=cKDTree(P[u]);print('samples',len(u))
def smooth(W):
    out=np.zeros_like(W)
    for a in range(0,len(P),6000):
        q=slice(a,a+6000);d,i=tr.query(P[q],k=420,distance_upper_bound=.06,workers=-1);bad=i==len(u);i=np.where(bad,0,i);j=u[i];w=np.exp(-.5*(d/sg[q][:,None])**2)*R[s[q][:,None],s[j]];w[bad]=0
        w/=np.maximum(w.sum(1,keepdims=True),1e-12);out[q]=np.einsum('ij,ijk->ik',w,W[j])
    return out
W2=smooth(W);z=W2.sum(1)<.5;W2[z]=W[z]
def q4(W):
    o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);w/=w.sum(1,keepdims=True);q=np.floor(w*255+.5).astype(int);q[:,0]+=255-q.sum(1);return o.astype('u1'),q.astype('u1')
o,q=q4(W2);W3=np.zeros_like(W2)
for k in range(4):np.add.at(W3,(np.arange(len(W3)),o[:,k]),q[:,k]/255.)
# ---- how many thin-sheet points end up on the wrong side of their own back face
def pose(fr,x):
    G=[]
    for b in range(21):
        f=np.array(fr[b][x%len(fr[b])]);X,Y,Z,w=f[:4]/np.linalg.norm(f[:4]);R_=np.array([[1-2*(Y*Y+Z*Z),2*(X*Y-Z*w),2*(X*Z+Y*w)],[2*(X*Y+Z*w),1-2*(X*X+Z*Z),2*(Y*Z-X*w)],[2*(X*Z-Y*w),2*(Y*Z+X*w),1-2*(X*X+Y*Y)]]);G.append((R_,f[4:]))
    return G
def skin(P,N,W,G):
    a=np.zeros_like(P);n=np.zeros_like(P)
    for b,(R_,t) in enumerate(G):a+=W[:,b:b+1]*((P-C0[b])@R_.T+t);n+=W[:,b:b+1]*(N@R_.T)
    return a,n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
pr=[]
for i in ids:
    k=np.where(s==i)[0];d,j=cKDTree(P[k]).query(P[k],k=min(40,len(k)));ok=((NN[k][:,None]*NN[k][j]).sum(2)<-.5)&(((P[k][:,None]-P[k][j])*NN[k][:,None]).sum(2)>.0006)&(d<.012);h=ok.any(1);pr.append(np.c_[k[h],k[j[np.arange(len(k)),ok.argmax(1)]][h]])
pr=np.concatenate(pr);nm=np.array([m['name'] for m in M])
for lab,fr,xs in(('squat',SQ['frames'],[int(len(SQ['frames'][0])*x) for x in(.25,.49)]),('walk',K['frames'],[0,15,30,45])):
    for x in xs:
        r=[]
        for w in(W_o,W3):a,n=skin(P,NN,w,pose(fr,x));c=((a[pr[:,0]]-a[pr[:,1]])*n[pr[:,0]]).sum(1)<0;r.append(c)
        if x in(58,):
            a0=skin(P,NN,W_o,pose(fr,x))[0];a1=skin(P,NN,W3,pose(fr,x))[0];mv=np.linalg.norm(a1-a0,axis=1);print('moved most (cm):',sorted([(round(float(mv[s==i].max())*100,1),str(nm[i])) for i in ids],reverse=True)[:14])
        print(lab,x,'pairs',len(pr),'crossed before',r[0].sum(),'after',r[1].sum(),'worst left',[(nm[i],int(c)) for i,c in sorted(zip(*np.unique(s[pr[:,0]][r[1]],return_counts=True)),key=lambda t:-t[1])[:4]])
# ---- same file, only the muscle weights replaced
blob=bytearray();LS=[];k0=0
for li,(L,d) in enumerate(zip(K['layers'],D)):
    n=L['count'];Q={'count':n}
    for k in 'pncjw':
        if li and k in 'jw':
            raw=np.ascontiguousarray((o if k=='j' else q)[k0:k0+n]);e=bytes(mo.encode_vertex_buffer(np.frombuffer(raw.tobytes(),'<f4'),n,4));st=4
        else:a,l,st=L[k];e=B0[a:a+l]
        Q[k]=[len(blob),len(e),st];blob+=e+b'\0'*(-len(e)%4)
    a,l,m=L['i'];Q['i']=[len(blob),l,m];blob+=B0[a:a+l]+b'\0'*(-l%4);LS.append(Q)
    if li:k0+=n
K['layers']=LS;W_=json.load(open(S+'/walk.json'));W_['layers']=LS;open(S+'/body.bin','wb').write(blob);json.dump(W_,open(S+'/walk.json','w'),ensure_ascii=False,separators=(',',':'));print('bytes',len(B0),'->',len(blob),round(time.time()-t0,1),'s')
if len(sys.argv)>2:
    # which muscle faces the wrong way as seen from a point: nearest surface along rays, back side towards the eye
    G=pose(SQ['frames'],int(len(SQ['frames'][0])*.49));a,n=skin(P,NN,W3,G);E=np.array([.35,1.15,1.0]);T_=np.array([-.17,1.02,.2]);z_=(T_-E)/np.linalg.norm(T_-E);x_=np.cross(z_,[0,1,0]);x_/=np.linalg.norm(x_);y_=np.cross(x_,z_);o=0;FF=[]
    for d in D[1:]:FF.append(d['F']+o);o+=len(d['V'])
    FF=np.concatenate(FF);r=a-E;zz=r@z_;uv=np.c_[r@x_/zz,r@y_/zz];c=uv[FF].mean(1);dz=zz[FF].mean(1);fn=np.cross(a[FF[:,1]]-a[FF[:,0]],a[FF[:,2]]-a[FF[:,0]]);back=(fn*(a[FF].mean(1)-E)).sum(1)>0
    g=np.round(c/.004).astype(int);key=g[:,0]*10000+g[:,1];od=np.argsort(dz);_,fi=np.unique(key[od],return_index=True);top=od[fi];top=top[(dz[top]>0)&(np.abs(c[top])<.3).all(1)&back[top]];q_=s[FF[top,0]]
    print('seen from behind:',[(str(nm[i]),int(k),uv[FF[top[q_==i]]].mean((0,1)).round(2).tolist()) for k,i in sorted(((np.sum(q_==i),i) for i in np.unique(q_)),reverse=True)[:12]])
