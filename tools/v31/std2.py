# Second lot (2026-12-31): the movements with smaller faults, set again by the same rules as v31/std.py.   python v31/std2.py [name ...] -> v31/mov/<name>.json
import sys,os,json;sys.path[:0]=['v31','v22','v21','v14','v11','.']
from std import *
from std import _squat,_leans,_balance,_pull
from up import lying,FLAT,line
def keepstraight(b,grip,pole,want=STR-.002,axis=V3(0,1,0),n=7,**k):   # both hands on a bar at grip; the bar is moved along axis until the arms are straight; gives the grip back
    g=grip.copy()
    for _ in range(n):
        b.both(g,pole,**k);e=want-b.log['L']['reach'];Sh=b.f['humL'][1];d=un(g-Sh);c=d@axis
        if abs(e)<3e-4:break
        g=g+axis*e*(LA+LF)/(c if abs(c)>.2 else .2)*.9
    return g
# ---------------- bench family: forearms plumb, wrists over the elbows, arms straight at the top over the shoulder joints
def _bench(name,lie,gx,cy,cz_,ext=8,prot=-14,top=.028,px=(.85,-1,.55),pw=1.25,**x):
    s_=1-rep_(.05,.42,.50,.90);FR=[];LG=[];BA=[];b=lie();sh=b.shoulder('L',70,prot,-2);g=keepstraight(lie(),V3(gx,sh[1]+.58,sh[2]+top),V3(*px),t=OV,ext=ext,prot=prot,elev=-2)
    for s in s_:
        b=lie();y=cy+(g[1]-cy)*s;z=cz_+(g[2]-cz_)*(s**pw);b.both(V3(gx,y,z),V3(*px),t=OV,ext=ext,prot=prot,elev=-2);FR.append(b.f);LG.append(b.log['L']);BA.append([y,z])
    return fin(name,FR,LG,bar=np.round(BA,4).tolist(),**x)
def _top(b,h,zr=None,add=.020):b.carry(60);v=skinned(b.f);rz_=SV[TR];sel=(np.abs(v[:,0])<.10)&(np.abs(rz_[:,1]-h)<.02)&(rz_[:,2]>(-9 if zr is None else zr));return v[sel][:,1].max()+add,v[sel][:,2].mean()
def lieflat():b=B();lying(b);return b
def bench():lo,zc=_top(lieflat(),1.255);return _bench('bench',lieflat,.300,lo,zc)
def cgbench():lo,zc=_top(lieflat(),1.215);return _bench('cgbench',lieflat,.185,lo,zc,prot=-10,px=(.42,-1,.62),pw=1.0)
def incline():
    ln=rad(-60);pel=V3(0,.545,.03)
    def lie():b=B();b.trunk(pel,ln-rad(4),ln+rad(6),ln+rad(8));A=V3(.235,AY,.44);b.leg('L',A,ry(rad(20)),V3(.35,1,.35));b.leg('R',flip(A),ry(-rad(20)),V3(-.35,1,.35));return b
    old=json.load(open(W_+'incline.json'));lo,zc=_top(lie(),1.305,0);return _bench('incline',lie,.300,lo,zc,top=.024,px=(.85,-1,.35),back=old['back'],seat=old['seat'])
W_='$FLEXMIGO/walker/'
def fly():   # one bend in the elbow kept all the way; the arms open until the hands are level with the shoulders and close until the bells nearly meet over the chest
    s_=1-rep_(.05,.44,.52,.92);FR=[];LG=[]
    for s in s_:
        b=lieflat();ph=rad(-3)+rad(85)*(1-s);d=un(V3(np.sin(ph),np.cos(ph),.10));po=un(V3(np.cos(ph),-np.sin(ph),.25));f=fold(d,po,16);arms(b,d,f,pole=po,t=un(V3(0,0,-1)),ext=2,prot=-13+8*s,elev=0);FR.append(b.f);LG.append(b.log['L'])
    return fin('fly',FR,LG)
