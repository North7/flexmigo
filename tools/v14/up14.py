# eleven upper-body variations and twelve core movements. Same solver as v11/up.py: hands on the bar, elbows as hinges, feet and knees planted, back on the floor.
import sys,os;sys.path[:0]=['v11','.']
import up;from up import *
MAT=.012;I_=lambda a,b,s:a+(b-a)*s
def slerp(A,B,s):r=Ro.from_matrix(A.T@B).as_rotvec();return A@Ro.from_rotvec(r*s).as_matrix()
def frame(f,n):   # hand: f = way the fingers run, n = way the palm faces
    f=un(f);n=un(n-(n@f)*f);y=-f;return np.stack([np.cross(y,n),y,n],1)
class B(Up):
    def leg(s,S,A,Rf,pole,toe=None):   # as before, but the knee hinge follows the pelvis, so the body may lie or turn any way
        P,pel=s.f['pelvis'];Q=P.copy();hx=P[:,0];o=super().leg(S,A,Rf,pole,toe);
        H,K,Ak=o[2],o[3],s.f['foot'+S][1];q=un(pole-(pole@un(Ak-H))*un(Ak-H));h=np.cross(q,un(Ak-H))
        if h@hx<0:h=-h
        g=(lambda v:v) if S=='L' else flip;Rt=seg(g(c0['shankL']-c0['thighL']),K-H,h);Rs=seg(g(c0['footL']-c0['shankL']),Ak-K,h);k=o[0];Qp=Rt@rx(k*.62)
        s.f['thigh'+S]=(Rt,H);s.f['shank'+S]=(Rs,K);s.f['pat'+S]=(Qp,K+Qp@np.array([0,0,-.010*min(k,1.)]));return o
    def body(s,pel,P,T,H):
        c=pel+P@(C['thorax']-C['pelvis']);s.f['pelvis']=(P,pel);s.f['thorax']=(T,c);s.f['head']=(H,c+T@(C['head']-C['thorax']))
    def hip(s,S):g=(lambda v:v) if S=='L' else flip;P,p=s.f['pelvis'];return p+P@(g(C['thighL'])-C['pelvis'])
    def fk(s,S,ta,kn,pf,ab=0,toe=None):   # leg from angles in the side plane: ta>0 thigh back, kn knee bend, pf ankle; ab opens to the side
        sg=1 if S=='L' else -1;H=s.hip(S);O=rz(rad(ab)*sg);d1=O@rx(rad(ta))@V3(0,-1,0);d2=O@rx(rad(ta+kn))@V3(0,-1,0);return s.leg(S,H+d1*l1+d2*l2,O@rx(rad(ta+kn+pf)),O@rx(rad(ta+kn/2))@V3(0,0,1),toe=toe)
    def one(s,S,target,pole,t=None,hand=None,**k):   # world coordinates for either side
        if S=='R':target=flip(target);pole=flip(pole);t=None if t is None else flip(t);hand=None if hand is None else M@hand@M
        return s.reach(S,target,pole,t=t,hand=hand,**k)
    def sh(s,S='L'):T,c=s.f['thorax'];return c+T@((C['humL'] if S=='L' else flip(C['humL']))-C['thorax'])
SY=SV[TR][:,1]
def low(b,sel=lambda y:y>.70):   # lowest point of the trunk skin
    c=B();c.f=dict(b.f);
    if 'humL' not in c.f:c.carry()
    return skinned(c.f)[sel(SY)][:,1].min()
def lift(FR,h):
    for f in FR:
        for k,(a,p) in f.items():f[k]=(a,p+V3(0,h,0))
def rep(n,FR,LG,extra=''):
    report(n,FR,LG);m=[skinned(f)[:,1].min()*1e3 for f in FR[::12]];print('          lowest body skin mm %.0f..%.0f'%(min(m),max(m)),extra)
