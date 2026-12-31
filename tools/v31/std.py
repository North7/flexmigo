# Gym movements set again from how the body and the load actually work (2026-12-31; checks in research/動作檢查結果-1..3.md).
# First principles used throughout:
#  - a straight arm is shoulder, elbow and wrist in one line; its length is the bones', so the hand is placed from the joint angles and never at a guessed distance from the shoulder;
#  - in a press the forearm is a post under the weight: it stands plumb from bottom to top and the upper arm swings;
#  - standing with a load, the weight centre of body and load stays over the middle of the foot;
#  - under a load the back is one stiff piece: pelvis and chest tip together, the bend is in the hips;
#  - in a plank the shoulders, hips and heels are one line.
# python v31/std.py [name ...] -> v31/mov/<name>.json
import sys,os,json;sys.path[:0]=['v22','v21','v14','v11','.']
from up22 import *
from up22 import PH
E0=np.degrees(np.arccos(un(C['ulnaL']-C['humL'])@un(C['handL']-C['ulnaL'])))      # the joint centres of a straight arm are this far off one line
STR=np.linalg.norm(C['handL']-C['humL'])/(LA+LF)                                    # shoulder to wrist of a straight arm, as a share of upper arm + forearm
MID=.045                                                                            # middle of the foot, ahead of the ankle joint
def sl(a,b,s):a,b=un(a),un(b);w=np.arccos(np.clip(a@b,-1,1));return a if w<1e-6 else (np.sin((1-s)*w)*a+np.sin(s*w)*b)/np.sin(w)
def turn(v,ax,a):return Ro.from_rotvec(un(ax)*a).as_matrix()@v
def fold(d,pole,bend):   # forearm direction: the arm along d, elbow pointing to pole, bent by so many degrees from straight
    p=un(pole-(pole@d)*d);a=rad(bend+E0);return np.cos(a)*d-np.sin(a)*p
def arm(b,S,d,f,pole=None,t=None,hand=None,**k):   # one arm; d, f, pole, t, hand all given as for a left arm
    d=un(d);f=un(f);b.reach(S,lambda Sh:Sh+d*LA+f*LF,(d-f)+.05*(pole if pole is not None else d-f),palm=True,t=t,hand=hand,**k)
def arms(b,d,f,pole=None,t=None,hand=None,**k):   # both arms from the left arm's directions
    d=un(d);f=un(f);b.both(lambda Sh:Sh+d*LA+f*LF,(d-f)+.05*(pole if pole is not None else d-f),palm=True,t=t,hand=hand,**k)
def straight(b,mk,pole,R=.60,want=STR,**k):   # hold on a line: mk(R) = where the grip is; R is found so that the arm is straight
    for _ in range(6):
        b.both(mk(R),pole,**k);e=want-b.log['L']['reach']
        if abs(e)<4e-4:break
        R+=e*(LA+LF)*1.02
    return R
RT={}
def smoothR(n):   # after a first pass: the length found for each frame, evened out over the cycle
    from scipy.ndimage import gaussian_filter1d
    for S in 'LR':
        a=np.array(RT.get((n,S),[]))
        if len(a)==N:RT[(n,S,'use')]=gaussian_filter1d(a,3,mode='wrap')
def reachto(b,S,at,pole,want=STR-.002,R=.515,key=None,i=None,**k):   # one arm: at(Sh,R) = where the wrist is; R is found so that shoulder, elbow and wrist are in line
    use=RT.get((key,S,'use'))
    if use is not None:b.reach(S,lambda Sh:at(Sh,float(use[i])),pole,palm=True,**k);return
    for _ in range(9):
        b.reach(S,lambda Sh:at(Sh,R),pole,palm=True,**k);e=want-b.log[S]['reach']
        if abs(e)<4e-4:break
        R+=e*(LA+LF)*.8
    RT.setdefault((key,S),[]).append(R);return R
def fin(n,FR,LG,**x):
    rep(n,FR,LG);return dict(frames=pack(FR),**x),FR
def gripc(b,S='L'):h=b.f['hand'+S];g=GRIP*([1,1,1] if S=='L' else [-1,1,1]);return h[1]+h[0]@g
# ---------------------------------------------------------------- presses
def ohp():   # bar on the front of the shoulders, elbows just ahead of it, forearms plumb -> straight arms over the shoulders and the middle of the foot; the head gives way and comes back under
    s_=rep_(.05,.44,.54,.94);FR=[];LG=[];BA=[];gx=.285
    def body(s):
        b=B();bk=1-sm(.35,.95,s);ln=-rad(4)*bk;stand(b,V3(0,PY-.004,.022*bk+.012*(1-bk)),ln*.6,ln*1.2,-rad(9)*np.sin(np.pi*min(1,s*1.5))**2-rad(2),w=.13,toe=10,z=0);T,c=b.f['thorax'];return b,c+T@(C['humL']-C['thorax'])
    b,S1=body(1.);R=straight(b,lambda R:V3(gx,S1[1]+R,S1[2]+.012),V3(1.,-.2,.35),t=OV,ext=6,prot=0,elev=14);b0,S0=body(0.);y0=S0[1]+.048;y1=S1[1]+R;print('C ohp bar',round(y0,3),round(y1,3))
    for s in s_:
        b,Sh=body(s);y=y0+(y1-y0)*s;z=Sh[2]+.112-.100*sm(.42,1.,s)
        b.both(V3(gx,y,z),V3(.95-.30*np.sin(np.pi*s)+.05*s,-1.+.8*s,.75-.40*s*s),t=OV,ext=20-14*s,prot=6-6*s,elev=-2+16*s);FR.append(b.f);LG.append(b.log['L']);BA.append([y,z])
    return fin('ohp',FR,LG,bar=np.round(BA,4).tolist())
