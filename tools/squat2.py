import json,numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation as Ro
R=json.load(open('rig.json'));c0={k:np.array(v) for k,v in R['c0'].items()};rad=np.radians;N=120
rx=lambda a:Ro.from_euler('x',a).as_matrix();ry=lambda a:Ro.from_euler('y',a).as_matrix();rz=lambda a:Ro.from_euler('z',a).as_matrix()
p=np.arange(N)/N;AT=json.load(open('../emg/atlas.json'))['squat']
def meas(ch):
    a=np.array(AT['ang_'+ch]['mean']);e=(a[0]+a[-1])/2;a=a-np.linspace(a[0]-e,a[-1]-e,101)
    t=np.clip((p-.03)/.83,0,1);return rad(np.interp(t*100,range(101),a))
HIP,KNE,ANK=[meas(c) for c in('Hip','Knee','Ankle')];OFF=(HIP-(KNE-ANK))[0]
s_=(KNE-KNE.min())/np.ptp(KNE)
A=np.array([.135,c0['footL'][1],0.]);YAW=rad(16);fwd=np.array([np.sin(YAW),0,np.cos(YAW)])
l1=np.linalg.norm(c0['shankL']-c0['thighL']);l2=np.linalg.norm(c0['footL']-c0['shankL'])
def basis(u,h):h=h-(h@u)*u;h/=np.linalg.norm(h);return np.stack([h,u,np.cross(h,u)],1)
def pose(s,z,y,lean,tl):
    fr={};Rp=rx(lean)
    pel=np.array([0,y,z]);fr['pelvis']=(Rp,pel)
    H=pel+Rp@(c0['thighL']-c0['pelvis']);d=H-A;L=np.linalg.norm(d)
    if L>(l1+l2)*.9995:return None
    u=d/L;a=(l2**2-l1**2+L**2)/(2*L);h=np.sqrt(l2**2-a**2);pole=fwd-(fwd@u)*u;pole/=np.linalg.norm(pole);K=A+u*a+pole*h
    hinge=np.cross(pole,-u);hinge/=np.linalg.norm(hinge)
    if hinge[0]<0:hinge=-hinge
    X=np.array([1.,0,0]);S=lambda r,q:basis(q/np.linalg.norm(q),hinge)@basis(r/np.linalg.norm(r),X).T
    Rt=S(c0['shankL']-c0['thighL'],K-H);Rs=S(c0['footL']-c0['shankL'],A-K);Rf=ry(YAW)
    k=np.arccos(np.clip((K-H)@(A-K)/l1/l2,-1,1))
    fr['thighL']=(Rt,H);fr['shankL']=(Rs,K);fr['footL']=(Rf,A);fr['toeL']=(Rf,A+Rf@(c0['toeL']-c0['footL']))
    Rpat=Rt@rx(k*.62);fr['patL']=(Rpat,K+Rpat@np.array([0,0,-.010*min(k,1.)]))
    Rth=rx(tl);C=pel+Rp@(c0['thorax']-c0['pelvis']);fr['thorax']=(Rth,C)
    Hd=C+Rth@(c0['head']-c0['thorax']);fr['head']=(rx(rad(12)*s),Hd)
    # arms rise forward as the hips go back
    Rh=rx(-(rad(4)+rad(62)*s))@rz(rad(5)-rad(8)*s)@ry(-rad(5));Sh=C+Rth@(c0['humL']-c0['thorax']);fr['humL']=(Rh,Sh)
    Ru=Rh@rx(-(rad(11)+rad(1)*s));E=Sh+Rh@(c0['ulnaL']-c0['humL']);fr['ulnaL']=(Ru,E)
    fa=np.array(R['foreaxis']);fa/=np.linalg.norm(fa);Rr=Ru@Ro.from_rotvec(fa*rad(80)).as_matrix();r=E+Ru@(c0['radL']-c0['ulnaL']);fr['radL']=(Rr,r)
    W=r+Rr@(c0['handL']-c0['radL']);fr['handL']=(Rr,W)
    mid=lambda a,b:(a+b)/2
    com=.434*(mid(C,pel)+Rth@np.array([0,.08,.01]))+.081*(Hd+[0,.1,.02])+2*(.1*mid(H,K)+.0465*mid(K,A)+.0145*(A+fwd*.05)+.028*mid(Sh,E)+.022*mid(E,W))
    com=com/(.434+.081+2*(.1+.0465+.0145+.028+.022))
    return fr,com,k,H,K
