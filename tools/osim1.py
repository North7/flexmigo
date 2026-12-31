# our squat -> OpenSim model: scale, joint angles, joint loads, and what every muscle can do in every frame
import opensim as o,numpy as np,json,sys
o.Logger.setLevelString('error')
name,S=sys.argv[1],sys.argv[2];raj=name=='raj'
w=json.load(open(S+'/walker/walk.json'));Q=np.array(json.load(open(S+'/walker/squat.json'))['frames'],float);C=np.array(w['c0'],float)
N=60;T=3.6;Q=Q[:,::2]                     # 60 moments
A=np.array([[0,0,1],[0,1,0],[-1,0,0.]])   # ours (x left, y up, z ahead) -> OpenSim (x ahead, y up, z right)
def rot(q,v):
    u=q[:,:3];s=q[:,3:];return v+2*np.cross(u,np.cross(u,v)+s*v)
def pt(b,x):return (Q[b,:,4:7]+rot(Q[b,:,:4],np.tile(np.asarray(x,float)-C[b],(N,1))))@A.T
L,Rr=(3,12) if C[3,0]>0 else (12,3);so=lambda r,l:{'r':r,'l':l}
hip=so(Rr,L);print('right hip x',C[hip['r'],0],'left',C[hip['l'],0])
m=o.Model('models/%s.osim'%name);m.initSystem()
V=lambda a:o.Vec3(*[float(x) for x in a]);nv=lambda p:np.array([p.get(i) for i in range(3)])
def jp(M,s,j):return nv(M.getJointSet().get(j).getChildFrame().getPositionInGround(s))
s=m.initSystem();kn='walker_knee' if raj else 'knee'
P={j:jp(m,s,j) for j in('hip_r','hip_l',kn+'_r','ankle_r','mtp_r','back')}
o_=lambda b:A@C[b]
sh=.5*(o_(8)+o_(17));hm=.5*(o_(3)+o_(12))
smod=(P['hip_r']+P['hip_l'])/2+np.array([-.02,.531,0])         # shoulder height above the hips in the full body model
f={'pelvis':abs(o_(3)-o_(12))[2]/abs(P['hip_r']-P['hip_l'])[2],
   'femur':np.linalg.norm(o_(hip['r'])-o_(hip['r']+2))/np.linalg.norm(P['hip_r']-P[kn+'_r']),
   'tibia':np.linalg.norm(o_(hip['r']+2)-o_(hip['r']+3))/np.linalg.norm(P[kn+'_r']-P['ankle_r']),
   'foot':abs(o_(hip['r']+4)-o_(hip['r']+3))[0]/abs(P['mtp_r']-P['ankle_r'])[0],'torso':(sh-hm)[1]/.531}
if raj:
    a=[jp(m,s,j) for j in('acromial_r','elbow_r','radius_hand_r')]
    f['humerus']=np.linalg.norm(o_(hip['r']+5)-o_(hip['r']+6))/np.linalg.norm(a[0]-a[1]);f['fore']=np.linalg.norm(o_(hip['r']+6)-o_(hip['r']+8))/np.linalg.norm(a[1]-a[2])
print('scale',{k:round(v,3) for k,v in f.items()})
key=lambda b:next(v for k,v in {'pelvis':'pelvis','femur':'femur','patella':'femur','tibia':'tibia','talus':'foot','calcn':'foot','toes':'foot','torso':'torso','humerus':'humerus','ulna':'fore','radius':'fore','hand':'fore'}.items() if b.startswith(k))
ss=o.ScaleSet()
for b in m.getBodySet():
    c=o.Scale();c.setSegmentName(b.getName());c.setScaleFactors(V([f[key(b.getName())]]*3));c.setApply(True);ss.cloneAndAppend(c)
m.scale(s,ss,True,75.0)
for i in range(m.getMuscles().getSize()):
    x=o.Millard2012EquilibriumMuscle.safeDownCast(m.getMuscles().get(i))
    if x:x.set_ignore_tendon_compliance(True);x.set_ignore_activation_dynamics(True)
