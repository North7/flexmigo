# Arms for movements where the bar rides on the body and the hands only hold it there (back squat, good morning, front squat): python v25/rackfix.py <walker> move style [frame]
# 2026-12-30: the arms of these three looked twisted. Measured: the upper arm was turned 135-153 degrees about its own length (a shoulder allows about 90), in the front squat it pointed across the body.
# Here the arm is solved once, in the frame of the chest, with joint limits: every way of holding the bar (grip width, how the hand is rolled round the bar, thumbs in or out) and every place for the elbow is tried,
# and the one kept is inside the limits of shoulder, elbow, forearm and wrist and closest to how the lift is coached. Legs and trunk stay as they are; the arms then ride on the chest through the whole movement.
import sys,json,os,io,contextlib;sys.path[:0]=['v21','v14','v11','.']
with contextlib.redirect_stdout(io.StringIO()):from up21 import *
RDW=sys.argv[1].rstrip('/')+'/';MOVE=sys.argv[2];STYLE=sys.argv[3];K0=int(sys.argv[4]) if len(sys.argv)>4 else 0
d=json.load(open(RDW+MOVE+'.json'));F=np.array(d['frames']);BAR=np.array(d['bar']);NF=F.shape[1];NB=F.shape[0]
r0=un(C['ulnaL']-C['humL']);f0=un(C['handL']-C['ulnaL'])
def tw(R,ax):q=Ro.from_matrix(R).as_quat();a=2*np.arctan2(q[:3]@ax,q[3]);return np.degrees((a+np.pi)%(2*np.pi)-np.pi)
def body(k):
    b=B()
    for i,n in enumerate(BN[:NB]):b.f[n]=(Ro.from_quat(F[i,k,:4]).as_matrix(),F[i,k,4:].copy())
    b.log={'L':{},'R':{}};return b
def ang(b):   # the same angles as v25/armang.py
    T=b.f['thorax'][0];H=T.T@b.f['humL'][0];dd=H@r0;ax=np.cross(r0,dd);n=np.linalg.norm(ax);S=Ro.from_rotvec(ax/n*np.arctan2(n,r0@dd)).as_matrix() if n>1e-8 else IN
    l=b.log['L'];return dict(lift=np.degrees(np.arccos(np.clip(dd@r0,-1,1))),toward=np.degrees(np.arctan2(dd[2],dd[0])),turn=tw(S.T@H,r0),elbow=l['elbow'],forearm=l['pron'],bend=l['wflex'],side=l['wdev'],twist=l['wtw'],gap=l['gap'])
pen=lambda x,lo,hi,sc:(max(0.,lo-x,x-hi)/sc)**2
ST=dict(   # grip half-widths to try, where the elbow should point from the shoulder (chest frame: x out, y up, z forward), blade forward / up, wrist bend aimed at, what weighs how much
 back=dict(gx=(.30,.33,.36,.40,.44),p0=un(V3(.72,-.68,-.12)),prot=-12,elev=4,bend0=15,wb=1.,wp=3.,turn=(float(os.environ.get('TURN','-114')),40)),   # elbows out and down under the bar, blades pulled back; the shoulder's outward turn is allowed 108 here, because the blade tips back with it, which this skeleton does not do
 front=dict(gx=(.21,.24,.27,.30),p0=un(V3(*[float(x) for x in os.environ.get('P0','-.30,.0,.95').split(',')])),prot=20,elev=10,bend0=80,wb=.2,wp=float(os.environ.get('WP','4')),elb=152,ext=float(os.environ.get('EXT','90')),sd=32,turn=(-100,40)))[STYLE]   # 2026-12-30, after Booca All Sports' weightlifting front squat (gw_frontknie: upper arm lifted 98-113, across 131, turned out 75-85, elbow 148-151, wrist bent back 88): elbows forward at shoulder height, a little inward   # front rack with the bar in the whole hand: at the end of what elbow (152) and wrist (88 back) allow, as it is for real lifters; elbows forward and half way down
# front rack: the bar lies on the fingers, not in the palm (a full grip there needs the elbow bent 151 and the wrist bent back 84 degrees on this body): the point of the hand that meets the bar is 6 cm further out along the fingers
GF=GRIP+V3(0,-float(os.environ.get('FING','.055')),-float(os.environ.get('FINB','.040'))) if STYLE=='front' and os.environ.get('FING') else None   # (tried: bar on the fingers instead of in the palm. It did not help on this body, so it is off unless asked for)   # ...and 4 cm toward the back of the hand: the fingers are bent back about 30 degrees at the knuckles by the bar's weight
b0=body(K0);T,cth=b0.f['thorax'];bar=V3(0,*BAR[K0]);Xw=T@V3(1,0,0)
SHIFT=V3(0,float(os.environ.get('BARDY',0)),float(os.environ.get('BARDZ',0)));bar=bar+T@SHIFT   # the bar may be moved against the chest (up onto the trapezius, say); the bar's path in the file moves with it
print('   bar against the chest (resting body, m): y %.3f z %.3f'%tuple((T.T@(bar-cth)+C['thorax'])[1:]))
def hand(rho,sg,psi):   # palm faces n, fingers run along f, both square to the bar; then the hand is turned by psi in its own palm, so the bar lies a little askew across it (as it does when the forearm comes up to the bar at a slant)
    n=T@V3(0,np.cos(rho),np.sin(rho));f=T@(rx(sg*np.pi/2)@V3(0,np.cos(rho),np.sin(rho)));return Ro.from_rotvec(n*psi).as_matrix()@frame(f,n)
