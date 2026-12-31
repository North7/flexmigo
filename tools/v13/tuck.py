# how far each point steps back (0..1 of .045 m) → v13/tuck.npz ; prints what changes on the standing body
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
K,buf,P,ID,J,W,N,T,cn=load();nm=[x[0].lower() if x else '' for x in K['names']]+['head'];e=np.load('v13/cover.npz')['e'];ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));h0=1-ss(0,.06,e);h=h0.copy()
has=lambda p:np.array([bool(re.search(p,x)) for x in nm]+[False]*50)[ID]
y=P[:,1]
for p,v,w in(('serratus anterior',.55,ss(1.36,1.30,y) if False else 1-ss(1.30,1.36,y)),(r'^(left|right) scapula$',.7,1-ss(1.28,1.32,y)),('rhomboid',.75,1.),(r'\brib$|intercostal|serratus posterior|iliocostalis|longissimus|subscapularis',.8,1.)):
    m=has(p);print(p,m.sum());h[m]=np.maximum(h[m],(v*w*np.ones(len(P)))[m])
np.savez('v13/tuck.npz',h=h)
X=kp.posed(mats(K,frames('squat'),0),P,J,W,False);A={}
for a in np.arange(16)*np.pi/8:
    d=np.array([np.sin(a),.1,np.cos(a)]);d/=np.linalg.norm(d);o=[ID[T[O.clip(0),0]]*(O>=0)-(O<0) for O in(view(X-(k*.045)[:,None]*d if k is not None else X,T,d,2,lo=np.array([-1,-.1,-2.]))[2] for k in(None,h0,h))]
    for t,(u,v) in(('old→cover',(o[0],o[1])),('cover→order',(o[1],o[2]))):
        s=tuple(min(x,y) for x,y in zip(u.shape,v.shape));u,v=u[:s[0],:s[1]],v[:s[0],:s[1]];m=u!=v
        for (i,j),n in zip(*[z.tolist() for z in np.unique(np.stack([u[m],v[m]],1),axis=0,return_counts=True)]) if m.any() else []:A[t,i,j]=max(A.get((t,i,j),0),n*.04)
for t in('old→cover','cover→order'):print(t,[(nm[i][:28] if i<len(nm) else i,'→',nm[j][:28] if j<len(nm) else j,round(v,1)) for (q,i,j),v in sorted(A.items(),key=lambda x:-x[1]) if q==t][:16])