def dbpress():   # dumbbells at ear height, elbows under the wrists and a little ahead of the trunk -> straight up
    s_=rep_(.05,.44,.54,.94);FR=[];LG=[];d0=V3(np.sin(rad(66))*np.cos(rad(28)),-np.cos(rad(66)),np.sin(rad(66))*np.sin(rad(28)));d1=un(V3(.33,1.,.05))
    for s in s_:
        b=B();bk=1-sm(.35,.95,s);ln=-rad(3)*bk;stand(b,V3(0,PY-.004,.012*bk+.006),ln*.6,ln*1.2,-rad(3),w=.13,toe=10,z=0);d=sl(d0,d1,s);f=un(V3(-.02*s,1,.01))
        arms(b,d,f,pole=V3(1.,-.2,.35),t=OV,ext=4,prot=2-2*s,elev=14*s);FR.append(b.f);LG.append(b.log['L'])
    return fin('dbpress',FR,LG)
def _db(n,lie,lat,cau,ant):   # dumbbells over the chest: ant = the way the chest faces, cau = towards the feet
    s_=1-rep_(.05,.42,.50,.90);FR=[];LG=[];ab=rad(62);dp=rad(16);d0=un(lat*np.sin(ab)*np.cos(dp)+cau*np.cos(ab)*np.cos(dp)-ant*np.sin(dp));d1=un(V3(.33,1.,.02));up=V3(0,1,0)
    for s in s_:
        b=lie();d=sl(d0,d1,s);f=un(up+V3(-.05*(1-s)-.02*s,0,0));arms(b,d,f,pole=V3(.85,-1,.5),t=un(V3(-1,0,-.18+.14*s)),ext=4,prot=-14+4*s,elev=-2);FR.append(b.f);LG.append(b.log['L'])
    return fin(n,FR,LG)
def dbbench():
    def lie():b=B();lying(b);return b
    return _db('dbbench',lie,V3(1,0,0),V3(0,0,1),V3(0,1,0))
def incdb():
    ln=rad(-60);pel=V3(0,.545,.03)
    def lie():b=B();b.trunk(pel,ln-rad(4),ln+rad(6),ln+rad(8));A=V3(.235,AY,.44);b.leg('L',A,ry(rad(20)),V3(.35,1,.35));b.leg('R',flip(A),ry(-rad(20)),V3(-.35,1,.35));return b
    T=rx(ln+rad(6));return _db('incdb',lie,V3(1,0,0),T@V3(0,-1,0),T@V3(0,0,1))
def dip():   # hands on the bars carry the body: forearms plumb, the shoulders travel forward and down until the upper arms are level. Nothing but the hands holds the body, so its weight has to lie over them: that decides how far the trunk tips
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import gaussian_filter1d
    s_=1-rep_(.05,.44,.52,.92);FR=[];LG=[];HX=.262
    def pose(u,ln):
        P=rx(ln-rad(2)*u);T=rx(ln);c=V3(0,DY+.20,.05)
        for it in range(14):
            b=B();b.body(c-P@(C['thorax']-C['pelvis']),P,T,rx(ln*.45))
            for S in 'LR':b.fk(S,4+np.degrees(ln)*.45,62 if S=='L' else 70,30,ab=0)
            b.both(V3(HX,DY,0),V3(.22,.12,-1),t=V3(0,0,1),ext=10*u,prot=2-4*u,elev=-5*(1-u)+6*u)
            W=b.f['handL'][1];Sh=b.f['humL'][1];e=rad(8+82*u);al=rad(3)*u;dx=W[0]-Sh[0];h1=np.sqrt(max(LF**2-(dx*.42)**2,0));E=V3(W[0]-dx*.42,W[1]+h1*np.cos(al),W[2]-h1*np.sin(al));r=np.sqrt(LA**2-(dx*.58)**2)
            st=V3(Sh[0],W[1]+np.sqrt((STR*(LA+LF)-.001)**2-dx**2-.03**2),W[2]+.03);w=sm(0,.25,u);goal=st*(1-w)+V3(Sh[0],E[1]+r*np.cos(e),E[2]+r*np.sin(e))*w;er=(goal-Sh)*[0,1,1];c=c+er*.9
            if np.linalg.norm(er)<3e-4:break
        return b
    us=np.linspace(0,1,13);L=[]
    for u in us:
        g=lambda x:comA(pose(u,x))[2]-.002;a,c=rad(-6),rad(48);L.append(brentq(g,a,c,xtol=2e-3) if g(a)*g(c)<0 else (a if abs(g(a))<abs(g(c)) else c))
    lt=PchipInterpolator(us,gaussian_filter1d(np.array(L),.9,mode='nearest'));print('C dip trunk tip for the weight over the hands:',np.degrees(L).round().astype(int).tolist())
    for s in s_:b=pose(1-s,float(lt(1-s)));FR.append(b.f);LG.append(dict(b.log['L'],cz=comA(b)[2]))
    print('C dip weight centre ahead of the hands',[round(float(l['cz']),3) for l in LG[::8][:9]]);return fin('dip',FR,LG,y=DY)
