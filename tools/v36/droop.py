# how stiff is the cloth really: a strip held at one end and left to hang over an edge (the textile trade's bending length: overhang/2 when the tip hangs 41.5 deg below the edge; cotton jersey about 1.5-2 cm). droop.py bend young strain-limit density overhang_cm...
import sys,numpy as np;from frontend import App
b,y,sl,de=map(float,sys.argv[1:5])
for ov in map(float,sys.argv[5:]):
    L=ov/100;h=.008;nx=int(round((L+.024)/h));nz=4;P=np.array([[i*h-.024,0,j*h*.9] for i in range(nx+1) for j in range(nz+1)]);I=lambda i,j:i*(nz+1)+j;T=[]
    for i in range(nx):
        for j in range(nz):q=(I(i,j),I(i+1,j),I(i+1,j+1),I(i,j+1));T+=([[q[0],q[1],q[2]],[q[0],q[2],q[3]]] if (i+j)%2 else [[q[0],q[1],q[3]],[q[1],q[2],q[3]]])
    nm='droop';app=App.create(nm);App.set_backend('cpu');app.asset.add.tri('s',P,np.array(T));sc=app.scene.create();o=sc.add('s');o.param.set('density',de).set('young-mod',y).set('poiss-rat',.35).set('bend',b).set('strain-limit',sl).set('contact-gap',.0015);o.pin(np.where(P[:,0]<=1e-6)[0].tolist())
    s=app.session.create(sc.build());s.param.set('dt',.02).set('fps',10).set('frames',30).set('gravity',[0,-9.8,0]).set('inactive-momentum',False);s=s.build();s.start(blocking=True);from frontend._session_ import kept_vertex_order;mp=kept_vertex_order(s.info.path);m_=list(mp.values())[0];v=np.asarray(s.get.vertex(30)[0])[m_];u=np.asarray(s.get.vertex(26)[0])[m_];tip=v[-(nz+1):].mean(0);print('RES bend',b,'young',y,'overhang cm',ov,'tip angle',round(float(np.degrees(np.arctan2(-tip[1],max(tip[0],1e-6)))),1),'length kept',round(float(np.linalg.norm(np.diff(v[::nz+1],axis=0),axis=1).sum()/(nx*h)),3),'still moving mm',round(float(np.abs(v-u).max()*1e3),2),flush=True)