# ================= upper body
def incline():
    s_=1-rep_(.05,.42,.50,.90);FR=[];LG=[];BA=[];ln=rad(-60);pel=V3(0,.545,.03)
    def lie():b=B();b.trunk(pel,ln-rad(4),ln+rad(6),ln+rad(8));A=V3(.235,AY,.44);b.leg('L',A,ry(rad(20)),V3(.35,1,.35));b.leg('R',flip(A),ry(-rad(20)),V3(-.35,1,.35));return b
    b=lie();b.carry(60);v=skinned(b.f);rz_=SV[TR];sel=(np.abs(v[:,0])<.10)&(np.abs(rz_[:,1]-1.305)<.02)&(rz_[:,2]>0);lo=v[sel][:,1].max()+.020;zc=v[sel][:,2].mean();sh=b.shoulder('L',70,-14,-2)
    n=V3(0,np.sin(rad(30)),np.cos(rad(30)));n=rx(ln)@V3(0,0,-1);k=(SY>1.0)&(SY<1.36)&(np.abs(v[:,0])<.12);back=(v[k]@n).max();seat=v[(SY>.75)&(SY<.95)][:,1].min();print('incline chest',lo.round(3),zc.round(3),'shoulder',sh.round(3),'back plane',back.round(4),'normal',n.round(3),'seat',seat.round(3))
    for s in s_:
        b=lie();y=lo+(sh[1]+.560-lo)*s;z=zc+(sh[2]+.030-zc)*(s**1.25);b.both(V3(.335,y,z),V3(.85,-1,.35),t=OV,ext=20,prot=-14,elev=-2);FR.append(b.f);LG.append(b.log['L']);BA.append([y,z])
    report('incline',FR,LG,[line(*q) for q in BA],.014);return dict(frames=pack(FR),bar=np.round(BA,4).tolist(),back=round(float(back),4),seat=round(float(seat),4)),FR
def dbbench():
    s_=1-rep_(.05,.42,.50,.90);FR=[];LG=[];b=B();lying(b);sh=b.shoulder('L',70,-14,-2)
    for s in s_:
        b=B();lying(b);p=V3(I_(.345,.195,s**.9),I_(sh[1]+.075,sh[1]+.560,s),sh[2]+I_(.10,.03,s));b.both(p,V3(.85,-1,.50),t=un(V3(-1,0,-.18+.1*s)),ext=14,prot=-14+3*s,elev=-2);FR.append(b.f);LG.append(b.log['L'])
    report('dbbench',FR,LG);return dict(frames=pack(FR)),FR
DY=1.20
def dip():
    s_=1-rep_(.05,.44,.52,.92);FR=[];LG=[]
    for s in s_:
        b=B();ln=rad(24)-rad(16)*s;shy=DY+I_(.235,.532,s);shz=I_(.115,.03,s);P=rx(ln-rad(3));T=rx(ln);c=V3(0,shy,shz)-T@(V3(0,C['humL'][1],C['humL'][2])-C['thorax']);pel=c-P@(C['thorax']-C['pelvis']);b.body(pel,P,T,rx(ln*.45))
        for S in 'LR':b.fk(S,rad(0)+4+np.degrees(ln)*.35,68 if S=='L' else 74,30,ab=0)
        b.both(V3(.275,DY,0),V3(.32,.1,-1),t=V3(0,0,1),ext=30,prot=4-8*(1-s),elev=-6*s+9*(1-s));FR.append(b.f);LG.append(b.log['L'])
    rep('dip',FR,LG);return dict(frames=pack(FR),y=DY),FR
def chinup():
    s_=rep_(.05,.42,.52,.94);FR=[];LG=[]
    for s in s_:
        b=B();ln=-rad(4)-rad(12)*s;shy=BY-.612+.500*s;shz=-.035-.145*sm(0,.9,s);P=rx(ln);pel=V3(0,shy,shz)-P@(V3(0,C['humL'][1],C['humL'][2])-C['pelvis']);b.trunk(pel,ln+rad(2),ln,ln*.3-rad(9)*s)
        for S,k in(('L',0),('R',1)):b.fk(S,4-9*s,58+6*k,28,ab=-1.5)
        b.both(V3(.205,BY,0),V3(.42,-.6,1),t=V3(1,0,0),ext=4,prot=2-12*s,elev=7*(1-s)-6*s);FR.append(b.f);LG.append(b.log['L'])
    report('chinup',FR,LG,[line(BY,0)]*N,.016);return dict(frames=pack(FR),y=BY),FR
BT=.4195   # top of a flat bench, a little lower so the knee only presses into the pad
def dbrow():   # left hand pulls; right knee and right hand on the bench
    s_=rep_(.05,.40,.50,.92);FR=[];LG=[];ky=BT+.078
    for s in s_:
        b=B();ln=rad(84);kz=.07;H=V3(-.087,ky+np.sqrt(l1*l1-kz*kz),0);yw=rad(3)*s;P=ry(0)@rx(ln);pel=H-P@(flip(C['thighL'])-C['pelvis']);T=rx(ln-rad(1))@ry(yw+rad(2));b.body(pel,P,T,rx(ln-rad(22)))
        K=V3(-.087,ky,kz);b.leg('R',K+V3(.0,.006,-l2),rx(rad(84)),V3(0,-1,.4));b.leg('L',V3(.235,AY,-.10),ry(rad(10)),V3(.12,0,1.))
        S0=b.sh('L');lo=V3(S0[0]+.018,S0[1]-.578,S0[2]+.005);hi=V3(S0[0]+.045,S0[1]-.165,S0[2]-.215);p=I_(lo,hi,s)+V3(0,0,-.02*np.sin(np.pi*s));b.one('L',p,V3(.28,1,-.35),t=un(V3(0,.0,1)),ext=0,prot=12-28*s,elev=0)
        Sr=b.sh('R');b.one('R',V3(-.135,BT+PALM-.004,Sr[2]+.025),V3(-1,.1,-.25),hand=frame(V3(-.12,0,1),V3(0,-1,0)),palm=True,prot=6,elev=0);FR.append(b.f);LG.append(b.log['L'])
    rep('dbrow',FR,LG,'R '+str({k:round(float(v),1) for k,v in b.log['R'].items()}));return dict(frames=pack(FR)),FR