def chinup():   # hanging: hands, elbows, shoulders in one plumb line, the body's weight under the bar -> the elbows are driven down until the chin is over the bar
    s_=rep_(.05,.42,.52,.94);FR=[];LG=[];GX=.190
    def pose(s,shy,shz):
        b=B();ln=-rad(2)-rad(11)*s;P=rx(ln);el=16*(1-s)-6*s;c=V3(0,shy,shz)-P@(V3(0,C['humL'][1],C['humL'][2])-C['thorax'])
        for it in range(10):
            b=B();b.body(c-P@(C['thorax']-C['pelvis']),P,P,rx(ln*.3-rad(9)*s))
            for S,k in(('L',0),('R',1)):b.fk(S,4-7*s,58+6*k,28,ab=-1.5)
            b.both(V3(GX,BY,0),V3(.30,-.6,1),t=V3(1,0,0),ext=2,prot=2-12*s,elev=el);er=(V3(0,shy,shz)-b.f['humL'][1])*[0,1,1];c=c+er
            if np.linalg.norm(er)<3e-4:break
        return b
    top=BY-.112;zt=-.180;lo=BY-.57
    for _ in range(6):b=pose(0,lo,-.012);lo+=-(STR-b.log['L']['reach'])*(LA+LF)
    print('C chinup hang shoulder',round(lo,3))
    for s in s_:b=pose(s,lo+(top-lo)*s,-.012+(zt+.012)*sm(0,.95,s));FR.append(b.f);LG.append(b.log['L'])
    return fin('chinup',FR,LG,y=BY)
def ohext():   # upper arms beside the ears and still; only the elbows open, until the arms are straight overhead
    s_=rep_(.05,.42,.50,.92);FR=[];LG=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.004,.004),rad(0),rad(-2),rad(6),w=.12,toe=9,z=0);ua=rad(10)-rad(6)*s;d=un(V3(.02,np.cos(ua),np.sin(ua)));po=V3(.16,.0,1.);f=fold(d,po,112-107*s);f=un(f+V3(-.16-.04*s,0,0));t=-un(np.cross(un(V3(1,0,0)),f))   # thumb ends point back and down behind the head: the other way round the wrist would be wrung half a turn
        def tg(Sh):W=Sh+d*LA+f*LF;W[0]=.080;return W          # two fists side by side over the middle line
        b.both(tg,(d-f)+.05*po,palm=True,t=t,ext=0,prot=0,elev=14);FR.append(b.f);LG.append(b.log['L'])
    return fin('ohext',FR,LG)
def cablefly():   # one fixed bend in the elbows; the arms close like a hug from wide open to hands together in front of the lower chest
    s_=rep_(.06,.42,.52,.92);FR=[];LG=[];BD=20
    for s in s_:
        b=B();stand(b,V3(0,PY-.010,-.025),rad(10),rad(12),rad(7),w=.13,z=0);T=b.f['thorax'][0];az=rad(-12)+rad(101)*s;dn=rad(4)+rad(17)*s          # azimuth from the side round to the front, and how far below level
        d=T@V3(np.cos(az)*np.cos(dn),-np.sin(dn),np.sin(az)*np.cos(dn));po=T@V3(np.sin(az)*.9+.25,-.55,-np.cos(az)*.9-.25);f=fold(d,po,BD);t=un(V3(-.05,1-.45*s,.15+.75*s))
        arms(b,d,f,pole=po,t=t,ext=0,prot=-8+22*s,elev=0);FR.append(b.f);LG.append(b.log['L'])
    print('C cablefly hands at the end',gripc(B.__new__(B)) if 0 else np.round(FR[58]['handL'][1],3),'shoulder',np.round(FR[58]['humL'][1],3));return fin('cablefly',FR,LG)