from scipy.optimize import least_squares
# legs follow the measured knee, ankle and hip angles; the chest leans just enough to keep the weight over the foot
def frame(i,x0):
    s,kn,an,hp=s_[i],KNE[i],ANK[i],HIP[i]
    def ang(z,y):
        H=np.array([0,y,z])+(c0['thighL']-c0['pelvis']);L=min(np.linalg.norm(H-A),(l1+l2)*.9994);u=(H-A)/np.linalg.norm(H-A);a=(l2**2-l1**2+L**2)/(2*L);h=np.sqrt(l2**2-a**2);po=fwd-(fwd@u)*u;po/=np.linalg.norm(po);K=A+u*a+po*h
        return np.pi-np.arccos(np.clip((L*L-l1*l1-l2*l2)/(-2*l1*l2),-1,1)),np.arctan2((K-A)@fwd,(K-A)[1]),np.arctan2((K-H)@fwd,(H-K)[1])
    q=least_squares(lambda v:[ang(*v)[0]-kn,ang(*v)[1]-an],x0,bounds=([-.6,.3],[.3,1.0])).x;k,sh,th=ang(*q)
    lean=hp-OFF-th;g=lambda tl:pose(s,q[0],q[1],lean,tl)[1][2]-COM[i];a,b=g(rad(-20)),g(rad(75))
    tl=brentq(g,rad(-20),rad(75)) if a*b<0 else (rad(-20) if a>0 else rad(75))
    return q,pose(s,q[0],q[1],lean,tl),np.degrees([k,sh,th,lean,tl])
COM=.045+.021*(1-s_);FR=[];Q=[];q=np.array([0.,c0['pelvis'][1]-.01])
for i in range(N):q,f,a=frame(i,np.clip(q,[-.59,.31],[.29,.99]));FR.append(f);Q.append(a)
Q=np.array(Q);Z=np.array([f[0]['pelvis'][1][2] for f in FR])
print('max angle error deg: knee',abs(Q[:,0]-np.degrees(KNE)).max().round(2),'ankle',abs(Q[:,1]-np.degrees(ANK)).max().round(2))
for i in range(0,N,10):print(i,'knee shank thigh pelvis chest',Q[i].round(1),'pelvis y z',FR[i][0]['pelvis'][1].round(3))
M=np.diag([-1.,1,1]);out=[]
for n in R['bones']:
    q=[];c=[]
    for f in FR:
        if n.endswith('R') :a,b=f[0][n[:-1]+'L'];a=M@a@M;b=b*[-1,1,1]
        else:a,b=f[0][n]
        q.append(Ro.from_matrix(a).as_quat());c.append(b)
    q=np.array(q)
    for i in range(1,N):
        if q[i]@q[i-1]<0:q[i]*=-1
    out.append(np.c_[q,c].round(5).tolist())
json.dump(dict(frames=out,depth=s_.round(3).tolist()),open('squat_f2.json','w'))
b=int(np.argmax(s_));fr,com,k,H,K=FR[b]
sh=np.degrees(np.arccos(((K-A)/np.linalg.norm(K-A))[1]));th=np.degrees(np.arcsin((H-K)[1]/l1))
print('bottom: knee',np.degrees(k).round(),'shank lean',sh.round(),'thigh above horizontal',th.round(1),'hip z',H[2].round(3),'knee z',K[2].round(3),'toe z',fr['toeL'][1][2].round(3));k0=FR[0];print('stand knee',np.degrees(k0[2]).round(1),'z range',Z.min().round(3),Z.max().round(3),'max z step mm',(abs(np.diff(Z)).max()*1e3).round(1),'com z',np.ptp([f[1][2] for f in FR]),'max frame step mm',max(abs(np.diff(np.array([[f[0][n][1] for n in f[0]] for f in FR]),axis=0)).max(),0)*1e3)