def pushup():   # straight line from heels to head; at the top the arms are plumb under the shoulders, at the bottom the chest is two or three centimetres off the floor
    s_=1-rep_(.05,.44,.50,.90);FR=[];LG=[];tf=C['toeL']-C['footL'];Rh=np.stack([V3(-1,0,0),V3(0,0,-1),V3(0,-1,0)],1);T_=PALM+.517
    def make(th):b=B();A,Rf=prone(b,th,head=8);[b.leg(S,g(A),Rf,g(V3(.03,-1,.15)),toe=rx(rad(6))) for S,g in(('L',lambda v:v),('R',flip))];return b
    top=brentq(lambda t:make(t).sh('L')[1]-T_,rad(6),rad(40));bot=brentq(lambda t:make(t).sh('L')[1]-float(os.environ.get('PUB','.158')),rad(-8),rad(30));HZ=make(top).shoulder('L',85,6,0)[2]
    for s in s_:b=make(bot+(top-bot)*s);b.both(V3(.265,PALM-.004,HZ-.012),V3(.85,.25,-1+.1*s),hand=Rh,palm=True,prot=-12+22*s,elev=0);FR.append(b.f);LG.append(b.log['L'])
    v=skinned(FR[56]);print('C pushup lowest trunk point at the bottom %.0f mm, elbow at the top %.0f'%(1e3*v[SV[TR][:,1]>1.0][:,1].min(),LG[0]['elbow']));return fin('pushup',FR,LG)
# ---------------- pulls
def _hang(name,GX,t,pole,top,zt,back,elt=-6):
    s_=rep_(.05,.42,.52,.94);FR=[];LG=[]
    def pose(s,shy,shz):
        ln=-rad(2)-rad(back)*s;P=rx(ln);el=16*(1-s)+elt*s;c=V3(0,shy,shz)-P@(V3(0,C['humL'][1],C['humL'][2])-C['thorax'])
        for it in range(12):
            b=B();b.body(c-P@(C['thorax']-C['pelvis']),P,P,rx(ln*.3-rad(9)*s));[b.fk(S,4-7*s,58+6*k,28,ab=-1.5) for S,k in(('L',0),('R',1))];b.both(V3(GX,BY,0),V3(*pole),t=t,ext=2,prot=2-13*s,elev=el);er=(V3(0,shy,shz)-b.f['humL'][1])*[0,1,1];c=c+er
            if np.linalg.norm(er)<3e-4:break
        return b
    lo=BY-.56
    for _ in range(7):b=pose(0,lo,-.012);lo+=-(STR-.001-b.log['L']['reach'])*(LA+LF)*.9
    for s in s_:b=pose(s,lo+(top-lo)*s,-.012+(zt+.012)*sm(0,.95,s));FR.append(b.f);LG.append(b.log['L'])
    return fin(name,FR,LG,y=BY)
def pullup():return _hang('pullup',.275,OV,(1,-.75,.40),BY-.108,-.150,9)
def legraise():   # the body hangs from straight arms; only the hips and the low back move
    s_=rep_(.05,.44,.52,.95);FR=[];LG=[];HG=[.60]
    def make(ln,s):
        b=B();c=sm(.35,1,s);P=rx(ln-rad(26)*c);T=rx(ln);sh=V3(0,BY,0)+rx(ln*1.1)@V3(0,-HG[0],0);cc=sh-T@(V3(0,C['humL'][1],C['humL'][2])-C['thorax']);b.body(cc-P@(C['thorax']-C['pelvis']),P,T,rx(ln*.4+rad(10)*s))
        for S in 'LR':b.fk(S,3-94*s,4+7*np.sin(np.pi*min(s,1))+4*s,24,ab=-1.5)
        return b
    hold=lambda b:b.both(V3(.215,BY,0),V3(1,-.6,.5),t=OV,ext=4,prot=2,elev=14)
    for _ in range(8):
        b=make(brentq(lambda a:make(a,0).com_()[2],rad(-25),rad(45)),0);hold(b);HG[0]+=(STR-.002-b.log['L']['reach'])*(LA+LF)*.9
    us=np.linspace(0,1,15);lt=__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator(us,[brentq(lambda a:make(a,s).com_()[2],rad(-25),rad(45)) for s in us])
    for s in s_:b=make(float(lt(s)),s);hold(b);FR.append(b.f);LG.append(b.log['L'])
    return fin('legraise',FR,LG,y=BY)