# ---------------------------------------------------------------- squats and pulls
def comA(b,extra=()):   # weight centre with the arms where they are
    f=b.f;mid=lambda a,c:(a+c)/2;T,c=f['thorax'];tot=.434*(mid(c,f['pelvis'][1])+T@V3(0,.08,.01))+.081*(f['head'][1]+f['head'][0]@V3(0,.1,.02));m=.515
    for S in 'LR':g=lambda n:f[n+S][1];tot=tot+.1*mid(g('thigh'),g('shank'))+.0465*mid(g('shank'),g('foot'))+.0145*mid(g('foot'),g('toe'))+.028*mid(g('hum'),g('ulna'))+.022*mid(g('ulna'),g('hand'));m+=.211
    for w,p in extra:tot=tot+w*p;m+=w
    return tot/m
_blo=None
head=lambda L:L-max(L,0)*.35 if L<rad(35) else L-rad(12.25)      # the head goes with the spine, tipped up a little
DN=sm(.04,.46,PH)*(1-sm(.52,.90,PH))
def _squat(s,L,A,t0,th1,sh1,spine=0.,sh0=2.,th0=1.,sp=1.12):   # hips lead: the thigh swings back ahead of the shin; knees go the way the toes point
    q=s;sh=rad(2)+rad(sh0-2)*(1-q)**2+rad(sh1)*q**sp;th=rad(1)+rad(th0-1)*(1-q)**2+rad(th1)*q**.97;az=t0;H=C['thighL'][0]
    b=B();K=V3(A[0]+l2*np.sin(sh)*np.sin(az),AY+l2*np.cos(sh),l2*np.sin(sh)*np.cos(az));dx=K[0]-H;r1=np.sqrt(l1*l1-dx*dx);hy=K[1]+r1*np.cos(th);hz=K[2]-r1*np.sin(th)   # knee over the line of the foot; the thigh swings back in the side view, its sideways part is given by where hip and knee are
    P=rx(L);pel=V3(0,hy,hz)-P@(V3(0,*C['thighL'][1:])-C['pelvis']);b.body(pel,P,rx(L+spine),rx(head(L)))
    po=V3(np.sin(az),0,np.cos(az));b.leg('L',A,ry(t0),po);b.leg('R',flip(A),ry(-t0),flip(po));return b
def _balance(mk,cz,s,stand_,lo=-12,hi=65,tip=30):
    c0=cz(mk(rad(stand_)));w=sm(0,.30,s);g=lambda L:cz(mk(L))-(c0 if s<1e-6 else _balance.c0)*(1-w)-MID*w
    lo=max(lo,tip*s)
    if s<1e-6:_balance.c0=c0;return rad(stand_)
    a,c=rad(lo),rad(hi);return brentq(g,a,c,xtol=1e-4) if g(a)*g(c)<0 else (a if abs(g(a))<abs(g(c)) else c)
def _leans(mk,cz,tip,stand_=2.):   # the trunk's lean for every depth, solved for balance at 25 depths and drawn through as one smooth curve
    from scipy.ndimage import gaussian_filter1d
    from scipy.interpolate import PchipInterpolator
    ss=np.linspace(0,1,25);L=[_balance(lambda L,s=s:mk(s,L),cz,s,stand_,tip=0) for s in ss];L=np.maximum(np.array(L),rad(tip)*ss);k=np.argmax(ss>=.30);L[1:k]=L[0]+(L[k]-L[0])*sm(0,1,ss[1:k]/ss[k])*.35+(L[k]-L[0])*(ss[1:k]/ss[k])*.65;L=gaussian_filter1d(np.r_[2*L[0]-L[3:0:-1],L,L[-2:-5:-1]],1.2)[3:-3];return PchipInterpolator(ss,L)
