import json,sys,numpy as np
AB,IR,PR=map(float,sys.argv[1:4]);DST=sys.argv[4]
from scipy.optimize import least_squares
R=json.load(open('rig.json'));G=json.load(open('gait.json'));c0={k:np.array(v) for k,v in R['c0'].items()};P={k:np.array(v) for k,v in R['pts'].items()}
N=60;p=np.arange(N)/N;tau=2*np.pi
def cyc(c):
    a=np.array(G[c]);a=a-np.linspace(0,1,101)*(a[-1]-a[0]);a=np.interp(p*100,np.arange(101),a)
    F=np.fft.rfft(a);F[14:]=0;return np.fft.irfft(F,N)
rad=np.radians
hipD=rad(cyc('HipAngles')-8);kneeD=rad(cyc('KneeAngles')-2);ankD=rad(cyc('AnkleAngles'));tilt=rad(cyc('PelvisAngles')-8)
def rx(a):c,s,o,i=np.cos(a),np.sin(a),0*a,0*a+1;return np.stack([i,o,o,o,c,-s,o,s,c],-1).reshape(a.shape+(3,3))
def ry(a):c,s,o,i=np.cos(a),np.sin(a),0*a,0*a+1;return np.stack([c,o,s,o,i,o,-s,o,c],-1).reshape(a.shape+(3,3))
def rz(a):c,s,o,i=np.cos(a),np.sin(a),0*a,0*a+1;return np.stack([c,-s,o,s,c,o,o,o,i],-1).reshape(a.shape+(3,3))
# pelvis (typical adult ranges, not in the spreadsheet): sway 2 cm, list 4 deg, turn 5 deg
swx=.019*np.cos(tau*(p-.30));lis=rad(3.5)*np.cos(tau*(p-.12));yaw=rad(-5)*np.cos(tau*(p-.02))
Rp=ry(yaw)@rz(lis)@rx(tilt)
def unpack(x):
    q=x[:7*N].reshape(7,N);y=np.tile(x[7*N:7*N+N//2],2);z=np.tile(x[7*N+N//2:8*N],2);return q,y,z,x[-1]
ap=lambda M,v:np.einsum('nij,j->ni',M,v)
def fk(q,y,z,v):
    hf,ha,hy,k,a,inv,t=q
    pel=np.stack([swx,c0['pelvis'][1]+y,z+v*p],-1)
    Rt=Rp@ry(hy)@rz(ha)@rx(-hf);Rs=Rt@rx(k);Rf=Rs@rx(-a)@rz(inv);Ro=Rf@rx(-t)
    H=pel+ap(Rp,c0['thighL']-c0['pelvis']);K=H+ap(Rt,c0['shankL']-c0['thighL']);A=K+ap(Rs,c0['footL']-c0['shankL']);T=A+ap(Rf,c0['toeL']-c0['footL'])
    pt={n:(A+ap(Rf,P[n]-c0['footL'])) for n in('heel','ball1','ball5')};pt['tip']=T+ap(Ro,P['tip']-c0['toeL'])
    return dict(pel=pel,H=H,K=K,A=A,T=T,Rt=Rt,Rs=Rs,Rf=Rf,Ro=Ro,pt=pt)
def win(a,b,s=.035):return 1/(1+np.exp(-(p-a)/s*3))*1/(1+np.exp((p-b)/s*3))
WN=dict(heel=np.where(p<.30,1.,0)+np.where((p>=.30)&(p<.36),.3,0),ball1=np.where((p>.08)&(p<.53),1.,0),ball5=np.where((p>.07)&(p<.48),1.,0),tip=np.where((p>.12)&(p<.61),1.,0))
def d2(a):return np.roll(a,-1)-2*a+np.roll(a,1)
def res(x):
    q,y,z,v=unpack(x);hf,ha,hy,k,a,inv,t=q;F=fk(q,y,z,v);r=[]
    r+=[(hf-hipD)/rad(4),(k-kneeD)/rad(4),(a-ankD)/rad(4),(ha+rad(3)+lis*.9)/rad(5),(hy+yaw*.8)/rad(5),inv/rad(4),t/rad(14)]
    r+=[np.minimum(k-rad(1),0)/rad(.5)]
    for n,w in WN.items():
        c=F['pt'][n];h=c[:,1]-P[n][1]
        r+=[w*h/.0012,np.minimum(h,0)/.0012,np.minimum(h-.012,0)*((p>.68)&(p<.94))/.004]
        m=(w[:,None]*c).sum(0)/w.sum();r+=[w*(c[:,0]-m[0])/.0015,w*(c[:,2]-m[2])/.0015]
    r+=[(F['pt']['heel'][:,0]-.055)/.006,z/.02]
    for u,s in((hf,1),(k,1.2),(a,1.2),(ha,.5),(hy,.5),(inv,.6),(t,2.)):r.append(d2(u)/rad(s))
    r+=[d2(y)/.0012,d2(z)/.0012]
    return np.concatenate(r)
x0=np.concatenate([hipD,0*p-rad(3),0*p,kneeD,ankD,0*p,0*p,np.zeros(N//2)-.02,np.zeros(N//2),[1.25]])
s=least_squares(res,x0,method='trf',x_scale='jac',max_nfev=40);q,y,z,v=unpack(s.x);F=fk(q,y,z,v)
print('cost',s.cost,'nfev',s.nfev,'stride m',v,'pelvis dy mm',np.ptp(y)*1e3,'mean y',y.mean())
for n,a,b in(('hip',q[0],hipD),('knee',q[3],kneeD),('ankle',q[4],ankD)):print(n,'rms dev deg',np.degrees(np.sqrt(((a-b)**2).mean())).round(1),np.degrees(a[::5]).round(0))
print('toe',np.degrees(q[6][::5]).round(0),'abd',np.degrees(q[1][::5]).round(0),'yaw',np.degrees(q[2][::5]).round(0))
for n,w in WN.items():
    c=F['pt'][n][w==1];print(n,'height mm',((c[:,1]-P[n][1])*1e3).round(1)[[0,len(c)//2,-1]],'slip mm',(np.ptp(c[:,[0,2]],axis=0)*1e3).round(1),'min h',((F['pt'][n][:,1]-P[n][1])*1e3).min().round(1))
# ---- whole body, baked to 120 frames
from scipy.spatial.transform import Rotation as Ro
M=np.diag([-1.,1,1]);mir=lambda A:M@A@M;half=N//2
sh=lambda a:np.roll(a,-half,0)
FR={}
def put(n,Rm,c):FR[n]=(Rm,c)
pel=F['pel'].copy();put('pelvis',Rp,pel)
L={'thigh':('Rt','H'),'shank':('Rs','K'),'foot':('Rf','A'),'toe':('Ro','T')}
for n,(a,b) in L.items():
    put(n+'L',F[a],F[b]);c=sh(F[b]).copy();c[:,2]+=np.where(p>=.5,v,0)-v/2;c[:,0]*=-1;put(n+'R',mir(sh(F[a])),c)
Rpat=F['Rt']@rx(q[3]*.62);Kp=F['K']+np.einsum('nij,nj->ni',Rpat,np.c_[0*p,0*p,-.010*np.clip(q[3]/1.,0,1)]);put('patL',Rpat,Kp);put('patR',mir(sh(Rpat)),np.c_[-sh(Kp)[:,0],sh(Kp)[:,1],sh(Kp)[:,2]+np.where(p>=.5,v,0)-v/2])
ty=-yaw*.9;Rth=ry(ty)@rz(-lis*.35)@rx(rad(3)+0*p+rad(1)*np.cos(2*tau*(p-.05)))
Cth=pel+ap(Rp,c0['thorax']-c0['pelvis']);put('thorax',Rth,Cth)
Rh=ry(yaw*0)@rz(lis*0)@rx(rad(-1)-rad(.8)*np.cos(2*tau*(p-.05)));put('head',Rh,Cth+ap(Rth,c0['head']-c0['thorax']))
fa=np.array(R['foreaxis']);fa/=np.linalg.norm(fa)
def axis(a,t):return Ro.from_rotvec(a[None]*t[:,None]).as_matrix()
sw=rad(-6)-rad(17)*np.cos(tau*(p-.03)) # left arm back at left heel strike
ab=rad(AB)+0*p
Rhum=Rth@rx(-sw)@rz(ab)@ry(-rad(IR)+0*p);S_=Cth+ap(Rth,c0['humL']-c0['thorax'])
fl=rad(17)-rad(8)*np.cos(tau*(p-.08));Rul=Rhum@rx(-fl);E_=S_+ap(Rhum,c0['ulnaL']-c0['humL'])
Rr=Rul@axis(fa,rad(PR)+0*p) ;rh=E_+ap(Rul,c0['radL']-c0['ulnaL'])
Rha=Rr@rx(rad(2)-rad(5)*np.sin(tau*(p-.05)));W_=rh+ap(Rr,c0['handL']-c0['radL'])
for n,a,b in(('hum',Rhum,S_),('ulna',Rul,E_),('rad',Rr,rh),('hand',Rha,W_)):
    put(n+'L',a,b);c=sh(b).copy();c[:,2]+=np.where(p>=.5,v,0)-v/2;c[:,0]*=-1;put(n+'R',mir(sh(a)),c)
print('ankle x mid stance',F['A'][12,0]);print('hand axis check: distal ulna->thumb side',W_[0],E_[0],S_[0])
out=[]
for n in R['bones']:
    A,c=FR[n];c=c-np.stack([0*p,0*p,v*p],-1)
    qq=Ro.from_matrix(A).as_quat()
    for i in range(1,N):
        if qq[i]@qq[i-1]<0:qq[i]*=-1
    # finer sampling by periodic Fourier interpolation
    def up(a):
        f=np.fft.rfft(a,axis=0);f2=np.zeros((61,a.shape[1]),complex);f2[:min(31,len(f))]=f[:31];f2[30]*=.5;return np.fft.irfft(f2,120,axis=0)*2
    Q=up(qq);Q/=np.linalg.norm(Q,axis=1,keepdims=True);out.append(np.c_[Q,up(c)].round(5).tolist())
json.dump(dict(bones=R['bones'],c0=[R['c0'][n] for n in R['bones']],frames=out,stride=round(float(v),4),emg={k:cyc(k).round(4).tolist() for k in('GASnorm','RFnorm','VLnorm','BFnorm','STnorm','TAnorm','ERSnorm')},n=G['n']),open(DST,'w'),separators=(',',':'))
