# run.py <drive> <tag> key=val...   one set of materials for every movement
import sys,time,os,numpy as np;from frontend import App
d,tag=sys.argv[1:3];K=dict(a.split('=') for a in sys.argv[3:]);f=lambda k,v:float(K.get(k,v));O=App.get_proj_root()+'/out/' if os.path.isdir(App.get_proj_root()+'/out') else 'out/'
z=np.load(O+d+'_drive.npz');X,S,T,Y,ip,kind=[z[k] for k in('X','S','T','Y','ip','kind')];n=int(f('n',len(Y)));app=App.create('fm_'+tag);App.set_backend(K.get('be','cpu'))
app.asset.add.tet('body',X,S,T);sc=app.scene.create();b=sc.add('body')
b.param.set('model',K.get('model','arap')).set('density',1000).set('young-mod',f('fat',10)).set('poiss-rat',f('nu',.45)).set('friction',f('mu',.1)).set('contact-gap',f('gap',.001))
if f('skin',0):b.param.set('skin-young-mod',f('skin',0))
b.set_param_spatial('young-mod',(kind>=1).astype(float),f('mus',40))
p=b.pin(ip.tolist());h=f('h',.1)   # seconds from one key to the next
if np.abs(Y[0]-X[ip]).max()>1e-6:p.move_to(Y[0],0,h)
for i in range(1,n):p.move_to(Y[i],h*i,h*(i+1))
t=time.time();sc=sc.build();print('build s',round(time.time()-t,1));s=app.session.create(sc);fps=1/h
s.param.set('dt',f('dt',.02)).set('fps',fps).set('frames',n+int(f('hold',2))).set('gravity',[0,-f('g',0),0]).set('min-newton-steps',int(f('newton',1))).set('inactive-momentum',bool(f('still',1)))
s=s.build();print('OUT',s.info.path,flush=True);t=time.time();s.start(blocking=True);print('sim s',round(time.time()-t,1),'finished',s.finished())
V=[]
for i in range(n+int(f('hold',2))+1):
    r=s.get.vertex(i)
    if r is None:break
    V.append(np.asarray(r[0],np.float32))
from scipy.spatial import cKDTree
q=np.asarray(X,np.float32);dd,ii=cKDTree(V[0]).query(q);print('order: worst match mm',dd.max()*1e3,'unique',len(np.unique(ii))==len(ii))
V=[v[ii] for v in V]
np.save(O+tag+'.npy',np.array(V));print('frames',len(V),V[0].shape,'start kept',np.abs(V[0]-X).max() if len(V[0])==len(X) else '')
