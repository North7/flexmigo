# every muscle -> strands: the middle line of the flesh from one attachment to the other, carried by the same bone weights the page uses
import json,re,numpy as np,meshoptimizer as mo,sys
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
K=json.load(open('v15/before/walk.json'));B=open(sys.argv[1]+'/body.bin','rb').read();C=np.array(K['c0'],float);BN=K['bones'];ix={b:i for i,b in enumerate(BN)}
def layer(L):
    n=L['count'];d=lambda k:np.frombuffer(np.asarray(mo.decode_vertex_buffer(n,L[k][2],B[L[k][0]:L[k][0]+L[k][1]])).tobytes(),np.uint8).reshape(n,-1)
    p=np.frombuffer(d('p').tobytes(),'<i2').reshape(n,4);o,l,m=L['i'];f=np.frombuffer(np.asarray(mo.decode_index_buffer(m,4,B[o:o+l])).tobytes()[:m*4],'<u4').reshape(-1,3)
    return p[:,:3]*1e-4,p[:,3].astype(int),d('j').astype(int),d('w')/255.,f
S=[layer(L) for L in K['layers']];nm=[(x[0] if x else '') for x in K['names']]
o=0;V=[];ID=[];J=[];W=[];F=[]
for v,i,j,w,f in S:V.append(v);ID.append(i);J.append(j);W.append(w);F.append(f+o);o+=len(v)
V=np.concatenate(V);ID=np.concatenate(ID);J=np.concatenate(J);W=np.concatenate(W);W/=np.maximum(W.sum(1,keepdims=True),1e-9);F=np.concatenate(F);nb=len(BN);FI=ID[F[:,0]]
bone=np.zeros(len(V),bool);bone[:len(S[0][0])]=True
own=np.array([J[i][W[i].argmax()] for i in range(len(S[0][0]))]);n0=len(own)
# name, from, to, strands, fibre length / muscle length, page group
T='''gluteus maximus|pelvis|thigh,shank|5|.61|gx
gluteus medius|pelvis|thigh|4|.51|gm
gluteus minimus|pelvis|thigh|3|.51|gn
tensor fasciae latae|pelvis|shank|1|.62|tfl
piriformis|pelvis|thigh|1|.5|rot
obturator internus|pelvis|thigh|2|.5|rot
obturator externus|pelvis|thigh|2|.5|rot
gemellus superior|pelvis|thigh|1|.6|rot
gemellus inferior|pelvis|thigh|1|.6|rot
quadratus femoris|pelvis|thigh|1|.7|rot
iliacus|pelvis|thigh|2|.56|ilp
psoas major|thorax,pelvis|thigh|2|.48|ilp
sartorius|pelvis|shank|1|.90|sar
rectus femoris|pelvis|pat|1|.22|rf
vastus lateralis|thigh|pat|2|.36|vl
vastus intermedius|thigh|pat|1|.25|vi
vastus medialis|thigh|pat|2|.23|vm
Long head of S biceps femoris|pelvis|shank|1|.28|bf
Short head of S biceps femoris|thigh|shank|1|.51|bfs
semitendinosus|pelvis|shank|1|.65|st
semimembranosus|pelvis|shank|1|.24|sm
adductor longus|pelvis|thigh|1|.51|add
adductor brevis|pelvis|thigh|2|.68|add
adductor magnus|pelvis|thigh|4|.37|add
adductor minimus|pelvis|thigh|1|.6|add
gracilis|pelvis|shank|1|.79|add
pectineus|pelvis|thigh|1|.8|add
popliteus|thigh|shank|1|.4|pop
Lateral head of S gastrocnemius|thigh|foot|1|.27|gas
Medial head of S gastrocnemius|thigh|foot|1|.21|gas
soleus|shank|foot|2|.11|sol
tibialis anterior|shank|foot|1|.26|ta
extensor digitorum longus|shank|foot,toe|1|.24|ext
extensor hallucis longus|shank|foot,toe|1|.31|ext
fibularis tertius|shank|foot|1|.5|ext
fibularis longus|shank|foot|1|.19|fib
fibularis brevis|shank|foot|1|.24|fbr
tibialis posterior|shank|foot|1|.15|tp
flexor digitorum longus|shank|foot,toe|1|.16|tp
flexor hallucis longus|shank|foot,toe|1|.20|tp
iliocostalis lumborum|pelvis|thorax|2|.4|ers
longissimus thoracis|pelvis|thorax|3|.3|ers
multifidus lumborum|pelvis|thorax|2|.35|ers
quadratus lumborum|pelvis|thorax|2|.6|ql
rectus abdominis|pelvis|thorax|1|.8|ra
external oblique|thorax|pelvis|4|.6|obl
internal oblique|pelvis|thorax|4|.6|obl
semispinalis capitis|thorax|head|1|.5|nek
splenius capitis|thorax|head|1|.6|nek
longissimus capitis|thorax|head|1|.5|nek
sternocleidomastoid|thorax,clav|head|1|.8|scm
Descending part of S trapezius|head,thorax|clav,scap|3|.6|tz
Transverse part of S trapezius|thorax|scap|3|.7|tzm
Ascending part of S trapezius|thorax|scap|3|.6|tzl
levator scapulae|thorax,head|scap|1|.7|lev
rhomboid major|thorax|scap|2|.8|rho
rhomboid minor|thorax|scap|1|.8|rho
serratus anterior|thorax|scap|5|.7|sa
pectoralis minor|thorax|scap|1|.7|pmi
subclavius|thorax|clav|1|.5|sbc
Clavicular part of S deltoid|clav|hum|2|.6|da
Acromial part of S deltoid|scap|hum|2|.6|dm
Spinal part of S deltoid|scap|hum|2|.7|dp
supraspinatus|scap|hum|2|.5|sup
infraspinatus muscle|scap|hum|3|.55|inf
teres minor|scap|hum|1|.6|inf
subscapularis|scap|hum|3|.6|sub
teres major|scap|hum|1|.8|tmj
latissimus dorsi|thorax,pelvis|hum|4|.8|ld
Clavicular part of S pectoralis major|clav|hum|2|.8|pecu
Sternocostal part of S pectoralis major|thorax|hum|3|.75|pec
Abdominal part of S pectoralis major|thorax|hum|1|.75|pec
coracobrachialis|scap|hum|1|.6|cb
Long head of S biceps brachii|scap|rad|1|.45|bb
Short head of S biceps brachii|scap|rad|1|.5|bb
S brachialis|hum|ulna|1|.45|bra
brachioradialis|hum|rad|1|.6|bra
Long head of S triceps brachii|scap|ulna|1|.4|tb
Lateral head of S triceps brachii|hum|ulna|1|.4|tb
Medial head of S triceps brachii|hum|ulna|1|.4|tb
anconeus|hum|ulna|1|.5|anc
supinator|ulna|rad|1|.6|pro
Humeral head of S pronator teres|hum|rad|1|.4|pro
pronator quadratus|ulna|rad|1|.7|pro
extensor carpi radialis longus|hum|hand|1|.4|ecu
extensor carpi radialis brevis|hum|hand|1|.3|ecu
extensor carpi ulnaris|hum,ulna|hand|1|.25|ecu
extensor digitorum|hum|hand|1|.3|ecu
flexor carpi radialis|hum|hand|1|.3|fcu
Humeral head of S flexor carpi ulnaris|hum|hand|1|.2|fcu
flexor digitorum superficialis|hum|hand|1|.3|fcu
flexor digitorum profundus|ulna|hand|1|.3|fcu
palmaris longus|hum|hand|1|.4|fcu'''
R=[];HEEL={}
for side,s in(('left','L'),('right','R')):
    t=np.where((ID==[i for i,n in enumerate(nm) if n.lower()==side+' calcaneal tendon'][0])&~bone)[0];y=V[t][:,1];HEEL[s]=V[t][y<y.min()+.02].mean(0)
