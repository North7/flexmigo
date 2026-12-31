# what each movement carries and what it rests on: weights in kg for a 75 kg person, places in resting-body metres
import numpy as np
from scipy.optimize import nnls
import mech as m
S2=np.sqrt(.5);U=(0,1,0);ANY=None;g=9.81
def both(b,p,*a,**k):return[(b+s,(p[0]*x,)+tuple(p[1:]),*a,k) for s,x in(('L',1),('R',-1))]
def one(b,p,*a,**k):return[(b,p,*a,k)]
def pair(b,p,*a,**k):return[(b,(p[0]*x,)+tuple(p[1:]),*a,k) for x in(1,-1)]
# contact = bone, place, direction it can push the body (None: a grip, any direction), friction, cost
HEEL=both('foot',(.071,0,-.04),U,.6);BALL=both('foot',(.072,0,.10),U,.6)+both('foot',(.112,0,.09),U,.6);TIP=both('toe',(.09,.004,.165),U,.6);FEET=HEEL+BALL+[(*q[:-1],dict(w=2)) for q in TIP];TOES=both('toe',(.09,.004,.15),U,.7)
soft=lambda c,w:[(*q[:-1],dict(q[-1],w=w)) for q in c]
GRIP=both('hand',(.26,.812,.055),ANY,0)+both('hand',(.26,.812,.105),ANY,0);PALM=both('hand',(.26,.835,.035),U,.6)+both('hand',(.26,.775,.035),U,.6)
BACK=lambda n:pair('thorax',(.08,1.36,-.10),n,.4)+pair('thorax',(.07,1.18,-.09),n,.4)
SEAT=lambda n:pair('pelvis',(.07,.83,-.085),n,.5)+pair('pelvis',(.07,.93,-.10),n,.5)
SIT=lambda n:pair('pelvis',(.065,.815,-.05),n,.6)+soft(both('thigh',(.08,.70,-.065),n,.5),2)
HEAD=one('head',(0,1.62,-.10),U,.3);BENCH=BACK(U)+SEAT(U)+HEAD+soft(FEET,3)
HANG=dict(on=GRIP,hook=1);n45=(0,S2,S2)
def V(*a):a=np.array(a,float);return a/np.linalg.norm(a)
lean=(0,np.sin(.42),np.cos(.42))
# kg = weight in the hands (all of it), at = pulley the cable runs to
PADSEAT=pair('pelvis',(.065,.815,-.05),U,.6)+both('thigh',(.08,.70,-.065),U,.02)+both('foot',(.071,0,.03),U,.02)
PLATE=both('foot',(.071,0,-.04),V(0,S2,-S2),.6)+both('foot',(.088,0,.10),V(0,S2,-S2),.6)
LAP=both('ulna',(.246,.93,.03),U,.5)+both('ulna',(.222,1.05,.0),U,.5)
SPEC=dict(
 squat=dict(on=FEET),lunge=dict(on=FEET),calf=dict(on=BALL),
 bsquat=dict(on=FEET,back=60),rdl=dict(bar=1,on=FEET,kg=60),thrust=dict(on=FEET+pair('thorax',(.08,1.30,-.105),U,.5),hip=80),
 press=dict(on=BACK(V(0,.55,.83))+SEAT(V(0,.75,.66)),sled=130),
 legext=dict(on=SIT(U)+BACK(V(0,.25,.97))+GRIP,ankle=(-1,80)),legcurl=dict(on=both('thigh',(.08,.62,.095),U,.5)+pair('pelvis',(.07,.95,.11),U,.5)+pair('thorax',(.08,1.25,.12),U,.5)+soft(GRIP,2),ankle=(1,26)),
 hipabd=dict(on=PADSEAT+BACK(V(0,.25,.97)),knee=(-1,40)),hipadd=dict(on=PADSEAT+BACK(V(0,.25,.97)),knee=(1,45)),
 bench=dict(bar=1,on=BENCH,kg=60,push=1),fly=dict(on=BENCH,kg=20),dbbench=dict(on=BENCH,kg=44,push=1),incline=dict(bar=1,on=BACK(V(0,.45,.89))+SIT(U)+soft(FEET,3),kg=46,push=1),
 pushup=dict(on=PALM+TOES),dip=dict(on=both('hand',(.26,.812,.055),U,.5)+both('hand',(.26,.812,.105),U,.5),push=1,wide=1),
 pullup=HANG,chinup=HANG,legraise=HANG,invrow=dict(on=GRIP+HEEL,hook=1),
 pulldown=dict(bar=1,on=SIT(U)+both('thigh',(.08,.60,.09),(0,-1,0),.4)+soft(FEET,2),kg=48,at=(0,2.6,.10)),row=dict(bar=1,on=SIT(U)+PLATE,kg=48,at=(0,.62,.94)),
 bentrow=dict(bar=1,on=FEET,kg=45),shrug=dict(on=FEET,kg=50),dbrow=dict(on=one('handR',(-.26,.835,.035),U,.6)+one('shankR',(-.075,.44,.035),U,.6)+one('shankR',(-.075,.20,.03),U,.6)+HEEL[:1]+BALL[::2],kgL=22),
 ohp=dict(bar=1,on=FEET,kg=38,push=1),latraise=dict(on=FEET,kg=14),frontraise=dict(on=FEET,kg=14),revfly=dict(on=FEET,kg=10),curl=dict(on=FEET,kg=22),hammer=dict(on=FEET,kg=22),
 # forearms: sitting, the forearm lies on the thigh, so the thigh carries the arm and only the wrist works
 wristcurl=dict(on=SIT(U)+FEET+LAP,kg=16),revwrist=dict(on=SIT(U)+FEET+LAP,kg=10),forearmrot=dict(on=SIT(U)+FEET+LAP,kg=8,off=.107),
 # eight more: bar on the front of the shoulders; rear instep on a bench; bar from the floor; a swung bell (its inertia counts); two high pulleys, one per hand; a far pulley, straight arms; dumbbells overhead; a short bar over a flat bench
 frontsquat=dict(on=FEET,front=50),splitsquat=dict(on=HEEL[:1]+BALL[::2]+one('footR',(-.08,.07,.05),U,.5)+one('toeR',(-.09,.03,.15),U,.5),kg=30),deadlift=dict(bar=1,on=FEET,kg=60),kbswing=dict(on=FEET,kg=16),
 cablefly=dict(on=FEET,kg=20,at=(.985,2.085,-.16),mirror=1),sapulldown=dict(bar=1,on=FEET,kg=22,at=(0,2.085,.775)),dbpress=dict(on=FEET,kg=28,push=1),skull=dict(bar=1,on=BENCH,kg=16),
 # second batch of 2026-12-30: a bell at the chest; a bar from the floor, feet wide; hips up off the floor; a bar on the back, hinging; dumbbells on the incline bench; a narrow grip on the flat bench; a light bar pulled up the body; a light bar curled
 goblet=dict(on=FEET,kg=16),sumo=dict(bar=1,on=FEET,kg=60),bridge=dict(on=BACK(U)+HEAD+HEEL+BALL),goodmorning=dict(on=FEET,back=40),
 incdb=dict(on=BACK(V(0,.45,.89))+SIT(U)+soft(FEET,3),kg=36,push=1),cgbench=dict(bar=1,on=BENCH,kg=50,push=1),uprow=dict(bar=1,on=FEET,kg=30),bbcurl=dict(bar=1,on=FEET,kg=30),
 pushdown=dict(bar=1,on=FEET,kg=24,at=(0,2.6,.30)),ohext=dict(on=FEET,kg=16),facepull=dict(on=FEET,kg=12,at=(0,1.66,1.16)),pallof=dict(bar=1,on=FEET,kg=10,at=(.93,1.19,.34)),
 crunch=dict(lift=1,on=BACK(U)+SEAT(U)+HEEL+BALL),situp=dict(lift=1,on=BACK(U)+SEAT(U)+HEEL+BALL,pin=both('foot',(.08,.07,.03),(0,-1,0),.6)),
 plank=dict(on=both('ulna',(.215,1.105,-.03),U,.6)+soft(PALM,2)+TOES),sideplank=dict(on=one('ulnaL',(.215,1.105,-.03),U,.6)+one('handL',(.26,.835,.035),U,.6)+one('footL',(.12,.03,.05),U,.6)+one('footL',(.105,.05,-.03),U,.6)),
 twist=dict(on=pair('pelvis',(.065,.815,-.05),U,.6)+pair('pelvis',(.06,.86,-.095),U,.6)+HEEL),
 abwheel=dict(on=both('hand',(.26,.812,.0805),U,.02)+both('shank',(.075,.44,.035),U,.7)+both('shank',(.075,.20,.03),U,.7)),
 birddog=dict(on=PALM+both('shank',(.075,.44,.035),U,.6)+both('shank',(.075,.20,.03),U,.6),lift=1),deadbug=dict(lift=1,on=BACK(U)+SEAT(U)+HEAD),
 backext=dict(on=both('thigh',(.075,.80,.10),(0,S2,-S2),.5)+both('foot',(.075,.10,-.05),(0,-S2,S2),.5)+soft(BALL,1)),climber=dict(on=PALM+TOES,lift=1),
 # yoga (2026-12-31): held poses, nothing carried. Tree: the left foot leaves the floor. Cobra: lying on the front of the hips and thighs; the hands may press only lightly, the back does the lifting
 chair=dict(on=FEET),tree=dict(on=FEET,lift=1),warrior2=dict(on=FEET),warrior1=dict(on=FEET),downdog=dict(on=PALM+FEET),
 cobra=dict(on=pair('pelvis',(.07,.95,.11),U,.5)+both('thigh',(.08,.62,.095),U,.5)+both('shank',(.075,.30,.045),U,.5)+soft(PALM,4)))
