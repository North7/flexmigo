import sys,time
from frontend import App
be=sys.argv[1];print(App.list_backends());App.set_backend(be)
app=App.create("bench_"+be)
V,F=app.mesh.square(res=64,ex=[0,0,1],ey=[0,1,0]);app.asset.add.tri("sheet",V,F)
V,F=app.mesh.icosphere(r=0.5,subdiv_count=4);app.asset.add.tri("sphere",V,F)
sc=app.scene.create()
for i in range(5):
    o=sc.add("sheet");o.at(i*.25,0,0);o.pin(o.grab([0,1,0]));o.param.set("strain-limit",.05)
sc.add("sphere").at(-1,0,0).jitter().pin().move_by([8,0,0],t_start=0,t_end=5)
sc=sc.build();s=app.session.create(sc);s.param.set("dt",.01).set("min-newton-steps",8).set("frames",12)
s=s.build();t=time.time();s.start(blocking=True);print(be,'12 frames',round(time.time()-t,1),'s finished',s.finished())