def pulldown():   # the trunk leans back a little and stays there; arms straight at the top, the elbows come down under the bar until it touches the upper chest
    s_=rep_(.05,.42,.50,.94);FR=[];LG=[];BA=[];gx=.330
    def body(s):b=B();ln=-rad(11)-rad(3)*s;b.trunk(V3(0,.500,-.05),ln+rad(2),ln,ln*.35-rad(5)*s);A=V3(.15,AY,.33);b.leg('L',A,ry(rad(8)),V3(.1,1,.6));b.leg('R',flip(A),ry(-rad(8)),V3(-.1,1,.6));T,c=b.f['thorax'];return b,c+T@(C['humL']-C['thorax']),T,c
    b,S0,T,c=body(0);g=keepstraight(b,V3(gx,S0[1]+.55,.055),V3(1,-.8,.2),t=OV,ext=4,prot=2,elev=14);b,S1,T,c=body(1);bot=c+T@(V3(0,1.375,.128)-C['thorax'])
    for s in s_:
        b,S,T,c=body(s);p=V3(gx,g[1]+(bot[1]-g[1])*s,g[2]+(bot[2]-g[2])*s+.035*np.sin(np.pi*s));b.both(p,V3(1,-1.,.25-.35*s),t=OV,ext=4,prot=2-14*s,elev=14*(1-s)-5*s);FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    return fin('pulldown',FR,LG,bar=np.round(BA,4).tolist(),hip=[0,.5,-.05])
def row():   # legs almost straight, trunk nearly still, arms straight in front -> handle to the belly, elbows back past the trunk
    s_=rep_(.05,.40,.50,.93);FR=[];LG=[];BA=[];SEAT_=V3(0,.470,-.175)
    def body(s):b=B();ln=rad(5)-rad(8)*s;b.trunk(SEAT_,ln*.8,ln,ln*.4);A=V3(.13,.385,.605);b.leg('L',A,ry(rad(5))@rx(-rad(28)),V3(.10,1,.1));b.leg('R',flip(A),ry(-rad(5))@rx(-rad(28)),V3(-.10,1,.1));return b
    b=body(0);S0=b.sh('L');g=keepstraight(b,V3(.058,S0[1]-.235,S0[2]+.54),V3(.42,-1,-.2),axis=V3(0,0,1),t=un(V3(0,1,.10)),ext=2,prot=13,elev=2);v=SEAT_+rx(-rad(3))@(V3(0,1.095,.135)-C['pelvis']);near=V3(.058,v[1],v[2]+.030)
    for s in s_:
        b=body(s);p=g+(near-g)*s;b.both(p,V3(.30,-1,-.35),t=un(V3(0,1,.10)),ext=2,prot=13-28*s,elev=2-4*s);FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    print('C row knee bend %.0f'%np.degrees(np.arccos(un(FR[0]['shankL'][1]-FR[0]['thighL'][1])@un(FR[0]['footL'][1]-FR[0]['shankL'][1]))));return fin('row',FR,LG,bar=np.round(BA,4).tolist(),hip=SEAT_.tolist())
def bentrow():   # a hinge held still: back flat about 15 degrees above level, the arms hang plumb, the bar comes to the upper belly
    s_=rep_(.05,.40,.48,.92);FR=[];LG=[];BA=[];A=V3(.150,AY,0);L=rad(float(os.environ.get('BRL','70')));kn=rad(24);gx=.285
    def make(a):
        K=A+V3(0,np.cos(a),np.sin(a))*l2;H=K+V3(0,np.cos(kn-a),-np.sin(kn-a))*l1;b=B();P=rx(L);b.body(V3(0,H[1],H[2])-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,P,rx(L-rad(12)));b.leg('L',A,ry(rad(8)),V3(.08,0,1));b.leg('R',flip(A),ry(-rad(8)),V3(-.08,0,1));return b
    def low_(a):b=make(a);S=b.shoulder('L',70,9,0);return b,V3(gx,S[1]-.585,S[2]-.01)
    a=brentq(lambda a:(lambda q:q[0].com_([(BARM,q[1]*V3(0,1,1))])[2]-MID)(low_(a)),rad(-25),rad(30));b,g=low_(a);g=keepstraight(b,g,V3(.55,.75,-.75),t=OV,ext=2,prot=9,elev=0);T,c=b.f['thorax'];near=c+T@(V3(0,1.150,.140)-C['thorax'])
    for s in s_:b=make(a);p=V3(gx,g[1]+(near[1]-g[1])*s,g[2]+(near[2]-g[2])*s);b.both(p,V3(.62,.75,-.75),t=OV,ext=2,prot=9-23*s,elev=0);FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    return fin('bentrow',FR,LG,bar=np.round(BA,4).tolist())