def solve(gx,rho,sg,phi,psi=0.,b=None):
    b=b or body(K0);Rh=hand(rho,sg,psi)
    G=bar+Xw*gx;Sh=b.shoulder('L',40,ST['prot'],ST['elev']);u=un(G-Sh);e1=un(np.cross(u,T@V3(0,0,1.)));e2=np.cross(u,e1);po=np.cos(phi)*e1+np.sin(phi)*e2
    try:b.reach('L',G-Rh@GF if GF is not None else G,po,hand=Rh,palm=GF is not None,prot=ST['prot'],elev=ST['elev'])
    except Exception:return None
    a=ang(b);E=b.f['ulnaL'][1];W=b.f['handL'][1];el=T.T@(E-cth);ed=un(T.T@(E-b.f['humL'][1]));hl=T.T@(W-cth);a.update(ex=el[0]+C['thorax'][0],ey=el[1]+C['thorax'][1],ez=el[2]+C['thorax'][2])
    c=5*pen(a['turn'],ST['turn'][0],ST['turn'][1],8)+5*pen(a['elbow'],5,ST.get('elb',146),4)+6*(a['twist']/6)**2+4*pen(a['bend'],-55,ST.get('ext',70),8)+4*pen(a['side'],-20,ST.get('sd',28),6)+.4*(a['side']/20)**2+ST['wb']*((a['bend']-ST['bend0'])/22)**2+ST['wp']*(1-ed@ST['p0'])+50*(a['gap']/2)**2
    c+=4*pen(a['forearm'],0,165,6)
    if STYLE=='back':c+=6*pen(a['ez'],-1,float(T.T@(bar-cth)@V3(0,0,1))+C['thorax'][2]+.02,.02)+6*pen(a['ex'],.20,9,.02)+20*pen(a['ey'],0,C['humL'][1]-.04,.02)      # the elbow stays behind the bar, clear of the ribs and below the shoulder
    else:c+=6*pen(a['ex'],float(os.environ.get('EXMIN','.05')),9,.02)+20*pen(a['ey'],0,C['humL'][1]+.10,.02)+10*pen(a['ez'],.10,9,.03)   # elbow in front of the chest, not above the shoulder
    c+=1.2*(np.degrees(psi)/20)**2;a['psi']=np.degrees(psi);return c,a,b,(gx,rho,sg,phi,psi)
best=None;ALL=[];import itertools
for gx,sg in itertools.product(ST['gx'],(1,-1)):
    for rho in np.radians(np.arange(0,360,15)):
        for phi,psi in itertools.product(np.radians(np.arange(0,360,20)),np.radians((-24,-12,0,12,24))):
            r=solve(gx,rho,sg,phi,psi)
            if r and(best is None or r[0]<best[0]):best=r
            if r and os.environ.get('DEBUG'):ALL.append(r)
if ALL:
    for lo,hi in((0,25),(25,45),(45,70),(70,120)):
        L=[r for r in ALL if lo<=r[1]['lift']<hi]
        if L:c,a,_,(gx,rho,sg,phi,psi)=min(L,key=lambda r:r[0]);print('   lift %d-%d: cost %.1f | grip %.0f rolled %.0f sg %d | lifted %.0f toward %.0f turned %.0f | elbow %.0f forearm %.0f | wrist bend %.0f side %.0f twist %.0f | elbow x %.2f y %.2f z %.2f'%(lo,hi,c,gx*200,np.degrees(rho)%360,sg,a['lift'],a['toward'],a['turn'],a['elbow'],a['forearm'],a['bend'],a['side'],a['twist'],a['ex'],a['ey'],a['ez']))
