# what is wrong between skin and clothes in a shipped movement: drawn skin that comes through the cloth, hidden skin that no cloth covers. python v19/poke.py <move>... (needs v19/sim/<move>.xs.npz from dec.py)
import sys,json,numpy as np;sys.path.insert(0,'v11');from kp import posed;from scipy.spatial import cKDTree
q=np.load('v19/hang.npz');T=q['T'];nA=len(q['X']);US=np.unique(T);mp=-np.ones(nA,int);mp[US]=np.arange(len(US));T=mp[T];n=len(US);n0=int((US<int(q['n0'])).sum());rim=q['rim'][US];GRc=q['GR'][US]
z=np.load('v11/body.npz');SV,SJ,SW,SF=z['V'],z['J'].astype(int),z['W'],z['F'];saw=(SW*np.isin(SJ,[8,9,10,11,17,18,19,20])).sum(1)
def nrm(x,F,n):
    c=np.cross(x[F[:,1]]-x[F[:,0]],x[F[:,2]]-x[F[:,0]]);v=np.zeros((n,3));[np.add.at(v,F[:,k],c) for k in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-12)
_d,_i=cKDTree(GRc).query(SV,k=1);under=(_d<.05)&(rim[_i]>.012)
def look(mv,hid=None,X=None,verbose=1):
    a=np.load('v19/sim/%s.xs.npz'%mv);X=a['X'] if X is None else X;Ms=a['M']
    if hid is None:
        S=json.load(open('v19/page/%s.json'%mv))['cloth'];b=open('v19/page/%s.bin'%mv,'rb').read();hid=np.unpackbits(np.frombuffer(b[S['hid'][0]:S['hid'][0]+S['hid'][1]],'u1'))[:len(SV)].astype(bool)
    PK=np.zeros(len(SV),int);HO=np.zeros(len(SV),int);fr=[];DP=np.zeros(len(SV))
    for k in range(0,len(X),2):
        x=X[k].astype(float);y=posed(Ms[k],SV,SJ,SW);sn=nrm(y,SF,len(y));cn=nrm(x,T,n);tr=cKDTree(x)
        i=np.where(~hid&under)[0];d,j=tr.query(y[i],k=1,distance_upper_bound=.03);ok=np.isfinite(d);j=np.minimum(j,n-1);g=((y[i]-x[j])*cn[j]).sum(1);lat=np.sqrt(np.maximum(d**2-g**2,0));p=ok&(g>.0008)&(lat<.008)&((cn[j]*sn[i]).sum(1)>.3)&(rim[j]>.008);PK[i[p]]+=1;DP[i[p]]=np.maximum(DP[i[p]],g[p])
        i2=np.where(hid)[0];near=np.min([tr.query(y[i2]+sn[i2]*t_,k=1,distance_upper_bound=.05)[0] for t_ in(-.03,-.015,0,.01,.02,.035,.05)],0);h=near>.013;HO[i2[h]]+=1;fr.append((int(p.sum()),int(h.sum())))
    if verbose:
        pk=PK>0;ho=HO>0;cat=lambda m:'arm %d trunk %d | y>1.38 %d, 1.2-1.38 %d, <1.2 %d'%((m&(saw>.5)).sum(),(m&(saw<=.5)).sum(),(m&(SV[:,1]>1.38)).sum(),(m&(SV[:,1]>1.2)&(SV[:,1]<=1.38)).sum(),(m&(SV[:,1]<=1.2)).sum())
        print(mv,'poke pts',int(pk.sum()),'deepest mm %.0f'%(DP.max()*1000),cat(pk),'| holes',int(ho.sum()),cat(ho),'| per frame',fr[::3])
    return PK,HO,DP
if __name__=='__main__':
    for m in sys.argv[1:]:look(m)
