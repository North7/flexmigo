# pull every muscle line taut: keep both ends and only the bends that matter, never folding back, changing bone once
import pickle,json,numpy as np
ST=pickle.load(open('v15/strands.pkl','rb'));K=json.load(open('v15/before/walk.json'));BN=K['bones'];C=np.array(K['c0'],float);nb=len(BN);o=[]
def seg(p,a,b):
    t=np.clip((p-a)@(b-a)/((b-a)@(b-a)+1e-12),0,1);return np.linalg.norm(p-a-t*(b-a))
for r in ST:
    H=np.array(r['H']);B=H[:,:,3].argmax(1);P=H[:,:,:3].sum(1);n=len(P);u=P[-1]-P[0];wrap=r['g'] in('gx','gm','gn','da','dm','dp','sa','ld','tz','obl','ilp','pec','pecu','tb','rf','rot')
    # smooth the middle of the flesh into one line, ends fixed
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];Q=P.copy()
    if n>4:
        x=np.linspace(0,1,n);w=np.r_[60,np.ones(n-2),60];deg=min(4 if wrap else 3,n-2);Q=np.stack([np.polyval(np.polyfit(x,P[:,i],deg,w=w),x) for i in range(3)],1);Q[0],Q[-1]=P[0],P[-1]
    # one change of bone on the way (two when there is a bone in between)
    a,b=B[0],B[-1];best=min(range(1,n),key=lambda c:(B[1:c]!=a).sum()+(B[c:-1]!=b).sum()) if a!=b else n
    mid=[x for x in set(B[1:-1]) if x not in(a,b) and (B==x).sum()>=2];T=np.array([a if i<best else b for i in range(n)])
    for m_ in mid:T[1:-1][B[1:-1]==m_]=m_
    if r['name']=='tensor fasciae latae':T[1:-1]=a;Q[1:-1,2]+=.012
    keep=[0,n-1];eps=.012 if wrap else .018
    while len(keep)<(5 if wrap else 4):
        z=max(((seg(Q[i],Q[p],Q[q]),i) for p,q in zip(keep,keep[1:]) for i in range(p+1,q)),default=(0,0))
        if z[0]<eps:break
        i=z[1];keep=sorted(keep+[i])
    # drop places that fold the line back
    ok=True
    while ok and len(keep)>2:
        ok=False
        for j in range(1,len(keep)-1):
            p,q,v=Q[keep[j-1]],Q[keep[j]],Q[keep[j+1]]
            if (q-p)@(v-q)<0:keep.pop(j);ok=True;break
    N=np.zeros((len(keep),nb,4))
    for j,i in enumerate(keep):N[j,T[i]]=np.r_[Q[i],1]
    r=dict(r,H=N,L=np.linalg.norm(np.diff(Q[keep],axis=0),axis=1).sum(),P=Q[keep]);o.append(r)
pickle.dump(o,open('v16/strands.pkl','wb'));print(np.bincount([len(r['H']) for r in o]),'folds left',sum(r['L']/np.linalg.norm(r['P'][-1]-r['P'][0])>1.4 for r in o))
print([(r['name'][:20],r['c'],round(r['L']/np.linalg.norm(r['P'][-1]-r['P'][0]),2)) for r in o if r['side']=='L' and r['L']/np.linalg.norm(r['P'][-1]-r['P'][0])>1.3])