def squat():   # body weight: feet about shoulder width, hips back and down until the thighs are level, arms rise in front as the counterweight
    FR=[];LG=[];A=V3(.155,AY,0);t0=rad(17);S_=np.array(json.load(open('v31/squat_s.json')));S_=__import__('scipy.ndimage',fromlist=['x']).gaussian_filter1d(S_,2.5,mode='wrap');S_=(S_-S_.min())/np.ptp(S_)
    def mk(s,L):
        b=_squat(s,L,A,t0,88,36);T=b.f['thorax'][0];a=rad(6)+rad(80)*sm(0,.8,s);d=un(V3(.17-.03*s,-np.cos(a),np.sin(a)));po=V3(1.,-.4,-.3);f=un(fold(d,po,12)+V3(.13+.05*s,0,0));arms(b,d,f,pole=po,hand=frame(f,V3(-1.,-.9*s,0)),prot=6*s,elev=0);return b
    lt=_leans(mk,lambda b:comA(b)[2],28)
    for s in S_:
        L=float(lt(s));b=mk(s,L);FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L)))
    print('C squat lean %.0f..%.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return fin('squat',FR,LG)
def goblet():   # the weight held against the chest is the counterweight, so the hips can sink below the knees with the shins no further forward than an ankle allows
    FR=[];LG=[];A=V3(.175,AY,0);t0=rad(28)
    def mk(s,L):
        b=_squat(s,L,A,t0,93,37);T,c=b.f['thorax'];h=c+T@(V3(0,1.335,.205)-C['thorax']);b.both(h+V3(.071,-.042,0),T@V3(.30,-1.,-.05),t=un(T@V3(0,1.,float(os.environ.get('GT','-.5')))),ext=8,prot=6,elev=0);return b,h
    lt=_leans(mk,lambda q:comA(q[0],[(KB,q[1])])[2],20)
    for s in DN:
        L=float(lt(s));b,h=mk(s,L);FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L)))
    print('C goblet lean %.0f..%.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return fin('goblet',FR,LG)
def frontsquat():   # the bar first: with the elbows up the front of the shoulder swells, and the bar lies ON it, close to the throat (skin of him and of her, shirt and the bar's own radius measured: v31/fsq.py).
    # Then the hands, closed round the bar from below, then the elbows: straight ahead, as high as elbow 144, wrist 86 and an upper arm turned out no more than 75 allow (every way tried: v31/fsr.py). Solved once against the chest and carried by it.
    FR=[];LG=[];BA=[];A=V3(.175,AY,0);t0=rad(30);SK=V3(0,-.005,-.005);RK=V3(0,1.5000,0.1000)+SK;Rh=np.array([[-0.96126, 0.27564, -0.0], [0.17718, 0.61789, 0.76604], [0.21115, 0.73637, -0.64279]]);WR=V3(0.2420,1.5142,0.1809)+SK;EL=V3(0.1820,1.3211,0.3164)
    def mk(s,L,armsp=False):
        b=_squat(s,L,A,t0,88,36);T,c=b.f['thorax'];bar=c+T@(RK-C['thorax'])
        if not armsp:b.carry()
        return b,bar
    lt=_leans(mk,lambda q:q[0].com_([(BARM,q[1])])[2],10)
    for s in DN:
        L=float(lt(s));b,bar=mk(s,L,True);T,c=b.f['thorax'];Wd=c+T@(WR-C['thorax']);Ed=c+T@(EL-C['thorax'])
        b.both(Wd,lambda Sh:Ed-(Sh+Wd)/2,palm=True,hand=T@Rh,prot=26,elev=8);FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L)));BA.append(bar[1:])
    print('C frontsquat lean %.0f..%.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return fin('frontsquat',FR,LG,bar=np.round(BA,4).tolist())
def kbswing():
    _kb();smoothR('kb');return _kb()
def _kb():   # a hinge, not a squat: hips back, shins plumb, back flat; the arms are a rope between shoulders and bell
    s_=np.sin(np.pi*PH)**2;FR=[];LG=[];A=V3(.185,AY,0);t0=rad(8)
    for i_,s in enumerate(s_):
        h=1-s;h=h*h*(3-2*h);L=rad(-2)+rad(64)*h;kn=rad(2)+rad(28)*h;sh=rad(1)+rad(5)*h;hy,hz=hips(kn-sh,sh,t0);b=B();P=rx(L);b.body(V3(0,hy,hz)-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,rx(L+rad(2)*h),rx(L-rad(16)*h))
        b.leg('L',A,ry(t0),V3(.18,0,1.));b.leg('R',flip(A),ry(-t0),V3(-.18,0,1.))
        a0=rad(-57);a=a0+(rad(88)-a0)*s;d=V3(0,-np.cos(a),np.sin(a))
        def tg(Sh,R):W=Sh+d*R;W[0]=.056;return Sh+un(W-Sh)*R
        for S in 'LR':reachto(b,S,tg,V3(.6,-s-.1,-(1-s)-.15),t=OV,ext=0,prot=8,elev=0,key='kb',i=i_)
        FR.append(b.f);LG.append(b.log['L'])
    print('C kbswing back: wrist',FR[0]['handL'][1].round(3),'hip',FR[0]['thighL'][1].round(3),'knee',FR[0]['shankL'][1].round(3));return fin('kbswing',FR,LG)
def _pull(name,A,t0,gx,KB0,KBK,ZL,ZT,ylo=PLATE,kbtop=3.):
    """A bar from the floor. Given: how far the knees are bent for each height of the bar. Everything else follows: the back is one rod, the arms hang straight, the hips sit as far back as keeps body and bar over the middle of the foot,
    unless the shins (or, passing them, the knees) would then stand in the bar's way - in that case the hips go back until they clear it."""
    from scipy.interpolate import PchipInterpolator
    s_=sm(.04,.44,PH)*(1-sm(.52,.92,PH));hx=C['thighL'][0];KY=AY+l2;po=V3(np.sin(t0),0,np.cos(t0));dx=A[0]-hx;D=lambda kb:np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(rad(kb)))
    b=B();b.trunk(V3(0,.89,0),0,0,0);b.both(V3(gx,b.sh('L')[1]-.585,ZT),V3(.25,.2,-1.),t=OV,ext=0,prot=0,elev=-3);Rg=np.linalg.norm(gripc(b)-b.f['humL'][1])+(STR-b.log['L']['reach'])*(LA+LF)
    def mk(kb,hz,L):
        b=B();P=rx(L);hy=AY+np.sqrt(max(D(kb)**2-dx*dx-hz*hz,.01));b.body(V3(0,hy,hz)-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,rx(L),rx(head(L)));b.leg('L',A,ry(t0),po);b.leg('R',flip(A),ry(-t0),flip(po));return b
    def lean(kb,hz,yb,zb,R):
        g=lambda L:np.linalg.norm(V3(gx,yb,zb)-mk(kb,hz,L).shoulder('L',14+max(np.degrees(L),0)*.95,3,-3))-R
        a,c=rad(-3),rad(86);ga,gc=g(a),g(c);return a if ga<0 else c if gc>0 else brentq(g,a,c,xtol=2e-4)
    top=mk(kbtop,-.022,rad(1));Sh=top.shoulder('L',12,3,-3);Y1=Sh[1]-np.sqrt(Rg**2-(Sh[0]-gx)**2-(Sh[2]-ZT)**2);BZ=lambda y:ZL+(ZT-ZL)*sm(KY+.02,Y1-.02,y)
    kbf=PchipInterpolator(([ylo,(ylo+KY)/2,KY+.03,(KY+Y1)/2,Y1] if ylo<KY-.12 else [ylo,ylo+.05,KY+.06,(KY+Y1)/2+.02,Y1]),[KB0,(KB0+KBK)/2+2*(ylo<KY-.12),KBK,KBK*.62+kbtop*.38,kbtop])
    def kzmax(y):   # how far ahead of the ankle the knee joint may stand with the bar at this height
        z=BZ(y)-BR-.008;fr=max((min(y,KY)-AY)/l2,.2);lo=(z-float(np.interp(fr,[.2,.4,.75,1.],[.030,.034,.046,.058])))/fr;return lo+.10*sm(KY+.05,KY+.20,y)
    ys=np.linspace(ylo,Y1,25);T_=[]
    for y in ys:
        kb=float(kbf(y));zb=BZ(y)
        def com(hz):L=lean(kb,hz,y,zb,Rg);return mk(kb,hz,L).com_([(BARM,V3(0,y,zb))])[2]-MID
        zs=np.linspace(-.42,.02,12);v=[com(z) for z in zs];q=[k for k in range(11) if v[k]*v[k+1]<=0];hz=brentq(com,zs[q[-1]],zs[q[-1]+1],xtol=5e-4) if q else zs[int(np.argmin(np.abs(v)))]
        kz=lambda h:mk(kb,h,0.).f['shankL'][1][2]-kzmax(y);hit=0
        if kz(hz)>0:hit=1;hz=brentq(kz,-.50,hz,xtol=5e-4) if kz(-.50)<0 else hz
        T_.append((hz,hit))
    from scipy.ndimage import gaussian_filter1d
    hzs=gaussian_filter1d(np.array([t[0] for t in T_]),1.3,mode='nearest');w=np.linspace(1,0,25)**3;hzs[-1]=-.022 if abs(hzs[-1]+.022)<.05 else hzs[-1];hf=PchipInterpolator(ys,hzs)
    print('C %s table: bar height, knee bend, hips back (held by the shin)'%name,[(round(y,2),round(float(kbf(y))),round(float(h),2),t[1]) for y,h,t in list(zip(ys,hzs,T_))[::3]])
    yq=np.linspace(ylo,Y1,45);LT=[];R=Rg
    for y in yq[::-1]:
        kb=float(kbf(y));hz=float(hf(y));zb=BZ(y)
        for _ in range(9):
            L=lean(kb,hz,y,zb,R);b=mk(kb,hz,L);b.both(V3(gx,y,zb),V3(.25,.2,-1.),t=OV,ext=0,prot=3,elev=-3);e=STR-.006-b.log['L']['reach'];R+=e*(LA+LF)*.7
            if abs(e)<2e-4:break
        LT.append(L)
    lt=PchipInterpolator(yq,gaussian_filter1d(np.array(LT[::-1]),float(os.environ.get('LTS','.8')),mode='nearest'));FR=[];LG=[];BA=[]
    for s in s_:
        yb=Y1+(ylo-Y1)*s;kb=float(kbf(yb));hz=float(hf(yb));zb=BZ(yb);L=float(lt(yb));b=mk(kb,hz,L);b.both(V3(gx,yb,zb),V3(.25,.2,-1.),t=OV,ext=0,prot=3,elev=-3)
        FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L),hz=hz,cz=comA(b,[(BARM,V3(0,yb,zb))])[2]));BA.append([yb,zb])
    if os.environ.get('RDBG'):print('C reach',[(round(q[0],2),round(l['elbow'])) for q,l in list(zip(BA,LG))[:60:3]])
    print('C '+name+' lean, hips z, weight centre z:',[(round(float(l['lean'])),round(l['hz'],2),round(float(l['cz']),3)) for l in LG[::6][:11]]);return fin(name,FR,LG,bar=np.round(BA,4).tolist())