def invrow():
    s_=rep_(.05,.42,.52,.93);FR=[];LG=[];th=lambda s:rad(8.0)+rad(18.2)*s;heel=V3(0,.074,0);J={}
    def make(a):
        b=B();ln=-(np.pi/2-a);P=rx(ln);H=heel+V3(0,np.sin(a),-np.cos(a))*(l1+l2)*.9985;pel=V3(0,H[1],H[2])-P@(V3(0,C['thighL'][1],C['thighL'][2])-C['pelvis']);b.trunk(pel,ln,ln-rad(1),ln+rad(7))
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,V3(.075*(1 if S=='L' else -1),heel[1],heel[2]),ry(rad(6)*(1 if S=='L' else -1))@rx(ln+rad(6)),V3(0,1,.3))
        return b
    b=make(th(1));b.carry(60);v=skinned(b.f);rz_=SV[TR];k=(np.abs(v[:,0])<.10)&(np.abs(rz_[:,1]-1.235)<.02)&(rz_[:,2]>0);bar=V3(0,v[k][:,1].max()+.026,v[k][:,2].mean());S0=make(th(0)).sh('L');d=np.linalg.norm((bar-S0)[1:]);print('invrow bar',bar.round(3),'reach at bottom',d.round(3))
    for s in s_:b=make(th(s));b.both(V3(.33,bar[1],bar[2]),V3(.85,-1,.25),t=OV,ext=4,prot=11-25*s,elev=3-5*s);FR.append(b.f);LG.append(b.log['L'])
    rep('invrow',FR,LG);report('invrow',FR,LG,[line(bar[1],bar[2])]*N,.014);return dict(frames=pack(FR),at=bar[1:].round(4).tolist()),FR
def frontraise():
    s_=rep_(.05,.42,.50,.92);FR=[];LG=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.006,-.012-.012*s),rad(1)-rad(3)*s,rad(1.5)-rad(4)*s,0,z=-.01);a=rad(9)+rad(79)*s;d=un(V3(.10,-np.cos(a),np.sin(a)+.024*(1-s)));b.both(lambda Sh:Sh+d*.592,lambda Sh:V3(.8,-.35*np.sin(a),-.5*np.cos(a)),t=un(V3(-1,-.12,.35*(1-s))),ext=0,prot=4+4*s,elev=3*s);FR.append(b.f);LG.append(b.log['L'])
    rep('frontraise',FR,LG);return dict(frames=pack(FR)),FR
def revfly():
    s_=rep_(.05,.42,.50,.92);FR=[];LG=[];A=V3(.125,AY,0);kn=rad(27);lean0=rad(68)
    def make(a,s):
        ln=lean0-rad(2)*s;K=A+V3(0,np.cos(a),np.sin(a))*l2;H=K+V3(0,np.cos(kn-a),-np.sin(kn-a))*l1;pel=V3(0,H[1],H[2])-rx(ln)@(V3(0,*C['thighL'][1:])-C['pelvis']);b=B();b.trunk(pel,ln,ln-rad(2),ln-rad(30));b.leg('L',A,ry(rad(8)),V3(.08,0,1));b.leg('R',flip(A),ry(-rad(8)),V3(-.08,0,1));S0=b.sh('L');return b,S0
    aa=[brentq(lambda a:(lambda q:q[0].com_([(16/70,V3(0,q[1][1]-.4,q[1][2]+.03))])[2]-.045)(make(a,s)),rad(-20),rad(35)) for s in(0,1)]
    for s in s_:
        b,_=make(I_(aa[0],aa[1],s),s);T=b.f['thorax'][0];a=rad(6)+rad(76)*s;up_=V3(0,1,0);d=un(V3(np.sin(a),-np.cos(a),.10+.05*s));b.both(lambda Sh:Sh+d*.565,V3(np.cos(a)*.7,np.sin(a),-.45),t=un(V3(-.05,0,1)),ext=0,prot=14-28*s,elev=0);FR.append(b.f);LG.append(b.log['L'])
    rep('revfly',FR,LG);return dict(frames=pack(FR)),FR