def dbrow():   # arm hangs plumb and straight, then the elbow is drawn back close along the ribs until the bell is beside the hip
    s_=rep_(.05,.40,.50,.92);FR=[];LG=[];ky=BT+.078
    for s in s_:
        b=B();ln=rad(84);kz=.07;H=V3(-.087,ky+np.sqrt(l1*l1-kz*kz),0);yw=rad(3)*s;P=rx(ln);pel=H-P@(flip(C['thighL'])-C['pelvis']);T=rx(ln-rad(1))@ry(yw+rad(2));b.body(pel,P,T,rx(ln-rad(14)))
        K=V3(-.087,ky,kz);b.leg('R',K+V3(.0,.006,-l2),rx(rad(84)),V3(0,-1,.4));b.leg('L',V3(.235,AY,-.10),ry(rad(10)),V3(.12,0,1.))
        a=rad(2)+rad(98)*s;d=un(V3(.10+.08*s,-np.cos(a),-np.sin(a)));f=un(V3(.02,-1,.10*np.sin(np.pi*s)));f=un(f if s>.12 else fold(d,V3(.3,.2,-1),6)*(1-s/.12)+f*(s/.12));arm(b,'L',d,f,pole=V3(.2,.6,-.6),t=un(V3(0,.0,1)),ext=0,prot=12-28*s,elev=0)
        Sr=b.sh('R');b.one('R',V3(-.135,BT+PALM-.004,Sr[2]+.025),V3(-1,.1,-.25),hand=frame(V3(-.12,0,1),V3(0,-1,0)),palm=True,prot=6,elev=0);FR.append(b.f);LG.append(b.log['L'])
    return fin('dbrow',FR,LG)
def revfly():   # hinge held still, neck in line with the back, one bend in the elbows
    s_=rep_(.05,.42,.50,.92);FR=[];LG=[];A=V3(.140,AY,0);kn=rad(24);L=rad(72)
    def make(a):K=A+V3(0,np.cos(a),np.sin(a))*l2;H=K+V3(0,np.cos(kn-a),-np.sin(kn-a))*l1;b=B();P=rx(L);b.body(V3(0,H[1],H[2])-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,P,rx(L-rad(12)));b.leg('L',A,ry(rad(8)),V3(.08,0,1));b.leg('R',flip(A),ry(-rad(8)),V3(-.08,0,1));return b
    a0=brentq(lambda a:(lambda b:b.com_([(16/70,b.sh('L')*V3(0,1,1)+V3(0,-.4,.03))])[2]-MID)(make(a)),rad(-25),rad(30))
    for s in s_:b=make(a0);a=rad(6)+rad(78)*s;d=un(V3(np.sin(a),-np.cos(a),.10+.05*s));po=un(V3(np.cos(a)*.7,np.sin(a),-.45));f=fold(d,po,14);arms(b,d,f,pole=po,t=un(V3(-.05,0,1)),ext=0,prot=14-28*s,elev=0);FR.append(b.f);LG.append(b.log['L'])
    return fin('revfly',FR,LG)
def facepull():
    from up14 import FY,FZ
    s_=rep_(.05,.40,.52,.92);FR=[];LG=[];AT=[]
    def body():b=B();stand(b,V3(0,PY-.022,-.045),-rad(5),-rad(6),-rad(2),w=.13,toe=10,kn=.07,z=0.);return b
    b=body();S0=b.sh('L');far=keepstraight(b,V3(.075,S0[1]+.060,S0[2]+.55),V3(1,.12,-.25),axis=V3(0,0,1),t=V3(0,1,-.1),ext=4,prot=12,elev=2)
    for s in s_:
        b=body();S0=b.sh('L');near=V3(.290,S0[1]+.205,S0[2]+.085);a=rad(8)+rad(66)*s;p=I_(far,near,s)+V3(.03*np.sin(np.pi*s),0,0);w=V3(0,FY,FZ);mid=V3(0,p[1],p[2]);u=un(w-mid);AT.append((mid+u*np.sqrt(max(.36**2-p[0]**2,1e-4)))[1:]);t_=V3(.0,np.cos(a),-np.sin(a))
        for _ in range(4):b.both(p,V3(1,.12-.05*s,-.25),t=t_,ext=4,prot=12-27*s,elev=2);fd=un(b.f['handL'][1]-b.f['ulnaL'][1]);t_=un(np.cross(fd,X)-fd*.22)
        FR.append(b.f);LG.append(b.log['L'])
    return fin('facepull',FR,LG,knot=np.round(AT,4).tolist(),wheel=[FY,FZ])
