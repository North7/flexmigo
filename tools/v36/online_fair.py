# the online version as the page shows it: fingers closed by the page's own numbers, and the skin the page hides under the clothes left out
import sys,json;sys.path[:0]=['v23','v11'];import numpy as np,hand3 as H,specs;from kp import posed;from scipy.spatial import cKDTree
P='../ppf';O=P+'/dl/root/out/';q=np.load('v11/body.npz');V,J,W,F=q['V'].astype(float),q['J'].astype(int),q['W'].astype(float),q['F'];so=json.load(open('v23/sol_skin.json'));G=V.copy()
for i in(0,1):
    r=so[json.dumps([i,specs.spec('bsquat',i)])];sg=1-2*i
    for d,a in zip(H.build(i),r['a']):
        t,j=cKDTree(H.V[d['vi']]).query(V);k=t<2e-4;G[k]+=H.bend(d,a,V[k],d['w'][j[k]])-V[k]
    hw=np.clip(((W*np.isin(J,[11,20])).sum(1)-.3)/.68,0,1);hw=hw*hw*(3-2*hw)*(V[:,0]*sg>.15);G+=hw[:,None]*np.array(r['s'])
M=np.load('v19/sim/track_bsquat.npz')['M'];o=np.load(O+'old_bsquat_body.npy').astype(float);hd=(W*np.isin(J,[11,20])).sum(1)>.3;R=np.fromfile('v19/sim/bsquat.rod','<f4').reshape(-1,2)
for n,f in enumerate((100,165,230)):
    print('online hand open, against stored body mm',np.abs(posed(M[f],V,J,W)-o[n])[hd].max()*1e3);y=posed(M[f],G,J,W);o[n][hd]=y[hd];k=hd&(abs(y[:,0])>.3);d=np.hypot(y[k][:,1]-R[f,0],y[k][:,2]-R[f,1])-.014;print('   frame',f,'hand skin points in the bar',(d<0).sum(),'deepest %.1f mm'%(-d.min()*1e3))
np.save(O+'old_bsquat_bodyG.npy',o.astype('f4'))
w='$FLEXMIGO/walker/';j=json.load(open(w+'bsquat.json'));b=np.fromfile(w+'bsquat.bin','u1');a,l=j['cloth']['hid'][:2];h=np.unpackbits(b[a:a+l])[:len(V)].astype(bool);T=np.load(O+'tri_old.npy');T2=T[~h[T].all(1)];np.save(O+'tri_online.npy',T2);print('hidden skin points',h.sum(),'of',len(V),'triangles left',len(T2),'of',len(T))
s=np.load(P+'/b/solid.npz');n=(s['R'][:,1]>1.40);
for a_ in np.arange(1.40,1.64,.03):
    k=(s['R'][:,1]>a_)&(s['R'][:,1]<=a_+.03);print('height %.2f points %d, spine or skull bone inside %d'%(a_,k.sum(),(k&(s['kind']==2)&(~s['sf'])).sum()))
