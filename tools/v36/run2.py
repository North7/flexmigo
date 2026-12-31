# run2.py <drive> <tag> key=val...  body and clothes together, one set of materials for every movement
import sys,time,os,numpy as np;from frontend import App
d,tag=sys.argv[1:3];K=dict(a.split('=') for a in sys.argv[3:]);f=lambda k,v:float(K.get(k,v));O=App.get_proj_root()+'/out/'+os.environ.get('SUB','')
z=np.load(O+d+'_drive.npz');X,S,T,Y,ip,kind=[z[k] for k in('X','S','T','Y','ip','kind')];n=int(f('n',len(Y)));app=App.create('fm_'+tag);App.set_backend(K.get('be','cpu'));c=np.load(O+'cloth0.npz');x,ct,n0,nt0=c['X'],c['T'],int(c['n0']),int(c['nt0'])
app.asset.add.tet('body',X,S,T);sc=app.scene.create();b=sc.add('body')
b.param.set('model',K.get('model','arap')).set('density',1000).set('young-mod',f('fat',10)).set('poiss-rat',f('nu',.45)).set('friction',f('mu',.35)).set('contact-gap',f('gap',.001)).set('contact-offset',f('off',0)).set('allow-rest-proximity',1.0 if f('off',0) else 0.0)
if f('skin',0):b.param.set('skin-young-mod',f('skin',0))
b.set_param_spatial('young-mod',np.maximum((kind>=1).astype(float),z['fib']*f('fibr',0) if 'fib' in z else 0),f('mus',40));p=b.pin(ip.tolist());h=f('h',.06)
for i in range(1,n):p.move_to(Y[i],h*i,h*(i+1))
parts=[('body',X)]
if f('cloth',1):
    for nm,a,tr in(('shorts',x[:n0],ct[:nt0]),('shirt',x[n0:],ct[nt0:]-n0)):
        app.asset.add.tri(nm,a,tr);o=sc.add(nm);o.param.set('density',f('sd',f('cd',.18)) if nm=='shorts' else f('cd',.18)).set('young-mod',f('sy',f('cy',5500)) if nm=='shorts' else f('cy',5500)).set('poiss-rat',f('cn',.35)).set('bend',f('sb',f('cb',4.3)) if nm=='shorts' else f('cb',4.3)).set('strain-limit',f('ss',f('cs',.05)) if nm=='shorts' else f('cs',.05)).set('friction',f('mu',.35)).set('contact-gap',f('gap',.001))
        if nm=='shorts' and f('rs',0):o.set_rest_vert(np.load(O+'rest_shorts.npy'))   # cut from a pattern of its own (fem_pattern.py)
        elif nm=='shorts' and f('pw',1)!=1:o.set_rest_vert(np.asarray(a)*[f('pw',1),f('pl',1),f('pw',1)])   # the pattern the leggings are cut from: narrower and shorter than the body
        parts.append((nm,a))
if K.get('bar'):   # a hard round bar on its own path, only the part between the hands
    bz=np.load(O+K['bar']);Q=bz['Y'];app.asset.add.tri('bar',Q[0],bz['F']);o=sc.add('bar');o.param.set('friction',f('mu',.35)).set('contact-gap',f('gap',.001));pb=o.pin()
    for i in range(1,n):pb.move_to(Q[i],h*i,h*(i+1))
t=time.time();sc=sc.build();print('build s',round(time.time()-t,1));s=app.session.create(sc);hold=int(f('hold',1));ev=int(f('every',1))
s.param.set('dt',f('dt',.02)).set('fps',1/(h*ev)).set('frames',(n+hold)//ev).set('target-toi',f('tt',.25)).set('gravity',[0,-f('g',9.8),0]).set('min-newton-steps',int(f('newton',1))).set('inactive-momentum',bool(f('still',1)))
s=s.build();print('OUT',s.info.path,flush=True);t=time.time();s.start(blocking=True);print('sim s',round(time.time()-t,1),'finished',s.finished())
from frontend._session_ import kept_vertex_order
mp=kept_vertex_order(s.info.path);print({k:len(v) for k,v in mp.items()});V=[]
for i in range((n+hold)//ev+1):
    r=s.get.vertex(i)
    if r is None:break
    V.append(np.asarray(r[0],np.float32))
for nm,a in parts:
    k=min((k for k in mp if len(mp[k])==len(a)),key=str)
    v=np.array([q[mp[k]] for q in V]);print(nm,k,v.shape,'start off mm',np.abs(v[0]-a).max()*1e3);np.save(O+'%s_%s.npy'%(tag,nm),v)
np.save(O+'tri_body.npy',S);np.save(O+'tri_shorts.npy',ct[:nt0]);np.save(O+'tri_shirt.npy',ct[nt0:]-n0)