def sapulldown():   # one small bend in the elbows; hinge a little; the bar goes in an arc from above the head to the thighs
    s_=rep_(.06,.42,.52,.92);FR=[];LG=[];BA=[]
    for s in s_:
        b=B();L=rad(24)-rad(4)*s;stand(b,V3(0,PY-.016,-.085),L,L,rad(12),w=.13,z=0);a=rad(128)-rad(133)*s;d=un(V3(.10,-np.cos(a),np.sin(a)));po=V3(1.,-.2*np.sin(a),-.45);f=un(fold(d,po,20)+V3(.06,0,0))
        def tg(Sh):W=Sh+d*LA+f*LF;W[0]=.205;return W
        b.both(tg,(d-f)+.05*po,palm=True,t=OV,ext=0,prot=3,elev=8*(1-s));FR.append(b.f);LG.append(b.log['L']);BA.append(gripc(b)[1:])
    print('C sapulldown bar at the end',np.round(BA[58],3),'hip',np.round(FR[58]['thighL'][1],3));return fin('sapulldown',FR,LG,bar=np.round(BA,4).tolist())
# ---------------- arms: the upper arm is a post beside the ribs
def _curl(name,tz,grip_,el1,ab=9,fx=0.,bar=False,w=.150):
    s_=rep_(.05,.42,.50,.93);FR=[];LG=[];BA=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.004,-.004),0,rad(1.5),0,w=w,z=-.01);fl=rad(3)+rad(5)*s;el=rad(17)+rad(el1-6)*s;aa=rad(ab);d=un(V3(np.sin(aa),-np.cos(fl)*np.cos(aa),np.sin(fl)));f=un(V3(np.sin(aa)*(1-fx*s),-np.cos(fl+el),np.sin(fl+el)));t=tz(s,f,fl+el);t=un(t-(t@f)*f)
        b.both(lambda Sh:Sh+d*LA+f*LF,(un(d-f*.98+V3(0,0,-1e-3)) if el>rad(15) else V3(.1,0,-1)),palm=True,t=t,ext=0,prot=0,elev=0);FR.append(b.f);LG.append(b.log['L']);BA.append(gripc(b)[1:])
    return fin(name,FR,LG,**(dict(bar=np.round(BA,4).tolist()) if bar else {}))
def curl():
    def tz(s,f,a):w=sm(.10,.60,s);return V3(np.sin(w*np.pi/2)+.02,0,np.cos(w*np.pi/2))
    return _curl('curl',tz,None,124,ab=10,fx=1.2)
def bbcurl():return _curl('bbcurl',lambda s,f,a:V3(1.,0,0),None,132,ab=6,bar=True)
def pushdown():   # elbows pinned beside the ribs; only the forearms move
    s_=rep_(.05,.38,.48,.92);FR=[];LG=[];BA=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.012,-.035),rad(9),rad(10),rad(5),w=.13,z=0.);fl=rad(1);el=rad(106)-rad(88)*s;d=un(V3(.05,-np.cos(fl),np.sin(fl)));f=un(V3(-.10,-np.cos(el+fl),np.sin(el+fl)))
        def tg(Sh):W=Sh+d*LA+f*LF;W[0]=.150;return W
        b.both(tg,(d-f)+V3(.1,0,-.2),palm=True,t=OV,ext=0,prot=2,elev=-2);FR.append(b.f);LG.append(b.log['L']);BA.append(gripc(b)[1:])
    return fin('pushdown',FR,LG,bar=np.round(BA,4).tolist())
def latraise():
    s_=rep_(.05,.42,.50,.92);FR=[];LG=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.004,-.012),rad(3),rad(5),rad(1),z=-.01,w=.12);a=rad(11)+rad(75)*s;fw=.10+.22*s;d=un(V3(np.sin(a),-np.cos(a),fw*np.sin(a)+.02));po=V3(np.cos(a)*.3,np.sin(a)*.3,-1);f=fold(d,po,12);arms(b,d,f,pole=po,t=un(V3(-.18,0,1)),ext=0,prot=1,elev=-6*s);FR.append(b.f);LG.append(b.log['L'])
    return fin('latraise',FR,LG)
def uprow():
    s_=rep_(.05,.40,.50,.92);FR=[];LG=[];BA=[]
    def body():b=B();stand(b,V3(0,PY-.004,-.004),0,rad(1.5),0,w=.150,z=-.01);return b
    b=body();S=b.sh('L');g=keepstraight(b,V3(.27,S[1]-.57,.125),V3(1,-.55,-.45),t=OV,ext=0,prot=0,elev=0)
    for s in s_:b=body();y=I_(g[1],S[1]-.215,s);z=.125+.022*sm(.5,1,s);b.both(V3(.27,y,z),V3(1.,-.55+1.05*s,-.45+.75*s),t=OV,ext=-18*s,prot=0,elev=8*s);FR.append(b.f);LG.append(b.log['L']);BA.append([y,z])
    return fin('uprow',FR,LG,bar=np.round(BA,4).tolist())