s=m.initSystem();cs=m.getCoordinateSet()
P={j:jp(m,s,j) for j in('hip_r','hip_l')};mh=(P['hip_r']+P['hip_l'])/2
free=[c for c in cs if not c.isDependent(s) and not c.getDefaultLocked() and not any(k in c.getName() for k in('subtalar','mtp','pro_sup'))]
fn=[c.getName() for c in free];ms=[]    # body, local point, target path, weight
def add(body,loc,tar,wt):ms.append((m.getBodySet().get(body),V(loc),tar,wt))
def local(body,p):return nv(m.getGround().findStationLocationInAnotherFrame(s,V(p),m.getBodySet().get(body)))
for d in([0,0,.1],[0,0,-.1],[0,.12,0],[.12,0,0]):
    d=np.array(d);add('pelvis',local('pelvis',mh+d),pt(0,A.T@(hm+d)),1.);dd=np.array([-.02,.35,0])+d;add('torso',local('torso',mh+dd),pt(1,A.T@(hm+dd)),.6)
jl=m.getJointSet()
for q in'rl':
    h=hip[q];add('tibia_'+q,[0,0,0],pt(h+2,C[h+2]),1.);add('talus_'+q,[0,0,0],pt(h+3,C[h+3]),1.5);add('toes_'+q,[0,0,0],pt(h+4,C[h+4])+np.array([0,jp(m,s,'mtp_'+q)[1]-jp(m,s,'ankle_'+q)[1]-(C[h+4]-C[h+3])[1],0]),1.)
    if raj:add('ulna_'+q,[0,0,0],pt(h+6,C[h+6]),.6);add('hand_'+q,[0,0,0],pt(h+8,C[h+8]),.6)
def setq(x):
    for c,v in zip(free,x):c.setValue(s,float(v),False)
    m.assemble(s);m.realizePosition(s)
def res(x,k):
    setq(x);r=[wt*(nv(b.findStationLocationInGround(s,l))-t[k]) for b,l,t,wt in ms];return np.concatenate(r+[.004*np.array([v for v,z in zip(x,fn) if not z.startswith('pelvis_t')])])
X=np.zeros((N,len(free)));x=np.array([c.getDefaultValue() for c in free]);x[fn.index('pelvis_ty')]=.9
for k in range(N):
    for it in range(25 if k==0 else 8):
        r=res(x,k);Jm=np.array([(res(x+1e-5*np.eye(len(x))[i],k)-r)/1e-5 for i in range(len(x))]).T
        dx=np.linalg.lstsq(np.r_[Jm,1e-4*np.eye(len(x))],np.r_[-r,np.zeros(len(x))],rcond=None)[0];x=x+np.clip(dx,-.4,.4)
        if abs(dx).max()<1e-5:break
    X[k]=x
err=[]
for k in range(N):
    setq(X[k]);err.append([np.linalg.norm(nv(b.findStationLocationInGround(s,l))-t[k])*1000 for b,l,t,_ in ms])
err=np.array(err);print('fit mm mean',err.mean(0).round(0),'max',err.max().round(0))
F=np.fft.rfft(X,axis=0);fr=np.arange(F.shape[0]);F[fr>8]=0;W=2j*np.pi*fr[:,None]/T
Xs=np.fft.irfft(F,N,0);U=np.fft.irfft(F*W,N,0);Ud=np.fft.irfft(F*W*W,N,0)
for z in('pelvis_tilt','hip_flexion_r','hip_adduction_r','hip_rotation_r','knee_angle_r','ankle_angle_r','lumbar_extension')+(('arm_flex_r','elbow_flex_r') if raj else()):print('%-17s'%z,np.degrees(Xs[::6,fn.index(z)]).round(0))
m.printToXML('%s_scaled.osim'%name);np.savez(name+'_kin.npz',X=Xs,U=U,Ud=Ud,names=fn,err=err)
