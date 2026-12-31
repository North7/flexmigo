import json,re,numpy as np
from scipy.spatial import cKDTree
import scipy.sparse as sp
z=np.load('m.npz');V=z['V'].astype(float);Nn=z['N'].astype(float);C=z['C'];I=z['I'];M=json.load(open('m.json'))
idx={m['name']:k for k,m in enumerate(M)}
def vs(n): m=M[idx[n]];return V[m['v0']:m['v1']]
def sphere(p):
    A=np.c_[2*p,np.ones(len(p))];s=np.linalg.lstsq(A,(p**2).sum(1),rcond=None)[0];return s[:3],np.sqrt(s[3]+s[:3]@s[:3])
def fitsphere(p):
    for _ in range(12):
        c,r=sphere(p);e=abs(np.linalg.norm(p-c,axis=1)-r);p=p[e<=np.quantile(e,.93)]
    return c,r
f=vs('Left femur');hip,r=fitsphere(f[(f[:,0]<f[:,0].min()+.03*0+np.quantile(f[f[:,1]>.86][:,0],.35))&(f[:,1]>.86)]);print('hip',hip,r)
k=f[(f[:,1]<.49)&(f[:,2]<-.002)];A=np.c_[2*k[:,1:],np.ones(len(k))];s=np.linalg.lstsq(A,(k[:,1:]**2).sum(1),rcond=None)[0]
kn=f[f[:,1]<.49];knee=np.array([(kn[:,0].min()+kn[:,0].max())/2,s[0],s[1]]);print('knee',knee)
t=vs('Left talus');ank=np.array([t[:,0].mean(),.066,-.004]);print('ankle',ank)
h=vs('Left humerus');hh=h[(h[:,1]>1.37)];sh,r=fitsphere(hh[hh[:,0]<np.quantile(hh[:,0],.5)]);print('shoulder',sh,r)
e=h[h[:,1]<1.135];elb=np.array([(e[:,0].min()+e[:,0].max())/2,1.122,e[:,2].mean()]);print('elbow',elb)
wr=(vs('Left lunate').mean(0)+vs('Left scaphoid').mean(0))/2;wr[1]+=.006;print('wrist',wr)
mt=[vs(f'Left {o} metatarsal bone') for o in('first','second','fifth')]
mtp=np.array([.09,.024,.112]);print('mt1 end',mt[0][mt[0][:,2]>.1].mean(0))
SEG=['AX','thigh','pat','shank','foot','toe','hum','ulna','rad','hand']
def segof(n):
    if re.search('toe',n):return'toe'
    if re.search('finger|thumb|metacarpal|capitate|hamate|lunate|pisiform|scaphoid|trapezi[u]m$|trapezoid|Left trapezium|Right trapezium',n):return'hand'
    if re.search('metatarsal|cuneiform|cuboid|Navicular|talus|calcaneus',n):return'foot'
    for a,b in(('femur','thigh'),('patella','pat'),('tibia','shank'),('fibula','shank'),('humerus','hum'),('ulna','ulna'),('radius','rad')):
        if a in n:return b
    return'AX'
RULES=[(r'gluteus|piriformis|gemellus|obturator|quadratus femoris|psoas|iliacus|adductor (longus|brevis|magnus|minimus)|pectineus','AX thigh'),
(r'rectus femoris','AX thigh pat shank'),(r'gracilis|sartorius|semimembranosus|semitendinosus|Long head of \w+ biceps femoris|iliotibial|tensor fasciae','AX thigh shank'),
(r'vastus','thigh pat shank'),(r'Short head of \w+ biceps femoris|popliteus','thigh shank'),(r'gastrocnemius|plantaris','thigh shank foot'),
(r'calcaneal tendon|soleus|tibialis|fibularis','shank foot'),(r'(flexor|extensor) (digitorum|hallucis) longus','shank foot toe'),
(r'foot|hallucis|flexor digitorum brevis','foot toe'),
(r'hand|pollicis brevis|opponens pollicis|adductor pollicis|flexor pollicis brevis|lumbricals|retinaculum of \w+ wrist','hand'),
(r'deltoid|pectoralis major|latissimus|teres (major|minor)|spinatus|subscapularis|coracobrachialis','AX hum'),
(r'triceps','AX hum ulna'),(r'biceps brachii','AX hum ulna rad'),(r'brachialis|anconeus','hum ulna'),
(r'brachioradialis|pronator teres|supinator','hum ulna rad'),(r'pronator quadratus','ulna rad'),
(r'carpi|digitorum|palmaris|digiti minimi','hum ulna rad hand'),(r'pollicis|indicis','ulna rad hand')]
def rule(n):
    if re.search(r'extensor pollicis brevis',n): return 'ulna rad hand'
    if re.search(r'Lateral head of \w+ triceps|Medial head of \w+ triceps',n): return 'hum ulna'
    if 'extensor hallucis brevis' in n or 'plantar interosseous' in n: return 'foot toe'
    for a,b in RULES:
        if re.search(a,n):return b
    return'AX'