# ---------------- hips and squats
def _racked(name):   # a bar that rides on the back: the arms and the bar's place on the chest are the ones found on 2026-12-30 inside the limits of shoulder, elbow and wrist (v25/rackfix.py). The better legs and trunk do not touch them.
    o=json.load(open('v31/before2/%s.json'%name));F=np.array(o['frames']);R=lambda n:Ro.from_quat(F[BN.index(n),0,:4]).as_matrix();T=R('thorax');c=F[BN.index('thorax'),0,4:]
    loc={n+S:(T.T@R(n+S),T.T@(F[BN.index(n+S),0,4:]-c)) for S in 'LR' for n in('clav','scap','hum','ulna','rad','hand')};RK=T.T@(V3(0,*o['bar'][0])-c)+C['thorax'];RK[0]=0
    def put(b):
        T,c=b.f['thorax']
        for n,(r,p) in loc.items():b.f[n]=(T@r,c+T@p)
        b.log['L']=dict(elev=0,elbow=0,pron=0,wflex=0,wdev=0,wtw=0,reach=.4,gap=0,wr=0)
    print('C %s bar on the chest'%name,RK.round(3));return RK,put
def bsquat():   # bar on the upper back, over the middle of the foot; back stiff, hips and knees together, thighs level
    FR=[];LG=[];BA=[];A=V3(.165,AY,0);t0=rad(20);RK,put=_racked('bsquat')
    def mk(s,L,arms_=False):
        b=_squat(s,L,A,t0,90,34,sh0=5.,th0=1.,sp=float(os.environ.get('SP','.75')));T,c=b.f['thorax'];bar=c+T@(RK-C['thorax'])
        if arms_:put(b)
        else:b.carry()
        return b,bar
    cz=lambda q:q[0].com_([(BARM,q[1])])[2];st=np.degrees(brentq(lambda L:cz(mk(0,L))-MID+.012,rad(-5),rad(35)));lt=_leans(mk,cz,25,st);print('C standing lean %.1f'%st)
    for s in DN:L=float(lt(s));b,bar=mk(s,L,True);FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L)));BA.append(bar[1:])
    print('C bsquat lean',[round(float(l['lean'])) for l in LG[4:58:4]]);return fin('bsquat',FR,LG,bar=np.round(BA,4).tolist())
def goodmorning():
    L0=[2.];FR=[];LG=[];BA=[];A=V3(.130,AY,0);t0=rad(8);RK,put=_racked('goodmorning');from_=__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator
    def make(s,sh,arms_=False):
        L=rad(L0[0])+rad(74-L0[0])*s;kn=rad(8)+rad(12)*s;b=B();Kz=l2*np.sin(sh);dx=A[0]-C['thighL'][0];r1=np.sqrt(l1*l1-dx*dx);P=rx(L);b.body(V3(0,AY+l2*np.cos(sh)+r1*np.cos(kn-sh),Kz-r1*np.sin(kn-sh))-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,P,rx(head(L)));b.leg('L',A,ry(t0),V3(.14,0,1.));b.leg('R',flip(A),ry(-t0),V3(-.14,0,1.));T,c=b.f['thorax'];bar=c+T@(RK-C['thorax'])
        if arms_:put(b)
        return b,bar
    def f0(x):L0[0]=x;return (lambda q:q[0].com_([(BAR40,q[1])])[2]-MID+.012)(make(0,rad(6)))
    L0[0]=brentq(f0,-5,30);print('C standing lean %.1f'%L0[0])
    us=np.linspace(0,1,17);v=[]
    for s in us:
        g=lambda x:(lambda q:q[0].com_([(BAR40,q[1])])[2]-MID)(make(s,x));a,c=rad(-30),rad(20);v.append(brentq(g,a,c) if g(a)*g(c)<0 else (a if abs(g(a))<abs(g(c)) else c))
    v[0]=v[1] if abs(v[0])>rad(12) else v[0];sf=from_(us,__import__('scipy.ndimage',fromlist=['x']).gaussian_filter1d(v,1.,mode='nearest'))
    for s in DN:b,bar=make(s,float(sf(s)),True);FR.append(b.f);LG.append(b.log['L']);BA.append(bar[1:])
    print('C goodmorning shins',np.degrees(v).round().astype(int).tolist());return fin('goodmorning',FR,LG,bar=np.round(BA,4).tolist())