FY,FZ=1.66,1.16
def facepull():
    s_=rep_(.05,.40,.52,.92);FR=[];LG=[];AT=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.022,-.045),-rad(5),-rad(6),-rad(2),w=.13,toe=10,kn=.07,z=0.);S0=b.sh('L');far=V3(.075,S0[1]+.060,S0[2]+.560);near=V3(.290,S0[1]+.205,S0[2]+.085);a=rad(8)+rad(66)*s;p=I_(far,near,s)+V3(.03*np.sin(np.pi*s),0,0)
        # the rope knot stays on the line to the pulley, 30 cm of rope to either hand
        w=V3(0,FY,FZ);mid=V3(0,p[1],p[2]);u=un(w-mid);k=mid+u*np.sqrt(max(.36**2-p[0]**2,1e-4));AT.append(k[1:])
        t_=V3(.0,np.cos(a),-np.sin(a))
        for _ in range(4):b.both(p,V3(1,.12-.05*s,-.25),t=t_,ext=4,prot=12-27*s,elev=2);fd=un(b.f['handL'][1]-b.f['ulnaL'][1]);t_=un(np.cross(fd,X)-fd*.22)
        FR.append(b.f);LG.append(b.log['L'])
    rep('facepull',FR,LG);return dict(frames=pack(FR),knot=np.round(AT,4).tolist(),wheel=[FY,FZ]),FR
def ohext():
    s_=rep_(.05,.42,.50,.92);FR=[];LG=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.006,.0),rad(-1),rad(-3),rad(4),w=.13,toe=10,z=0);ua=rad(24)-rad(6)*s;el=rad(118)-rad(101)*s;d=un(V3(.36,np.cos(ua),np.sin(ua)));an=el-ua;f=un(V3(-.35,np.cos(an),-np.sin(an)));t=un(V3(0,-np.sin(an),-np.cos(an)))   # hands far enough apart for two fists side by side
        def tg(Sh):W=Sh+d*LA+f*LF;y=-f;x=un(t-(t@f)*f);return W+np.stack([x,y,np.cross(x,y)],1)@GRIP
        b.both(tg,lambda Sh:un(d-f*.98+V3(.05,0,.1)),t=t,ext=0,prot=0,elev=4);FR.append(b.f);LG.append(b.log['L'])
    rep('ohext',FR,LG);return dict(frames=pack(FR)),FR
def hammer():
    s_=rep_(.05,.42,.50,.93);FR=[];LG=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.004,-.004),0,rad(1.5),0,z=-.01);fl=rad(3)+rad(12)*s;el=rad(10)+rad(118)*s;ab=rad(10);d=un(V3(np.sin(ab),-np.cos(fl)*np.cos(ab),np.sin(fl)));f=un(V3(np.sin(ab)*(1-1.1*s),-np.cos(fl+el),np.sin(fl+el)));t=V3(0,np.sin(fl+el),np.cos(fl+el));t=un(t-(t@f)*f)
        def tg(Sh):W=Sh+d*LA+f*LF;return W+np.stack([t,-f,np.cross(t,-f)],1)@GRIP
        b.both(tg,lambda Sh:un(d-f*.98+V3(0,0,-1e-3)) if el>rad(15) else V3(.1,0,-1),t=t,ext=0,prot=0,elev=0);FR.append(b.f);LG.append(b.log['L'])
    rep('hammer',FR,LG);return dict(frames=pack(FR)),FR
# ================= core
FEET=V3(.10,AY,0)
def reachknees(b,a,x=.13):   # arms long beside the thighs, a = how far above level; hands slide towards the knees. Hands behind the head twist the shoulder 90 degrees and trap the shirt
    for S,g in(('L',1),('R',-1)):
        S0=b.sh(S);d=un(V3(g*x,np.sin(a),np.cos(a)));b.one(S,S0+d*.500,V3(g*1,-.5,-.2),hand=frame(d,V3(-g*.35,-1,0)),palm=True,prot=8,elev=-2)
FT={k:np.where((SV[:,1]<.12)&((SV[:,0]>0)==(k=='L')))[0] for k in 'LR'}
def footlow(b,S):
    c=B();c.f=dict(b.f)
    if 'humL' not in c.f:c.carry()
    return skinned(c.f,FT[S])[:,1].min()
def supine(b,P,T,H,z,feet=None,sink=.010,**k):   # rest the trunk on the floor
    b.body(V3(0,.12,z),P,T,H)
    f_=feet or (lambda:(b.leg('L',FEET,ry(rad(4)),V3(.05,1,.5)),b.leg('R',flip(FEET),ry(-rad(4)),V3(-.05,1,.5))))
    f_();y=low(b);b.body(V3(0,.12-y-sink,z),P,T,H);f_()