def side(m): return {'left':0,'right':1}.get(m['side'],2)
# ---- finger curl baked into the rest shape
def rod(a,t):
    a=a/np.linalg.norm(a);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
T4=np.eye(4)
bones={0:[],1:[]};mats={0:[],1:[]}
for sd,S in((0,'left'),(1,'right')):
    for f_,ord_ in(('index','second'),('middle','third'),('ring','fourth'),('little','fifth'),('thumb','first')):
        names=[f'{S.capitalize()} {ord_} metacarpal bone']+[f'{p} phalanx of {S} {f_}'+('' if f_=='thumb' else ' finger') for p in(('Proximal','Distal') if f_=='thumb' else('Proximal','Middle','Distal'))]
        P=[vs(n) for n in names]; d=P[-1].mean(0)-P[0].mean(0);d/=np.linalg.norm(d)
        n=np.array([0,0,1.]) if f_!='thumb' else np.array([-.6 if sd==0 else .6,0,.8]); n=n-(n@d)*d;n/=np.linalg.norm(n); ax=np.cross(d,n)
        ang={'index':(18,28,14),'middle':(24,32,16),'ring':(28,34,18),'little':(30,34,18),'thumb':(8,14)}[f_]
        X=np.eye(4);bones[sd].append(P[0]);mats[sd].append(X)
        for p,a in zip(P[1:],ang):
            pr=p@d;c=p[pr<np.quantile(pr,.12)].mean(0);R=np.eye(4);R[:3,:3]=rod(ax,np.radians(a));R[:3,3]=c-R[:3,:3]@c;X=X@R
            bones[sd].append(p);mats[sd].append(X)
curl={sd:(cKDTree(np.concatenate(bones[sd])),np.concatenate([np.full(len(b),i) for i,b in enumerate(bones[sd])]),np.array(mats[sd])) for sd in(0,1)}
V0=V.copy()
def docurl(v,n,sd,rigid):
    tr,lab,MM=curl[sd]
    if rigid:
        w=np.bincount(lab[tr.query(v,k=1)[1]],minlength=len(MM)).astype(float);w=(w==w.max())*1.;w=np.tile(w,(len(v),1))
    else:
        dd,ii=tr.query(v,k=24);w=np.zeros((len(v),len(MM)));wt=1/(dd+.0015)**3
        for j in range(24):np.add.at(w,(np.arange(len(v)),lab[ii[:,j]]),wt[:,j])
    w/=w.sum(1,keepdims=True);m=np.einsum('vb,bij->vij',w,MM)
    return np.einsum('vij,vj->vi',m[:,:3,:3],v)+m[:,:3,3],np.einsum('vij,vj->vi',m[:,:3,:3],n)
# ---- bones trees
tree={}
for sd in(0,1):
    for s in SEG:
        P=[V0[m['v0']:m['v1']] for m in M if m['layer']=='skeleton' and segof(m['name'])==s and (side(m)==sd or s=='AX')]
        if s not in('AX',): P=[p for p in P]
        tree[sd,s]=cKDTree(np.concatenate(P))
BN=['pelvis','thorax','head']+[s+'L' for s in SEG[1:]]+[s+'R' for s in SEG[1:]]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
W=np.zeros((len(V),len(BN)))
def axial(y):
    a=ss(.99,1.19,y);b=ss(1.43,1.565,y);return np.stack([1-a,a*(1-b),a*b],-1)