def backext():   # legs still on the pad, the back one stiff piece: all of the bend is at the hips
    import up14;s_=1-rep_(.05,.42,.50,.92);FR=[];LG=[];a=rad(45);A=V3(.10,.235,-.42);u=V3(0,np.cos(a),np.sin(a));r=(l1+l2)*.9985
    for s in s_:
        b=B();H=A+u*r;P=rx(a+rad(2)+rad(66)*(1-s));T=rx(a+rad(1)+rad(69)*(1-s));b.body(V3(0,H[1],H[2])-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,T,rx(a-rad(5)+rad(66)*(1-s)))
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(A),rx(a),g(V3(.0,-.7,.7)))
        _hug(b)
        FR.append(b.f);LG.append(b.log['L'])
    H=FR[0]['thighL'][1];return fin('backext',FR,LG,hip=H[1:].round(4).tolist(),ankle=A.round(4).tolist())
HUG={"R": [-0.0255, 1.2992, 0.1623, 1.4994, -1.4409, -0.2844, 24.921, -8.1459, 57.9023, -6.8722], "L": [-0.028, 1.29, 0.2003, 1.6821, -1.1551, 0.1162, 16.6823, 5.6781, 23.4956, 8.9892]}   # v32/hug.py: solved on his shirt (closed surface of the trunk + a shirt)
def _hug(b):   # arms folded: the right forearm and hand lie on the chest, the left ones on top of them
    T,c=b.f['thorax'];w=lambda p:c+T@(p-C['thorax'])
    for S,g in(('R',-1),('L',1)):
        x,y,z,px,py,pz,yaw,pit,prot,rol=HUG[S];d=un(V3(-g*np.cos(rad(yaw)),np.sin(rad(yaw)),-np.sin(rad(pit))));n=V3(-g*np.sin(rad(rol)),0,-np.cos(rad(rol)));b.one(S,w(V3(g*x,y,z)),T@V3(g*px,py,pz),hand=T@frame(d,n),palm=True,prot=prot,elev=0)
def crunch():
    from up14 import supine
    FR=[];LG=[]
    for s in rep_(.05,.42,.52,.92):b=B();supine(b,rx(rad(-90)-rad(7)*s),rx(rad(-88)+rad(32)*s),rx(rad(-74)+rad(36)*s),-.50);_hug(b);FR.append(b.f);LG.append(b.log['L'])
    rep('crunch',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
def situp():   # curl first, then the hips; at the top the seat still rests on the floor
    from up14 import supine
    FR=[];LG=[];sk=lambda h:.010
    for s in rep_(.05,.44,.52,.94):
        c=sm(0,.45,s);h=sm(.18,1,s);b=B();supine(b,rx(rad(-90)-rad(6)*c*(1-h)+rad(76)*h),rx(rad(-88)+rad(28)*c+rad(66)*h),rx(rad(-74)+rad(26)*c+rad(62)*h),-.50-.05*h,sink=.010-.026*h);_hug(b);FR.append(b.f);LG.append(b.log['L'])
    rep('situp',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
def pallof():
    from up14 import rep_ as _r;s_=rep_(.05,.36,.58,.92);FR=[];LG=[];BA=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.045,-.040),rad(5),rad(4),0,w=.16,toe=4,kn=.05,z=0);T,c=b.f['thorax'];p=V3(0,c[1]+.155,c[2]+I_(.205,.560,s));BA.append(p[1:])
        for S,g in(('L',1),('R',-1)):b.one(S,p+V3(0,g*.050,0),V3(g*1,-1,-.3),t=V3(0,1,0),ext=8,prot=4+8*s,elev=0)
        FR.append(b.f);LG.append(b.log['L'])
    return fin('pallof',FR,LG,bar=np.round(BA,4).tolist())
def rdl():
    os.environ['LTS']='.1'
    return _rdl()
def _rdl():   # knees unlocked and then still, back stiff, the hips do the work; the bar keeps close to the legs down to just below the knees
    return _pull('rdl',V3(.115,AY,0),rad(7),.235,19.,17.,.078,.108,ylo=float(os.environ.get('RDLO','.40')),kbtop=9.)
