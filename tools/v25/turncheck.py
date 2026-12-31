# what "turned" reads for poses whose shoulder rotation is known by name
import sys,io,contextlib;sys.path[:0]=['v21','v14','v11','.']
with contextlib.redirect_stdout(io.StringIO()):from up21 import *
r0=un(C['ulnaL']-C['humL'])
def tw(R,ax):q=Ro.from_matrix(R).as_quat();a=2*np.arctan2(q[:3]@ax,q[3]);return np.degrees((a+np.pi)%(2*np.pi)-np.pi)
def turn(b):
    T=b.f['thorax'][0];H=T.T@b.f['humL'][0];dd=H@r0;ax=np.cross(r0,dd);n=np.linalg.norm(ax);S=Ro.from_rotvec(ax/n*np.arctan2(n,r0@dd)).as_matrix() if n>1e-8 else IN;return tw(S.T@H,r0),np.degrees(np.arccos(np.clip(dd@r0,-1,1)))
for name,u,f in(('arm down, forearm forward (no rotation)',(0,-1,0),(0,0,1)),('arm down, forearm out to the side (90 outward)',(0,-1,0),(1,0,0)),('arm down, forearm across the belly (90 inward)',(0,-1,0),(-1,0,0)),('arm out to the side, forearm up (90 outward, "hands up")',(1,0,0),(0,1,0)),('arm out to the side, forearm forward (no rotation)',(1,0,0),(0,0,1)),('arm out to the side, forearm down (90 inward)',(1,0,0),(0,-1,0)),('arm forward, forearm up (no rotation)',(0,0,1),(0,1,0)),('arm forward, forearm out to the side (90 outward)',(0,0,1),(1,0,0)),('arm out-down-back 45, forearm up',un(V3(.6,-.6,-.5)),(0,1,0)),('arm out-down-back 45, forearm up and forward',un(V3(.6,-.6,-.5)),un(V3(0,1,.6)))):
    b=B();b.trunk(V3(0,.889,0),0,0,0);b.log={'L':{},'R':{}};Sh=b.shoulder('L',40,0,0);u=np.array(u,float);f=np.array(f,float);Wt=Sh+LA*u+LF*.98*f
    b.reach('L',Wt,un(u-(u@un(Wt-Sh))*un(Wt-Sh)),hand=frame(f,np.cross(f,u)),palm=True);t,l=turn(b);print('%-58s turned %5.0f  (lifted %3.0f, elbow %3.0f)'%(name,t,l,b.log['L']['elbow']))
