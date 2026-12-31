# hand_run.py <tag> key=val : both hands close on the bar, flesh gives way -> out/<tag>_hand{0,1}.npy
import sys,time,numpy as np;from frontend import App
from frontend._session_ import kept_vertex_order
tag=sys.argv[1];K=dict(a.split('=') for a in sys.argv[2:]);f=lambda k,v:float(K.get(k,v));O=App.get_proj_root()+'/out/'+__import__('os').environ.get('SUB','');z=np.load(O+'hand.npz');app=App.create('fm_'+tag);App.set_backend('cpu');h=f('h',.05);sc=None;parts=[]
for s in(0,1):app.asset.add.tet('hand%d'%s,z['X%d'%s],z['S%d'%s],z['T%d'%s]);app.asset.add.tri('bar%d'%s,z['B%d'%s][0],z['BF%d'%s])
sc=app.scene.create()
for s in(0,1):
    b=sc.add('hand%d'%s);b.param.set('model','snhk').set('density',1000).set('young-mod',f('fat',10)).set('poiss-rat',.49).set('friction',.35).set('contact-gap',f('gap',.0004)).set('skin-young-mod',f('skin',300));p=b.pin(z['ip%d'%s].tolist());Y=z['Y%d'%s];n=len(Y)
    for i in range(1,n):p.move_to(Y[i],h*(i-1),h*i)
    o=sc.add('bar%d'%s);o.param.set('friction',.35).set('contact-gap',f('gap',.0004));q=o.pin();B=z['B%d'%s]
    for i in range(1,n):q.move_to(B[i],h*(i-1),h*i)
    parts.append(('hand%d'%s,len(z['X%d'%s])))
sc=sc.build();s=app.session.create(sc);s.param.set('dt',f('dt',.01)).set('fps',1/(2*h)).set('frames',(n+3)//2).set('gravity',[0,0,0]).set('min-newton-steps',1).set('target-toi',.8).set('inactive-momentum',False)
s=s.build();t=time.time();s.start(blocking=True);print('sim s',round(time.time()-t,1),'finished',s.finished());mp=kept_vertex_order(s.info.path);print({k:len(v) for k,v in mp.items()});V=[]
for i in range(999):
    r=s.get.vertex(i)
    if r is None:break
    V.append(np.asarray(r[0],np.float32))
for nm,c in parts:
    X=z['X'+nm[-1]];best=min((np.abs(V[0][mp[k]]-X).max(),k) for k in mp if len(mp[k])==c);v=np.array([q[mp[best[1]]] for q in V]);print(nm,v.shape,'start off mm',best[0]*1e3);np.save(O+'%s_%s.npy'%(tag,nm),v)