FNAME=('flexor digitorum profundus','flexor digitorum superficialis')
def setup(name,Q,T):
    s=SPEC[name];f=Q.shape[1];R=m.Ro
    pos=lambda b,p:R.from_quat(Q[m.ix[b],:,:4]).apply(np.array(p)-m.C[m.ix[b]])+Q[m.ix[b],:,4:7]
    def acc(P):
        W=2j*np.pi*np.arange(f//2+1)/T;F=np.fft.rfft(P,axis=0);F[9:]=0;return np.fft.irfft(F*(W**2)[:,None],f,0)
    con=[]
    for b,p,n,mu,o in s['on']+s.get('pin',[]):con.append((b,pos(b,p),n,mu,o.get('w',1.)))
    dn=np.array([0,-g,0.]);L=[];held=np.zeros((2,f))
    for i,h in enumerate('LR'):
        kg=s.get('kg'+h,s.get('kg',0)/2)
        if not kg:continue
        p=pos('hand'+h,((.26+s.get('off',0))*(1-2*i),.812,.0805))   # off: the weight sits beside the hand, on the thumb side
        if 'at' in s:v=np.array(s['at'])*((1-2*i if s.get('mirror') else 1),1,1)-p;F=kg*g*v/np.linalg.norm(v,axis=1)[:,None]
        else:F=kg*(dn-acc(p))
        L.append(('hand'+h,p,F));held[i]=np.linalg.norm(F,axis=1)
    if 'back' in s or 'hip' in s or 'front' in s:          # a bar lying on the body
        b,p=('thorax',(0,1.43,-.125)) if 'back' in s else('thorax',(0,1.432,.088)) if 'front' in s else('pelvis',(0,.87,.13));p=pos(b,p);L.append((b,p,s.get('back',s.get('front',s.get('hip')))*(dn-acc(p))))
    for h,x in(('L',1),('R',-1)):
        if 'sled' in s:L.append(('foot'+h,pos('foot'+h,(.08*x,0,.04)),np.tile(-np.array([0,S2,S2])*s['sled']/2*g,(f,1))))
        if 'ankle' in s:
            sg,Nm=s['ankle'];p=pos('foot'+h,(.071*x,.10,.0));k=pos('shank'+h,m.C[m.ix['shank'+h]]);d=p-k;l=np.linalg.norm(d,axis=1)[:,None];ax=R.from_quat(Q[m.ix['thigh'+h],:,:4]).apply([1,0,0]);v=np.cross(ax,d/l);L.append(('shank'+h,p,-sg*v*Nm/l))
        if 'knee' in s:
            sg,Nm=s['knee'];k=pos('shank'+h,m.C[m.ix['shank'+h]]);d=k-pos('thigh'+h,m.C[m.ix['thigh'+h]]);l=np.linalg.norm(d,axis=1)[:,None];v=np.cross(d/l,[0,1,0]);v*=np.sign(v[:,:1])*x;L.append(('thigh'+h,k,sg*v*Nm/l))
    low=min(p[:,1].min() for _,p,*_ in con);rec=[]
    dirs=np.array([[np.cos(a),np.sin(a)] for a in np.arange(8)*np.pi/4])
    def env(k,M,xs):
        ex=[(p[k],F[k],m.ix[b]) for b,p,F in L];w=sum(F for _,F,_ in xs+ex);c0=Q[0,k,4:7];q=sum(np.cross(p-c0,F) for p,F,_ in xs+ex);A=[];own=[]
        for j,(b,p,n,mu,cw) in enumerate(con):
            if s.get('lift') and n is not None and p[k,1]>low+.035:continue          # this hand or foot is in the air now
            if n is None:D=np.r_[np.eye(3),-np.eye(3)]
            else:
                n=np.array(n,float);u=np.cross(n,[1,0,0] if abs(n[0])<.8 else[0,0,1]);u/=np.linalg.norm(u);v=np.cross(n,u);D=n+mu*(dirs[:,:1]*u+dirs[:,1:]*v)
            for d in D:A.append(np.r_[d,np.cross(p[k]-c0,d)*3]*1.);own.append((j,d,cw))
        A=np.array(A).T;cw=np.array([o[2] for o in own]);z,_=nnls(np.r_[A*1e3,np.diag(cw)],np.r_[-np.r_[w,q*3]*1e3,np.zeros(len(cw))],maxiter=9000)
        res=A@z+np.r_[w,q*3];hs={};rec.append((k,np.abs(res[:3]).max(),np.abs(res[3:]).max()/3));o=[]
        for j in range(len(con)):
            F=sum((z[i]*own[i][1] for i in range(len(z)) if own[i][0]==j),np.zeros(3))
            if np.linalg.norm(F)>.5:
                o.append((con[j][1][k],F,m.ix[con[j][0]]))
                if s.get('hook') and con[j][0][:4]=='hand':hs.setdefault(con[j][0][4],[]).append(F)
        for h,F in hs.items():held['LR'.index(h),k]=np.linalg.norm(sum(F))
        rec[-1]+=({(con[j][0],j):round(float(np.linalg.norm(sum((z[i]*own[i][1] for i in range(len(z)) if own[i][0]==j),np.zeros(3))))) for j in range(len(con))},)
        free=[]
        if s.get('bar'):          # hands on one bar can also push it apart or together
            for i,h in enumerate('LR'):free+=[(L[i][1][k],np.array([x_,0,0]),m.ix['hand'+h],1.5) for x_ in(1.,-1.)]
        if 'sled' in s:           # the plate carries the foot sideways and along itself
            for q in[c for c in L if c[0][:4]=='foot']:free+=[(q[1][k],np.array(d_),m.ix[q[0]],1.) for d_ in((1.,0,0),(-1.,0,0),(0,S2,-S2),(0,-S2,S2))]
        gen=free+[(con[a][1][k],d,m.ix[con[a][0]],cw_) for a,d,cw_ in own]
        return ex,gen,c0
    grip=np.array([[r['name'] in FNAME,r['side']=='R'] for r in m.ST])
    def amins(k):          # fingers have to hold on: share of a 480 N grip; a bar that lies on the palm needs a fifth of that
        h=np.clip(held[:,k]/480*(.2 if s.get('push') else 1),.01,.9);return np.where(grip[:,0],h[grip[:,1].astype(int)],.01)
    return env,amins,rec