def sideplank():   # elbow under the shoulder, feet stacked, both legs straight; the free hand on the hip
    import up14;src=__import__('inspect').getsource(up14.sideplank)
    a="A=V3(0,ay+GAP-g*GAP,.012*g);b.leg(S,A,Rl@rx(rad(4)),Rl@V3(0,0,1))";assert a in src
    src=src.replace(a,"A=V3(0,ay+GAP-g*GAP,.012*g);H_=b.hip(S);v_=A-H_;A=H_+v_/np.linalg.norm(v_)*(l1+l2)*.9985 if S=='R' else A;b.leg(S,A,Rl@rx(rad(4)),Rl@V3(0,0,1))").replace("P@V3(-.205,-.03,.050)","P@V3(-.192,.050,.045)").replace("def sideplank","def _sp")
    ns=dict(up14.__dict__);exec(src,ns);return ns['_sp']()
def _sit3(which):   # forearms flat on the thighs: the trunk hinges at the hips, back flat, until the elbows come down on them
    import up20 as U
    c=float(os.environ.get('WCH','50'));U.seat=lambda c_:U.sit(lean=c-5,chest=c,head=c-14,w=.150);U.CH=c;U.ERR=0.
    return getattr(U,which)()
sys.path[:0]=['v20']
def wristcurl():return _sit3('wristcurl')
def revwrist():return _sit3('revwrist')
def forearmrot():return _sit3('forearmrot')
def _old(name,mod,subs):   # leg machines and the lunge: the same program as before with the faulty numbers put right; blades and collar bones ride with the chest as they did
    import inspect;M_=__import__(mod);src=inspect.getsource(getattr(M_,name))
    for a,b in subs:assert src.count(a)>=1,(name,a);src=src.replace(a,b)
    ns=dict(M_.__dict__);exec(src,ns);d,FR=ns[name]();return _ride(name,d,FR)
def _ride(name,d,FR):
    old=json.load(open(W_+name+'.json'));n=len(d['frames'])
    if n<len(old['frames']):   # clavicles and blades: same place on the chest as in the page's file
        O=np.array(old['frames']);F=np.array(d['frames']);T0=O[1];T1=F[1];ex=[]
        for k in range(n,len(O)):
            q0=Ro.from_quat(T0[:,:4]);q1=Ro.from_quat(T1[:,:4]);rel=q0.inv()*Ro.from_quat(O[k][:,:4]);p=q0.inv().apply(O[k][:,4:]-T0[:,4:]);ex.append(np.c_[(q1*rel).as_quat(),q1.apply(p)+T1[:,4:]].round(5).tolist())
        d['frames']=d['frames']+ex
    return d,FR
def lunge():   # hip height: the legs are never pulled out straight when a foot lands or leaves (about 10 degrees kept in the knee), and the height runs without a corner
    import inspect,mov as M_;from scipy.ndimage import gaussian_filter1d as gf,minimum_filter1d as mf
    src=inspect.getsource(M_.lunge)
    for a,b in(("y=PY-.012-.365*dn","y=PY-.002-.375*dn"),("L=.9985*(l1+l2)","L=.9958*(l1+l2)"),("        b.trunk(np.array([0,y,pz])","        y=YH(i,y);b.trunk(np.array([0,y,pz])")):assert src.count(a)==1,a;src=src.replace(a,b)
    Y={};ns=dict(M_.__dict__);ns['YH']=lambda i,y:Y.setdefault(i,y);exec(src,ns);ns['lunge']();c=np.array([Y[i] for i in range(len(Y))]);ys=np.minimum(gf(mf(c,5,mode='wrap'),1.5,mode='wrap'),c)
    ns['YH']=lambda i,y:float(ys[i]);d,FR=ns['lunge']();return _ride('lunge',d,FR)
def press():return _old('press','mov',[("+.055*np.array([0,1,-1])","+.105*np.array([0,1,-1])"),("k=rad(13)+rad(82)*s","k=rad(13)+rad(77)*s"),("tr+rad(4)*s","tr")])
def thrust():
    sys.path[:0]=['v13'];return _old('thrust','mov13',[("-rad(50)-rad(41)*s","-rad(50)-rad(37)*s"),("lean+rad(14)+rad(26)*s","lean+rad(14)+rad(6)*s")])
ALL2='bench cgbench incline fly pushup pullup legraise pulldown row bentrow dbrow revfly facepull sapulldown curl bbcurl pushdown latraise uprow bsquat goodmorning backext pallof rdl sideplank wristcurl revwrist forearmrot lunge press thrust crunch situp'.split()
if __name__=='__main__':
    for n in sys.argv[1:] or ALL2:
        try:d,FR=globals()[n]();json.dump(d,open('v31/mov/%s.json'%n,'w'),separators=(',',':'))
        except Exception as e:import traceback;print(n,'FAILED');traceback.print_exc()