def sumo():return _pull('sumo',V3(.350,AY,0),rad(44),.185,float(os.environ.get('SUKB','94')),float(os.environ.get('SUKK','34')),.078,.112)
def deadlift():return _pull('deadlift',V3(.105,AY,0),rad(8),.225,float(os.environ.get('DLKB','74')),float(os.environ.get('DLKK','26')),.080,.108)
# ---------------------------------------------------------------- core
def _spread(b,S,s,d1,rest,po1,hrest,h1,**k):   # an arm that goes from its support to straight out along d1; it opens straight as soon as it leaves the floor
    T=b.f['thorax'][0];g=1 if S=='L' else -1
    def tg(Sh):W1=Sh+un(d1)*STR*(LA+LF);return rest*(1-s)+W1*s
    b.reach(S,tg,po1,palm=True,hand=slerp(hrest,h1,s),**k)
def birddog():
    _bd();smoothR('bd');return _bd()
def _bd():   # on hands and knees; one arm and the other leg go out until arm, trunk and leg are one level line
    a,c=alt();FR=[];LG=[];ky=.052;P=rx(rad(80.5));H=V3(0,ky+l1*.9995,0);Hr=frame(V3(0,0,1),V3(0,-1,0));AZ=None
    for i in range(N):
        b=B();rl=rad(1.5)*(c[i]-a[i]);pel=H-P@(V3(0,*C['thighL'][1:])-C['pelvis']);b.body(pel,rz(rl)@P,rz(rl)@rx(rad(80)),rx(rad(68)))
        for S,s in(('R',a[i]),('L',c[i])):b.fk(S,0+89*s,93-90*s,49-39*s,ab=0,toe=rx(rad(142-39*s+26*(1-s))))
        for S,s in(('L',a[i]),('R',c[i])):
            S0=b.sh('L');rest=V3(.166,PALM-.004,S0[2]+.012);u=float(sm(0,1,s));an=u*rad(92)   # swings forward and up under the shoulder, straight all the way
            d1=V3(.03,-np.cos(an),np.sin(an))
            def tg(Sh,R,an=an,rest=rest,u=u):v0=un(rest-Sh);v=Ro.from_rotvec(V3(-1,0,0)*an).as_matrix()@v0;v=un(v*[1-.8*u,1,1]);W=Sh+v*R;m=min(1,u*5);return (Sh+v*np.linalg.norm(rest-Sh))*(1-m)+W*m
            reachto(b,S,tg,V3(1,-.35*u,-.6*(1-u)-.05),hand=slerp(Hr,frame(V3(0,.03,1),V3(-.75,-1,0)),u),prot=8+6*u,elev=10*u,key='bd',i=i) if u>.02 or ('bd',S,'use') in RT else (b.reach(S,lambda Sh:tg(Sh,.512),V3(1,0,-.65),palm=True,hand=Hr,prot=8,elev=0),RT.setdefault(('bd',S),[]).append(.512))
        FR.append(b.f);LG.append(b.log['L'])
    rep('birddog',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
def deadbug():   # on the back, arms straight up, hips and knees square; the low back stays on the floor while the opposite arm and leg go down, both nearly straight
    a,c=alt();FR=[];LG=[]
    for i in range(N):
        b=B()
        def legs():
            for S,s in(('R',a[i]),('L',c[i])):b.fk(S,-180+86*s,88-84*s,8+10*s,ab=1)
        supine(b,rx(rad(-93)),rx(rad(-87)),rx(rad(-82)),-.10,legs)
        for S,s in(('L',a[i]),('R',c[i])):
            an=rad(2)+rad(77)*s;d=un(V3(.02,np.cos(an),-np.sin(an)));po=V3(1,-.2*s,.5);f=fold(d,po,2);arm(b,S,d,f,pole=po,hand=frame(f,V3(-1,0,0)),prot=8-4*s,elev=16*s)
        FR.append(b.f);LG.append(b.log['L'])
    rep('deadbug',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
def abwheel():   # wheel under the shoulders, arms plumb -> the body opens at hips and shoulders until knees, hips and shoulders are nearly one line, arms straight ahead of it
    s_=rep_(.05,.44,.52,.94);FR=[];LG=[];BA=[];K=V3(.105,.052,0)
    for s in s_:
        ph=rad(2)+rad(72)*s;hb=rad(62)-rad(53)*s;ln=ph+hb;b=B();H=K+V3(0,np.cos(ph),np.sin(ph))*l1;P=rx(ln-rad(4)*(1-s));T=rx(ln+rad(4)*(1-s));pel=V3(0,H[1],H[2])-P@(V3(0,*C['thighL'][1:])-C['pelvis']);b.body(pel,P,T,rx(ln-rad(10)))
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(K+V3(-.01,.012,-l2*.999)),rx(rad(142)),g(V3(.03,-1,.5)),toe=rx(rad(160)))
        R=.585
        for _ in range(5):
            tg=lambda S0:V3(.125,WR,S0[2]+np.sqrt(max(R**2-(S0[1]-WR)**2-(.125-S0[0])**2,1e-6)));_,p=b.both(tg,V3(1,.15,-.35),t=OV,ext=4,prot=8,elev=4+12*s);e=STR-b.log['L']['reach'];R+=e*(LA+LF)
            if abs(e)<5e-4:break
        FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    print('C abwheel wheel %.2f..%.2f, shoulders at the end %s hips %s'%(min(q[1] for q in BA),max(q[1] for q in BA),FR[57]['humL'][1].round(3),FR[57]['thighL'][1].round(3)));rep('abwheel',FR,LG);lift(FR,MAT);BA=np.array(BA)+[MAT,0];return dict(frames=pack(FR),bar=BA.round(4).tolist()),FR
def climber():   # high plank: arms straight and plumb, heels, hips and shoulders one line. A thigh is as long as the hip is high there, so to come through the hips ride a few centimetres above the line and the knee passes a little outward; no more than that
    FR=[];LG=[];Rh=frame(V3(0,0,1),V3(0,-1,0));tf=C['toeL']-C['footL'];UPH=float(os.environ.get('CLUP','.035'))
    kick=lambda u:sm(.01,.47,u)*(1-sm(.53,.99,u));a=np.where(PH<.5,kick(PH*2),0);c=np.roll(a,N//2)
    def make(th,dr,tr):
        b=B();A,Rf=prone(b,th,curve=0);P=rx(np.pi/2-tr);H=V3(0,*b.hip('L')[1:])+V3(0,dr,0);d=H-V3(0,A[1],A[2]);r=np.linalg.norm(d);mx=(l1+l2)*.9985
        if r>mx:H=V3(0,A[1],A[2])+d/r*mx
        b.body(H-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,rx(np.pi/2-tr),rx(np.pi/2-tr-rad(16)));return b,A,Rf
    SHY=PALM+.500+float(os.environ.get('CLS','.034'))
    def line(th):   # trunk goes on in the line of the legs
        return make(th,0.,th)[0].sh('L')[1]-SHY
    th0=brentq(line,rad(8),rad(35));print('C climber plank line %.1f deg'%np.degrees(th0));HZ=make(th0,0.,th0)[0].sh('L')[2]
    for i in range(N):
        up=UPH*(1-(1-a[i])*(1-c[i]));tr=brentq(lambda t:make(th0,up,t)[0].sh('L')[1]-SHY,rad(-20),rad(45));b,A,Rf=make(th0,up,tr);H=b.hip('L')
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(A),Rf,g(V3(.05,-.35,.15)),toe=rx(rad(6)))
        for S,s,g in(('L',a[i],lambda v:v),('R',c[i],flip)):
            if s>1e-4:
                hf=rad(4)+rad(108)*s;kn0=rad(5)+rad(118)*np.sin(np.pi/2*min(1,s/.8))**2;ab=20*np.sin(np.pi*min(1,s*1.1))**2;ta=np.degrees(np.pi/2-tr-hf);w=float(np.sin(np.pi/2*min(1,s/.8))**2);wt=s*s*(3-2*s)
                def free(kn):   # leg from hip bend and knee bend, eased in from the planted foot
                    b.fk(S,ta,np.degrees(kn),20,ab=ab);Af,Rf_=b.f['foot'+S][1],b.f['foot'+S][0];sg=1 if S=='L' else -1;po=(rz(rad(ab)*sg)@rx(rad(ta)+kn/2)@V3(0,0,1))*w+g(V3(.05,-.35,.15))*(1-w)
                    b.leg(S,g(A)*(1-w)+Af*w,slerp(Rf,Rf_,w),po,toe=slerp(rx(rad(6)),slerp(Rf,Rf_,w),wt));return footlow(b,S)
                y0=free(kn0);need=.004+.012*w
                if y0<need:
                    q=lambda k:free(k)-need;kn0=brentq(q,kn0,rad(150),xtol=2e-3) if q(rad(150))>0 else rad(150);free(kn0)
        b.both(V3(.185,PALM-.004,HZ),V3(1,.1,-.6),hand=Rh,palm=True,prot=12,elev=0);FR.append(b.f);LG.append(b.log['L'])
    kn=[f['shankL'][1] for f in FR];print('C climber lowest knee joint %.3f, step %.1f mm'%(min(k[1] for k in kn),1e3*max(np.linalg.norm(np.diff(np.array(kn),axis=0),axis=1))));rep('climber',FR,LG);lift(FR,MAT);return dict(frames=pack(FR)),FR
ALL=[]
if __name__=='__main__':
    for n in sys.argv[1:]:
        try:d,FR=globals()[n]();json.dump(d,open('v31/mov/%s.json'%n,'w'),separators=(',',':'))
        except Exception as e:import traceback;print(n,'FAILED');traceback.print_exc()
