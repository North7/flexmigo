# second stage: run3.py <drive> <tag> body=<tag of stage one> : the clothes on the body that was worked out first
import sys,time,numpy as np;from frontend import App
from frontend._session_ import kept_vertex_order
d,tag=sys.argv[1:3];K=dict(a.split('=') for a in sys.argv[3:]);f=lambda k,v:float(K.get(k,v));O=App.get_proj_root()+'/out/'
z=np.load(O+d+'_drive.npz');n=len(z['Y']);h=f('h',.06);bev=int(f('bev',2));B=np.load(O+K['body']+'_body.npy').astype(float);S=z['S'];u=np.unique(S);r=-np.ones(len(z['X']),int);r[u]=np.arange(len(u));S=r[S];B=B[:,u];B[0]=z['X'][u];print('body',B.shape)
c=np.load(O+'cloth0.npz');x,ct,n0,nt0=c['X'],c['T'],int(c['n0']),int(c['nt0']);app=App.create('fm_'+tag);App.set_backend(K.get('be','cpu'));app.asset.add.tri('body',B[0],S);sc=app.scene.create();b=sc.add('body');b.param.set('friction',.35).set('contact-gap',f('gap',.0015));p=b.pin()
for i in range(1,len(B)):p.move_to(B[i],h*bev*(i-1),h*bev*i)
parts=[]
for nm,a,tr in(('shorts',x[:n0],ct[:nt0]),('shirt',x[n0:],ct[nt0:]-n0)):
    app.asset.add.tri(nm,a,tr);o=sc.add(nm);o.param.set('density',f('cd',.18)).set('young-mod',f('cy',1000)).set('poiss-rat',.35).set('bend',f('cb',4.3)).set('strain-limit',f('cs',.25)).set('friction',.35).set('contact-gap',f('gap',.0015));parts.append((nm,a))
sc=sc.build();s=app.session.create(sc);ev=int(f('every',2));T=h*bev*(len(B)-1)
s.param.set('dt',f('dt',.01)).set('fps',1/(h*ev)).set('frames',int(round(T/(h*ev)))+int(f('hold',0))).set('min-newton-steps',1).set('target-toi',f('tt',.8))
s=s.build();t=time.time();s.start(blocking=True);print('sim s',round(time.time()-t,1),'finished',s.finished());mp=kept_vertex_order(s.info.path);V=[]
for i in range(9999):
    q=s.get.vertex(i)
    if q is None:break
    V.append(np.asarray(q[0],np.float32))
for nm,a in parts:
    k=min((k for k in mp if len(mp[k])==len(a)),key=str);v=np.array([q[mp[k]] for q in V]);print(nm,v.shape,'start off mm',np.abs(v[0]-a).max()*1e3);np.save(O+'%s_%s.npy'%(tag,nm),v)