def crunch():
    s_=rep_(.05,.42,.52,.92);FR=[];LG=[]
    for s in s_:
        b=B();supine(b,rx(rad(-90)-rad(7)*s),rx(rad(-88)+rad(32)*s),rx(rad(-74)+rad(36)*s),-.50);reachknees(b,rad(1)+rad(5)*s);FR.append(b.f);LG.append(b.log['L'])
    rep('crunch',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
def situp():
    s_=rep_(.05,.44,.52,.94);FR=[];LG=[]
    for s in s_:
        c=sm(0,.45,s);h=sm(.18,1,s);b=B();supine(b,rx(rad(-90)-rad(6)*c*(1-h)+rad(76)*h),rx(rad(-88)+rad(28)*c+rad(66)*h),rx(rad(-74)+rad(26)*c+rad(62)*h),-.50-.035*np.sin(np.pi*h)*0-.05*h);reachknees(b,rad(1)+rad(5)*c-rad(16)*h);FR.append(b.f);LG.append(b.log['L'])
    rep('situp',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
def legraise():
    s_=rep_(.05,.44,.52,.95);FR=[];LG=[]
    def make(ln,s):
        b=B();c=sm(.35,1,s);P=rx(ln-rad(26)*c);T=rx(ln);th=V3(0,BY-.606,0);sh=V3(0,BY,0)+rx(ln*1.1)@V3(0,-.606,0);cc=sh-T@(V3(0,C['humL'][1],C['humL'][2])-C['thorax']);b.body(cc-P@(C['thorax']-C['pelvis']),P,T,rx(ln*.4+rad(10)*s))
        for S in 'LR':b.fk(S,3-94*s,4+7*np.sin(np.pi*min(s,1))+4*s,24,ab=-1.5)
        return b
    for s in s_:
        ln=brentq(lambda a:make(a,s).com_()[2],rad(-25),rad(45));b=make(ln,s);b.both(V3(.27,BY,0),V3(1,-.6,.5),t=OV,ext=4,prot=2,elev=7-3*s);FR.append(b.f);LG.append(b.log['L'])
    rep('legraise',FR,LG,'lean %.0f'%np.degrees(ln));return dict(frames=pack(FR),y=BY),FR
def prone(b,th,ball=V3(.085,.030,0),head=22,curve=0,drop=0.):   # straight line from the balls of the feet to the shoulders, th above level
    lean=np.pi/2-th;tf=C['toeL']-C['footL'];Rf=rx(lean-rad(16));A=ball-Rf@tf;H=A+(l1+l2)*.9985*V3(0,np.sin(th),np.cos(th));H=V3(.087,H[1]-drop,H[2]);P=rx(lean-rad(curve));pel=H-P@(C['thighL']-C['pelvis']);b.body(pel,P,rx(lean+rad(1)),rx(lean-rad(head)));return A,Rf
def plank():   # knees down -> up into one line, hold -> down
    u=sm(.03,.20,PH)*(1-sm(.80,.97,PH));br=np.sin(2*np.pi*3*(PH-.2))*((PH>.2)&(PH<.8+1/3-.0))*u;FR=[];LG=[];ball=V3(.085,.030,0);tf=C['toeL']-C['footL'];EY=.040;ey=EY+LA*.985
    short=.10
    def make(s,q):
        b=B();best=None
        def place(th):   # hip height falls when the knees come down
            lean=np.pi/2-th;Rf=rx(lean-rad(16)+rad(6)*(1-s));A=ball-Rf@tf;Kn=None
            r=(l1+l2)*.9985-(1-s)*short;H=A+r*V3(0,np.sin(th+rad(4)*(1-s)*0),np.cos(th));P=rx(lean-rad(5)*(1-s));H=V3(.087,H[1]+.0016*q,H[2]);pel=H-P@(C['thighL']-C['pelvis']);b.body(pel,P,rx(lean+rad(1)-rad(2)*(1-s)),rx(lean-rad(18)))
            for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(A),Rf,g(V3(.03,-1,.15)),toe=rx(rad(6)))
            return b.sh('L')[1]
        return b,brentq(lambda t:place(t)-ey-.0012*q,rad(-6),rad(40)),place
    b,t,_=make(1,0);SZ=b.sh('L')[2]
    def kh(x):
        nonlocal short;short=x;return make(0,0)[0].f['shankL'][1][1]-.054
    short=brentq(kh,.004,.16);print('plank short',round(short,3))
    for s,q in zip(u,br):
        b,t,_=make(s,q);w=V3(.165,EY-.003,SZ+LF*.985);b.both(w,V3(.05,-1,-.25),hand=frame(V3(-.10,0,1),V3(-.05,-1,0)),palm=True,prot=8,elev=0);FR.append(b.f);LG.append(dict(b.log['L'],elev=b.f['ulnaL'][1][1]*1e3))
    kn=[f['shankL'][1][1] for f in FR];rep('plank',FR,LG,'knee height %.3f..%.3f elbow height mm shown as arm'%(min(kn),max(kn)));lift(FR,MAT);return dict(frames=pack(FR)),FR
def sideplank():   # left elbow and the side of the left foot on the floor; hip up, hold, down
    u=sm(.04,.24,PH)*(1-sm(.78,.96,PH));br=np.sin(2*np.pi*3*(PH-.2))*u;FR=[];LG=[];EY=.040
    ay=.084;GAP=.042;sy=EY+LA*.985
    for s,q in zip(u,br):
        # in the plane x (towards the head) / y (up): lower ankle, hip centre, chest, shoulder
        b=B();r=(l1+l2)*.9985;drop=.155*(1-s)
        def chain(hy,full=0):
            A=V3(0,ay+GAP,0);dx=np.sqrt(max(r*r-(hy-A[1])**2,0));la=np.arctan2(hy-A[1],dx);Hc=V3(dx,hy,0)
            # trunk turns until the lower shoulder is at its height
            def shy(ta):
                Rp=rz(-np.pi/2+(la+ta)/2);T=rz(-np.pi/2+ta);pel=Hc-Rp@(V3(0,C['thighL'][1],C['thighL'][2])-C['pelvis']);c=pel+Rp@(C['thorax']-C['pelvis']);return c+T@(C['humL']-C['thorax']),Rp,T,pel
            ta=brentq(lambda a:shy(a)[0][1]-sy,-1.2,1.2);return shy(ta),la,ta
        # straight line: leg and trunk angles agree
        hs=brentq(lambda h:(lambda q:q[1]-q[2])(chain(h)),.14,.60);(S_,Rp,T,pel),la,ta=chain(hs-drop+.0015*q);b.body(pel,Rp,T,rz(-np.pi/2+ta*.6+rad(4)))
        Rl=rz(-np.pi/2+la)
        for S,g in(('L',1),('R',-1)):
            A=V3(0,ay+GAP-g*GAP,.012*g);b.leg(S,A,Rl@rx(rad(4)),Rl@V3(0,0,1))
        w=V3(None or 0,0,0);Sh=b.sh('L')
        if not FR:pass
        b._S=Sh;FR.append(b);LG.append(None)
    SX=np.mean([b._S[0] for b in FR[40:80]]);o=[];G=[]
    for b in FR:
        b.one('L',V3(SX,EY-.004,LF*.985+.0),V3(0,-1,-.2),hand=frame(V3(0,0,1),V3(.0,-1,0)),palm=True,prot=4,elev=4);G.append(dict(b.log['L'],elev=b.f['ulnaL'][1][1]*1e3))
        P,p=b.f['pelvis'];b.one('R',p+P@V3(-.205,-.03,.050),P@V3(-1,.0,-.55),hand=P@frame(V3(.10,-1,.12),V3(1,0,0)),palm=True,prot=0,elev=0);o.append(b.f)
    rep('sideplank',o,G,'right '+str({k:round(float(v),1) for k,v in b.log['R'].items()}));lift(o,MAT)
    for f in o:
        for k,(a_,p_) in f.items():f[k]=(a_,p_-V3(.70,0,0))
    return dict(frames=pack(o)),o
def twist():   # sitting back, hands together, from one side to the other
    y_=np.sin(2*np.pi*PH);y_=np.sign(y_)*np.abs(y_)**.8;FR=[];LG=[]
    for i,q in enumerate(y_):
        b=B();ln=rad(-38);yw=rad(38)*q;P=ry(yw*.10)@rx(ln);T=rx(ln+rad(10))@ry(yw);H=rx(ln*.35)@ry(yw*.85)
        A=V3(.10,AY,0);supine(b,P,T,H,-.46,lambda:(b.leg('L',A,ry(rad(5))@rx(-rad(16)),V3(.05-.12*q,1,.5)),b.leg('R',flip(A),ry(-rad(5))@rx(-rad(16)),V3(-.05-.12*q,1,.5))),sink=.014)
        c=b.f['thorax'][1]+T@(V3(0,1.215-.03*abs(q),.335)-C['thorax']);x=T[:,0]
        Fw=T@un(V3(0,.35,1.))
        for S,g in(('L',1),('R',-1)):b.one(S,c+x*g*.031-Fw*.085,T@V3(g*.8,-1,-.35),hand=frame(Fw,T@V3(-g*1.,0,0)),palm=True,prot=8,elev=0)   # flat hands, palm against palm, fingers forward
        FR.append(b.f);LG.append(b.log['L'])
    rep('twist',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
WR=.095
def abwheel():
    s_=rep_(.05,.44,.52,.94);FR=[];LG=[];BA=[];K=V3(.105,.052,0)
    for s in s_:
        b=B();ph=rad(6)+rad(53)*s;ln=rad(70)+rad(29)*s;H=K+V3(0,np.cos(ph),np.sin(ph))*l1;P=rx(ln-rad(12)*(1-s)-rad(4)*s);T=rx(ln+rad(5)*(1-s));pel=V3(0,H[1],H[2])-P@(V3(0,*C['thighL'][1:])-C['pelvis']);b.body(pel,P,T,rx(ln-rad(8)-rad(10)*s))
        for S,g in(('L',lambda v:v),('R',flip)):hh=b.hip(S);b.leg(S,g(K+V3(-.01,.012,-l2*.999)),rx(rad(142)),g(V3(.03,-1,.5)),toe=rx(rad(160)))
        tg=lambda S0:V3(.125,WR,S0[2]+np.sqrt(max(.594**2-(S0[1]-WR)**2-(.125-S0[0])**2,1e-4)));_,p=b.both(tg,V3(1,.15,-.35),t=OV,ext=4,prot=6,elev=4);S0=_;FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    rep('abwheel',FR,LG,'shoulder y %.3f wheel %.2f..%.2f knee %s'%(S0[1],min(q[1] for q in BA),max(q[1] for q in BA),FR[55]['shankL'][1].round(3)));lift(FR,MAT);BA=np.array(BA)+[MAT,0];return dict(frames=pack(FR),bar=BA.round(4).tolist()),FR
def alt():   # two halves: first the left arm with the right leg, then the other pair
    a=sm(.02,.22,PH)*(1-sm(.28,.48,PH));return a,np.roll(a,N//2)
def birddog():
    a,c=alt();FR=[];LG=[];ky=.052;P=rx(rad(80.5));H=V3(0,ky+l1*.9995,0)
    for i in range(N):
        b=B();rl=rad(1.5)*(c[i]-a[i]);pel=H-P@(V3(0,*C['thighL'][1:])-C['pelvis']);b.body(pel,rz(rl)@P,rz(rl)@rx(rad(80)),rx(rad(64)))
        for S,s in(('R',a[i]),('L',c[i])):b.fk(S,0+88*s,93-87*s,49-39*s,ab=0,toe=rx(rad(142-39*s+26*(1-s)+(0 if s else 0))))
        for S,s,g in(('L',a[i],1),('R',c[i],-1)):
            S0=b.sh(S);an=rad(2)+rad(88)*s;r=I_(.505,.500,s);p=S0+V3(g*.012,-np.cos(an)*r,np.sin(an)*r)
            if s<1e-4:p=V3(g*.174,PALM-.004,S0[2]+.015)
            else:p=I_(V3(g*.174,PALM-.004,S0[2]+.015),p,float(sm(0,.45,s)))
            Hd=slerp(frame(V3(0,0,1),V3(0,-1,0)),frame(V3(0,.05,1),V3(-g*.55,-1,0)),s);b.one(S,p,V3(g*1,-.2*s,-.6),hand=Hd,palm=True,prot=8,elev=0)
        FR.append(b.f);LG.append(b.log['L'])
    rep('birddog',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
def deadbug():
    a,c=alt();FR=[];LG=[]
    for i in range(N):
        b=B()
        def legs():
            for S,s in(('R',a[i]),('L',c[i])):b.fk(S,-180+84*s,88-82*s,8+10*s,ab=1)
        supine(b,rx(rad(-93)),rx(rad(-87)),rx(rad(-82)),-.10,legs)
        for S,s,g in(('L',a[i],1),('R',c[i],-1)):
            S0=b.sh(S);an=rad(4)+rad(74)*s;d=V3(g*(.02+.05*s),np.cos(an),-np.sin(an));b.one(S,S0+d*.507,V3(g*1,-.2,.2),hand=frame(d,V3(-g*1,0,0)),palm=True,prot=6-4*s,elev=6*s)
        FR.append(b.f);LG.append(b.log['L'])
    rep('deadbug',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
def backext():   # 45 degree bench: legs still, trunk down and up
    s_=1-rep_(.05,.42,.50,.92);FR=[];LG=[];a=rad(45);A=V3(.10,.235,-.42);u=V3(0,np.cos(a),np.sin(a));r=(l1+l2)*.9985
    for s in s_:
        b=B();H=A+u*r;P=rx(a+rad(3)+rad(46)*(1-s));T=rx(a+rad(1)+rad(66)*(1-s));pel=V3(0,H[1],H[2])-P@(V3(0,*C['thighL'][1:])-C['pelvis']);b.body(pel,P,T,rx(a-rad(6)+rad(66)*(1-s)))
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(A),rx(a),g(V3(.0,-.7,.7)))
        T,c=b.f['thorax'];w=lambda p:c+T@(p-C['thorax'])
        for S,g,dy,dz in(('L',1,.0,.030),('R',-1,-.050,0.)):b.one(S,w(V3(-g*.030,1.300+dy,.160+dz)),T@V3(g*1,-1.1,-.0),hand=T@frame(V3(-g*1,.75,-.25),V3(-g*.15,0,-1)),palm=True,prot=16,elev=0)
        FR.append(b.f);LG.append(b.log['L'])
    H=FR[0]['thighL'][1];rep('backext',FR,LG,'hip '+str(H.round(3)));return dict(frames=pack(FR),hip=H[1:].round(4).tolist(),ankle=A.round(4).tolist()),FR
PX,PYY=.92,1.20
def pallof():
    s_=rep_(.05,.36,.58,.92);FR=[];LG=[];BA=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.055,-.045),rad(6),rad(4),0,w=.17,toe=10,kn=.12,z=0);T,c=b.f['thorax'];p=V3(0,c[1]+.155,c[2]+I_(.205,.585,s));BA.append(p[1:])
        for S,g in(('L',1),('R',-1)):b.one(S,p+V3(0,g*.060,0),V3(g*1,-1,-.3),t=V3(0,1,0),ext=8,prot=4+8*s,elev=0)   # one fist above the other, not into it
        FR.append(b.f);LG.append(b.log['L'])
    rep('pallof',FR,LG,'hands '+str(np.round(BA[0],3))+str(np.round(BA[55],3)));return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def climber():
    FR=[];LG=[];Rh=frame(V3(0,0,1),V3(0,-1,0));ball=V3(.085,.030,0);tf=C['toeL']-C['footL']
    kick=lambda u:sm(.03,.40,u)*(1-sm(.55,.97,u));a=np.where(PH<.5,kick(PH*2),0);c=np.roll(a,N//2)
    def make(th,tr):   # hips a little above the straight line, so the knee clears the floor
        b=B();A,Rf=prone(b,th,curve=0);P=rx(np.pi/2-tr+rad(3));H=V3(0,*b.hip('L')[1:]);b.body(H-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,rx(np.pi/2-tr),rx(np.pi/2-tr-rad(20)));return b,A,Rf
    LG_=rad(22.5);TR_=lambda th:brentq(lambda t:make(th,t)[0].sh('L')[1]-.548,rad(-15),rad(45));top=TR_(LG_);HZ=make(LG_,top)[0].sh('L')[2]-.035
    for i in range(N):
        th=LG_+rad(1.)*(a[i]+c[i]);b,A,Rf=make(th,TR_(th));H=b.hip('L')
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(A),Rf,g(V3(.06,-.35,.15)),toe=rx(rad(6)))
        for S,s,g in(('L',a[i],lambda v:v),('R',c[i],flip)):
            up_=0.
            for _ in range(4):
                A1=V3(.080,.185,H[2]-.20);q=I_(A,A1,s);q[1]+=.085*np.sin(np.pi*s)*(1-s*.25);q[0]+=.05*np.sin(np.pi*s);q[1]+=up_;R1=rx(rad(58));b.leg(S,g(q),slerp(Rf,R1,s),g(V3(.06+.55*np.sin(np.pi*s),-.35+.9*s,.15+1.*s)),toe=rx(rad(6)) if s<.003 else slerp(rx(rad(6)),slerp(Rf,R1,s),min(1,s*6)))

                d=footlow(b,S)-.022*np.sin(np.pi*s);up_+=max(0,-d)
        b.both(V3(.195,PALM-.004,HZ+.02),V3(1,.1,-.6),hand=Rh,palm=True,prot=10,elev=0);FR.append(b.f);LG.append(b.log['L'])
    kn=[f['shankL'][1] for f in FR];j=int(np.argmax([k[2] for k in kn]));rep('climber',FR,LG,'plank %.1f knee at top %s lowest knee %.3f'%(np.degrees(top),kn[j].round(3),min(k[1] for k in kn)));lift(FR,MAT);return dict(frames=pack(FR)),FR
UPPER='incline dbbench dip chinup dbrow invrow frontraise revfly facepull ohext hammer'.split();CORE='crunch situp legraise plank sideplank twist abwheel birddog deadbug backext pallof climber'.split()
if __name__=='__main__':
    for n in sys.argv[1:] or UPPER+CORE:
        try:d,FR=globals()[n]();json.dump(d,open('v14/mov/%s.json'%n,'w'),separators=(',',':'))
        except Exception as e:
            import traceback;print(n,'FAILED',repr(e));traceback.print_exc(limit=-3,file=sys.stdout)