if ALL and os.environ.get('PROBE'):
    L=[r for r in ALL if r[1]['lift']>70 and r[1]['ex']>.12]
    for c,a,_,(gx,rho,sg,phi,psi) in sorted(L,key=lambda r:r[0])[:4]:print('   probe: cost %.1f | grip %.0f rolled %.0f sg %d askew %.0f | lifted %.0f toward %.0f turned %.0f | elbow %.0f forearm %.0f | wrist bend %.0f side %.0f twist %.0f | elbow x %.2f y %.2f z %.2f'%(c,gx*200,np.degrees(rho)%360,sg,np.degrees(psi),a['lift'],a['toward'],a['turn'],a['elbow'],a['forearm'],a['bend'],a['side'],a['twist'],a['ex'],a['ey'],a['ez']))
    L=[r for r in ALL if r[1]['lift']>55 and r[1]['ex']>.12 and r[1]['bend']>40]
    for c,a,_,(gx,rho,sg,phi,psi) in sorted(L,key=lambda r:r[0])[:4]:print('   probe2: cost %.1f | grip %.0f rolled %.0f sg %d askew %.0f | lifted %.0f toward %.0f turned %.0f | elbow %.0f forearm %.0f | wrist bend %.0f side %.0f twist %.0f | elbow x %.2f y %.2f z %.2f'%(c,gx*200,np.degrees(rho)%360,sg,np.degrees(psi),a['lift'],a['toward'],a['turn'],a['elbow'],a['forearm'],a['bend'],a['side'],a['twist'],a['ex'],a['ey'],a['ez']))
if ALL and STYLE=='front':
    for lo,hi in((30,60),(60,85),(85,110),(110,140)):
        L=[r for r in ALL if lo<=r[1]['toward']<hi and 45<=r[1]['lift']<=100]
        if L:c,a,_,(gx,rho,sg,phi,psi)=min(L,key=lambda r:r[0]);print('   toward %d-%d: cost %.1f | grip %.0f rolled %.0f sg %d askew %.0f | lifted %.0f toward %.0f turned %.0f | elbow %.0f forearm %.0f | wrist bend %.0f side %.0f twist %.0f | elbow x %.2f y %.2f z %.2f'%(lo,hi,c,gx*200,np.degrees(rho)%360,sg,np.degrees(psi),a['lift'],a['toward'],a['turn'],a['elbow'],a['forearm'],a['bend'],a['side'],a['twist'],a['ex'],a['ey'],a['ez']))
c,a,b,(gx,rho,sg,phi,psi)=best
for it in range(3):   # finer round the best
    st=np.radians((8,4,2)[it])
    for dr,dp,ds in itertools.product((-st,0,st),(-st,0,st),(-st,0,st)):
        r=solve(gx,rho+dr,sg,phi+dp,psi+ds)
        if r and r[0]<best[0]:best=r
    c,a,b,(gx,rho,sg,phi,psi)=best
print('%s (%s): cost %.2f | grip %.0f cm wide, hand rolled %.0f, thumbs %s | upper arm lifted %.0f toward %.0f, turned %.0f | elbow %.0f | forearm %.0f | wrist bent back %.0f (minus = curled forward) side %.0f twist %.0f | elbow at x %.2f y %.2f z %.2f | bar askew in the palm %.0f | grip misses by %.1f mm'%(MOVE,STYLE,c,gx*200,np.degrees(rho)%360,'in' if sg>0 else 'out',a['lift'],a['toward'],a['turn'],a['elbow'],a['forearm'],a['bend'],a['side'],a['twist'],a['ex'],a['ey'],a['ez'],a['psi'],a['gap']))
# both arms, then carried on the chest through every frame
b=body(K0);Rh=hand(rho,sg,psi);G=bar+Xw*gx;Sh=b.shoulder('L',40,ST['prot'],ST['elev']);u=un(G-Sh);e1=un(np.cross(u,T@V3(0,0,1.)));e2=np.cross(u,e1)
b.both(G-Rh@GF if GF is not None else G,np.cos(phi)*e1+np.sin(phi)*e2,hand=Rh,palm=GF is not None,prot=ST['prot'],elev=ST['elev'])
ARM=[n+S for S in'LR' for n in('clav','scap','hum','ulna','rad','hand')];loc={n:(T.T@b.f[n][0],T.T@(b.f[n][1]-cth)) for n in ARM};FR=[];dev=0
for k in range(NF):
    bk=body(k);Tk,ck=bk.f['thorax'];BAR[k]=(V3(0,*BAR[k])+Tk@SHIFT)[1:];dev=max(dev,np.linalg.norm((Tk.T@(V3(0,*BAR[k])-ck))-(T.T@(bar-cth))))
    for n in ARM:bk.f[n]=(Tk@loc[n][0],ck+Tk@loc[n][1])
    FR.append(bk.f)
print('   the bar moves %.1f mm against the chest over the movement'%(dev*1e3))
out=dict(d);out['frames']=pack(FR);os.makedirs('v25/mov',exist_ok=True);json.dump(dict(frames=out['frames'],bar=np.round(BAR,4).tolist(),grip=dict(gx=gx,rho=float(rho),sg=sg,phi=float(phi),psi=float(psi),axis=(Rh.T@Xw).round(4).tolist())),open('v25/mov/%s.json'%MOVE,'w'),separators=(',',':'));print('   wrote v25/mov/%s.json'%MOVE,len(out['frames']),'bones')