print('heel',HEEL)
for y in(1.0,1.1,1.2,1.3,1.4):
    m=(abs(V[:,1]-y)<.01)&(abs(V[:,0])<.12);print(y,V[m][:,2].min().round(3),V[m][:,2].max().round(3))
for side,s in(('left','L'),('right','R')):
    bt={b:cKDTree(V[:n0][own==i]) for b,i in ix.items() if (own==i).any()}
    for row in T.split('\n'):
        q,a,b,k,lf,g=row.split('|');k=int(k);q_=q.replace(' S ',' '+side+' ').replace('S ',side+' ') if q.startswith('S ') or ' S ' in q else q
        hit=[i for i,n in enumerate(nm) if n.lower() in ((side+' '+q_).lower(),q_.lower()) and side in n.lower()]
        if len(hit)!=1:print('MISS',side,q,hit);continue
        h=hit[0];vi=np.where((ID==h)&~bone)[0]
        if len(vi)<30:print('few',q,len(vi));continue
        x=V[vi];full=lambda t:t+s if t+s in ix else t
        da=np.min([bt[full(t)].query(x)[0] for t in a.split(',') if full(t) in bt],0);db=np.min([bt[full(t)].query(x)[0] for t in b.split(',') if full(t) in bt],0)
        tr=cKDTree(x);dd,nn=tr.query(x,k=min(12,len(x)));r_=np.repeat(np.arange(len(x)),nn.shape[1]);G=coo_matrix((dd.ravel()+1e-7,(r_,nn.ravel())),(len(x),len(x))).tocsr();G=G.maximum(G.T)
        cc=__import__('scipy.sparse.csgraph',fromlist=['x']).connected_components(G)[1]
        if cc.max():       # join loose pieces at their closest points
            for c in range(1,cc.max()+1):
                m=cc==c;t2=cKDTree(x[~m]);e,j=t2.query(x[m]);u=e.argmin();p,q2=np.where(m)[0][u],np.where(~m)[0][j[u]];G=G.tolil();G[p,q2]=G[q2,p]=e[u]+1e-6;G=G.tocsr();cc[m]=cc[q2]
        near=lambda d:np.where(d<=max(np.quantile(d,.04),.004))[0]
        A0,B0=near(da),near(db);dB=dijkstra(G,indices=B0,min_only=True);far=dB[A0];A0=A0[far>=.55*far.max()];dA=dijkstra(G,indices=A0,min_only=True);far=dA[B0];B0=B0[far>=.55*far.max()];dB=dijkstra(G,indices=B0,min_only=True)
        z=x[A0]-x[A0].mean(0);ax=np.linalg.svd(z,full_matrices=False)[2][0];ax*=np.sign(ax[np.abs(ax).argmax()]);t=z@ax;lab=np.zeros(len(x),int)
        if k>1:          # every point belongs to the spot on the near end it grows from; equal shares side by side
            sa=dijkstra(G,indices=A0,min_only=True,return_predecessors=True)[2];sb=dijkstra(G,indices=B0,min_only=True,return_predecessors=True)[2];tt=np.zeros(len(x));tt[A0]=t
            zb=x[B0]-x[B0].mean(0);bx=np.linalg.svd(zb,full_matrices=False)[2][0];tb=np.zeros(len(x));tb[B0]=zb@bx;ra=tt[sa];rb=tb[sb]
            if np.corrcoef(ra,rb)[0,1]<0:rb=-rb
            sc=lambda q:(q-q.mean())/(q.std()+1e-9);u0=dA/(dA+dB+1e-9);s_=sc(ra)*(1-u0)*np.ptp(t)+sc(rb)*u0*np.ptp(tb)
            for lo in np.arange(0,1,.1):          # equal shares at every station along the muscle
                mm=np.where((u0>=lo)&(u0<=lo+.1))[0]
                if len(mm)>=k:lab[mm]=np.clip((np.argsort(np.argsort(s_[mm]))*k//len(mm)),0,k-1)
        u=dA/(dA+dB+1e-9);f=F[FI==h];vol=abs(np.einsum('ij,ij->i',V[f[:,0]],np.cross(V[f[:,1]],V[f[:,2]])).sum()/6)
        for c in range(k):
            m=lab==c;H=[];nbn=14;e=np.linspace(0,1,nbn+1)
            for i in range(nbn):
                mm=m&(u>=e[i])&(u<=e[i+1])
                if mm.sum()<3:continue
                hh=np.zeros((nb,4));p=np.c_[x[mm],np.ones(mm.sum())]
                for r in range(4):np.add.at(hh,J[vi[mm]][:,r],p*W[vi[mm]][:,r:r+1])
                H.append(hh/mm.sum())
            if len(H)<4:print('thin',q,c,len(H));continue
            # tie both ends to the bone itself, and every place between to the bone it belongs to; places that hang between two bones are left out
            def tie(e,bones,o_):
                e=e[lab[e]==c] if (lab[e]==c).any() else e;best=None
                for t in bones.split(','):
                    t=full(t)
                    if t not in bt:continue
                    pts=V[:n0][own==ix[t]];dd_,j_=bt[t].query(x[e]);
                    if best is None or dd_.mean()<best[0]:best=(dd_.mean(),t,pts[j_].mean(0))
                p_=best[2]
                if o_ and q.split()[-1] in('gastrocnemius','soleus'):p_=HEEL[s]
                h_=np.zeros((nb,4));h_[ix[best[1]]]=np.r_[p_,1];return h_
            K_=[]
            for h_ in H:
                b_=h_[:,3].argmax()
                if h_[b_,3]<.45:continue
                z_=np.zeros((nb,4));z_[b_]=np.r_[h_[:,:3].sum(0),1];K_.append(z_)
            hc=np.array(C[ix['hum'+s]]);cuff=g in('sup','inf','sub')
            if 'hum' in b or 'ulna' in b or 'rad' in b:   # round the ball of the shoulder the flesh lies loose: only places well down the arm count
                K_=[z for z in K_ if not((cuff and z[ix['hum'+s],3]>0) or (not cuff and np.linalg.norm(z[:,:3].sum(0)-hc)<.06))]
            H=[tie(A0,a,0)]+K_+[tie(B0,b,1)]
            P=np.array([h_[:,:3].sum(0) for h_ in H]);L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum()
            R.append(dict(name=q.replace(' S ',' '),side=s,g=g,c=c,H=np.array(H),L=L,vol=vol/k,lf=float(lf),P=P))
import pickle;pickle.dump(R,open('v15/strands.pkl','wb'));print(len(R))
for r in R:
    if r['side']=='L' and r['c']==0:
        v=sum(z['vol'] for z in R if z['side']=='L' and z['name']==r['name'])*1e6;pc=v/(r['L']*100*r['lf']);print('%-34s %3d %5.0f cm3 L %4.1f cm  pcsa %5.1f'%(r['name'],len(r['H']),v,r['L']*100,pc),end='  ')
        print(np.round(r['P'][0],2),np.round(r['P'][-1],2))