HIPPY=re.compile('hip bone|Sacrum')
for m in M:
    a,b=m['v0'],m['v1'];v=V0[a:b];sd=side(m)
    if m['layer']=='skeleton':
        s=segof(m['name'])
        if s=='AX':
            n=m['name']
            if 'Intervertebral' in n:w=axial(v[:,1])
            elif HIPPY.search(n):w=np.tile([1.,0,0],(b-a,1))
            elif 'vertebra' in n or n in('Atlas','Axis'):w=np.tile(axial(v[:,1].mean()),(b-a,1))
            elif v[:,1].mean()>1.5:w=np.tile([0,0,1.],(b-a,1))
            else:w=np.tile([0,1.,0],(b-a,1))
            W[a:b,:3]=w
        else:W[a:b,BN.index(s+'LR'[sd])]=1
        rigid=True
    else:
        L=rule(m['name']).split();rigid=False
        if sd==2:L=['AX'];sd=0
        d=np.stack([tree[sd,s].query(v)[0] for s in L],1)+.002
        w=1/d**2.5;w/=w.sum(1,keepdims=True)
        # smooth over the mesh
        f=(I[m['i0']:m['i1']]-a).reshape(-1,3);n=b-a
        G=sp.coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),(n,n)).tocsr();G=((G+G.T)>0).astype(float);dg=np.asarray(G.sum(1)).ravel();dg[dg==0]=1
        G=sp.diags(1/dg)@G
        for _ in range(14):w=.5*w+.5*(G@w)+0*w
        w/=np.maximum(w.sum(1,keepdims=True),1e-9)
        for j,s in enumerate(L):
            if s=='AX':W[a:b,:3]+=w[:,j:j+1]*axial(v[:,1])
            else:W[a:b,BN.index(s+'LR'[sd])]+=w[:,j]
    if sd<2 and v[:,1].min()<.88 and abs(v[:,0]).max()>.2:
        V[a:b],Nn[a:b]=docurl(v,Nn[a:b],sd,rigid) if (rigid and segof(m['name'])=='hand') or not rigid else (v,Nn[a:b])
Nn/=np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9)
# top 4
o=np.argsort(-W,1)[:,:4];w4=np.take_along_axis(W,o,1);print('lost weight',(1-w4.sum(1)).max());w4/=w4.sum(1,keepdims=True)
q=np.floor(w4*255+.5).astype(int);q[:,0]+=255-q.sum(1)
mir=np.array([-1,1,1])
c0={'pelvis':[0,hip[1],hip[2]],'thorax':[0,1.09,-.01],'head':[0,1.5,-.01]}
for s,c in dict(thigh=hip,pat=knee,shank=knee,foot=ank,toe=mtp,hum=sh,ulna=elb,rad=elb,hand=wr).items():
    c0[s+'L']=c;c0[s+'R']=np.array(c)*mir
# forearm twist axis: radial head -> distal ulna
ra=vs('Left radius');ul=vs('Left ulna');rh=ra[ra[:,1]>1.10].mean(0);du=ul[ul[:,1]<.90].mean(0);c0['radL']=rh;c0['radR']=rh*mir
cal=vs('Left calcaneus');toeP=vs('Distal phalanx of left big toe')
pts=dict(heel=[float(cal[:,0].mean()),.010,float(cal[:,2].min()+.012)],ball1=[.09,.012,.108],ball5=[float(mt[2][:,0].max()-.006),.008,float(mt[2][:,2].max()-.006)],tip=[float(toeP[:,0].mean()),.010,float(toeP[:,2].max()-.004)])
print(pts,'fore axis',rh,du)
np.savez('rig.npz',V=V,N=Nn,C=C,I=I,J=o.astype('u1'),W=q.astype('u1'))
json.dump(dict(bones=BN,c0={k:list(map(float,v)) for k,v in c0.items()},pts=pts,foreaxis=list(map(float,du-rh)),wrist=list(map(float,wr)),elbow=list(map(float,elb))),open('rig.json','w'))
from collections import defaultdict
g=defaultdict(list)
for m in M:
    if m['layer']!='skeleton' and m['side']=='left':g[rule(m['name'])].append(m['name'].replace('Left ','').replace(' of left',''))
for k,v in g.items():print(k,':',', '.join(v))
