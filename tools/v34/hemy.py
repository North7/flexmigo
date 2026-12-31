import sys,numpy as np,os;mvs=sys.argv[1:]
src=open('v19/tidy.py').read();i=src.index("a=np.load('v19/sim/");sys.argv=['x','frontsquat'];exec(src[:i].replace("mv=sys.argv[1];DO=sys.argv[2:]","mv='x';DO=[]"))
hb=np.where(hem)[0];bk=hb[G[hb,2]<np.median(G[hb,2])-.03];fr=hb[G[hb,2]>np.median(G[hb,2])+.03];P0=np.array(json.load(open('v19/page/walk.json'))['c0'])[0]
for f in mvs:
    a=np.load(f);X,Ms=a['X'],a['M']
    r=[]
    for k in range(0,len(X),6):
        M=Ms[k][0];l=np.linalg.inv(M[:3,:3])@(X[k][n0:].T-M[:3,3:4]) if M.shape==(3,4) else None
        l=l.T-P0;r.append('%d/%d'%(l[bk,1].mean()*1e3,l[fr,1].mean()*1e3))
    print(os.path.basename(f)[:12],' '.join(r))
