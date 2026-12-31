# the two hands as closed skins of their own (rest pose), with the finger each point belongs to. -> b/hand_geo.npz
import sys,json;sys.path[:0]=['v23','v11'];import numpy as np,hand3 as H,specs;from scipy.spatial import cKDTree
P=sys.argv[1];m=sys.argv[2];q=np.load('v11/body.npz');V=q['V'].astype(float);F=q['F'];z=H.V;sol=json.load(open('v23/sol_skin.json'));out={}
for side in(0,1):
    sg=1-2*side;hs=H.build(side);k=(V[:,0]*sg>.18)&(V[:,1]<.935)&(V[:,1]>.70)&(V[:,0]*sg<.40)
    f=F[k[F].all(1)];u=np.unique(f);r=-np.ones(len(V),int);r[u]=np.arange(len(u));f=r[f];v=V[u]
    # biggest piece only, then close the open end at the wrist with one point
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    n,l=connected_components(coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),(len(v),)*2),directed=False);b=np.bincount(l).argmax();kk=l==b;r=-np.ones(len(v),int);r[kk]=np.arange(kk.sum());f=r[f[kk[f].all(1)]];u=u[kk];v=v[kk]
    E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);S={tuple(e) for e in E.tolist()};bd=[e for e in S if (e[1],e[0]) not in S];nx=dict((e[1],e[0]) for e in bd);loops=[];left=set(nx)
    while left:
        a=left.pop();L=[a];c=nx[a]
        while c!=a:L.append(c);left.discard(c);c=nx[c]
        loops.append(L)
    print('side',side,'points',len(v),'open loops',[len(L) for L in loops],[v[L].mean(0).round(3).tolist() for L in loops])
    f=f.tolist()
    for L in loops:
        c=len(v);v=np.vstack([v,v[L].mean(0)]);u=np.append(u,-1);f+=[[L[i],L[(i+1)%len(L)],c] for i in range(len(L))]
    f=np.array(f);w=v[f];print('   volume cm3',np.einsum('ij,ij->i',w[:,0],np.cross(w[:,1],w[:,2])).sum()/6*1e6)
    a=sol[json.dumps([0,specs.spec(m,0)])];s=np.array(a['s']);ax=np.array(specs.spec(m,side)[2],float)*[1,sg,sg];ax/=np.linalg.norm(ax);c=np.array([.26*sg,.812,.0805])-s
    dist=lambda p:np.linalg.norm(np.cross(p-c,ax),axis=1)
    # weights of the finger bones for any point, from the nearest points of the page's hand
    own=np.full(len(z),-1);ww=np.zeros((len(z),3))
    for i,d in enumerate(hs):own[d['vi']]=i;ww[d['vi']]=d['w']
    _,j=cKDTree(z).query(v);print('   distance to the page hand, max mm',cKDTree(z).query(v[:-1])[0].max()*1e3)
    print('   thin rod to the resting skin mm',dist(v).min()*1e3)
    for scale in(0,.25,.5,.75,1):
        g=v.copy()
        for i,d in enumerate(hs):
            k=own[j]==i;g[k]=H.bend(d,np.array(a['a'][i])*scale,v[k],ww[j[k]])
        d_=dist(g);print('   closed %.2f'%scale,'nearest skin to the axis mm %.1f'%(d_.min()*1e3),'inside a 14 mm bar',(d_<.014).sum(),'deepest %.1f'%((.014-d_.min())*1e3))
    out.update({'V%d'%side:v,'F%d'%side:f,'u%d'%side:u,'c%d'%side:c,'ax%d'%side:ax,'G%d'%side:g})
np.savez(P+'/b/hand_geo.npz',**out)
