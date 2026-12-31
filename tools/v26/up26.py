# Yoga, first try (2026-12-31): six poses, each as stand or lie -> into the pose -> hold -> back. python v26/up26.py [name ...] -> v26/mov/<name>.json
# Joint angles are our own, set from how each pose is taught (front knee over the ankle, back leg straight, arms in line with the trunk ...) and checked beside Booca All Sports' and Karada Pose's versions; none of their data is used.
# Same solver as the gym movements (v21/up21.py): feet and hands are placed, knees and elbows follow.
import sys,os;sys.path[:0]=['v21','v14','v11','.']
from up21 import *
HOLD=sm(.05,.30,PH)*(1-sm(.70,.95,PH))     # 0 standing, 1 in the pose
RA=(LA+LF)*float(os.environ.get("YRA",".992"))
def _arm(b,S,d,pole,hand,prot,elev,ra=None):   # a straight arm along d from where the shoulder joint really is (it rides up as the arm is raised, so the target is found in a few passes)
    Sh=b.sh(S)
    for _ in range(4):b.one(S,Sh+d*(ra or RA),pole,hand=hand,palm=True,prot=prot,elev=elev);Sh=b.f['hum'+S][1]
# the elbows point out and a little forward, as at the top of an overhead press. Pointing out and back (first version) turned the upper arm 90 degrees further in the shoulder: the skin on top of the shoulder folded into a pit, plain to see on the woman's fitted top
def arms_up(b,a,spread=0.):   # both arms swung forward and up by a (radians from hanging), kept in line with the chest; palms face each other
    T=b.f['thorax'][0]
    for S,sg in(('L',1),('R',-1)):d=T@un(V3(sg*spread*np.sin(a/2)**2,-np.cos(a),np.sin(a)));_arm(b,S,d,T@V3(sg*float(os.environ.get('YPX','.8')),float(os.environ.get('YPY','-.2')),float(os.environ.get('YPZ','.6'))),frame(d,T@V3(-sg,0,0)),float(os.environ.get('YPROT','0')),float(os.environ.get('YEL','8'))*np.sin(a/2)**2)
def arms_side(b,a):   # both arms lifted out to the side by a; palms turn down as they come level
    T=b.f['thorax'][0]
    for S,sg in(('L',1),('R',-1)):d=T@V3(sg*np.sin(a),-np.cos(a),0.);n=T@V3(-sg*np.cos(a),-np.sin(a),0.);_arm(b,S,d,T@V3(sg*.2,-.3,-1.),frame(d,n),0,4*np.sin(a))
def chair():   # feet hip-width, knees bend to about 65 degrees, hips back, chest forward, arms up beside the ears
    FR=[];LG=[];A=V3(.09,AY,0);t0=rad(5)
    def make(s,lean):
        th=rad(1)+rad(float(os.environ.get('CHTH','50')))*s;sh=rad(5)+rad(float(os.environ.get('CHSH','32')))*s;hy=AY+l2*np.cos(sh)+l1*np.cos(th)-.004;hz=l2*np.sin(sh)-l1*np.sin(th);b=B();b.trunk(V3(0,hy,hz),lean*.85,lean,lean*.55);b.leg('L',A,ry(t0),V3(.12,0,1.));b.leg('R',flip(A),ry(-t0),V3(-.12,0,1.));return b
    for s in HOLD:
        L=brentq(lambda x:make(s,x).com_()[2]-(.055+float(os.environ.get('CHCZ','.008'))*s),-rad(10),rad(70));b=make(s,L);arms_up(b,rad(4)+rad(float(os.environ.get("YUP","172"))-4)*s);b.log['L']['lean']=np.degrees(L);FR.append(b.f);LG.append(b.log['L'])
    rep('chair',FR,LG,'trunk %.0f..%.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return dict(frames=pack(FR)),FR
def tree():   # weight on the right leg, the pelvis moves over that foot; the left sole climbs to the inside of the right thigh, toes down, knee out; palms together at the chest
    FR=[];LG=[];R0=ry(rad(8));KF=rad(float(os.environ.get('TRKNEE','152')));dmin=np.sqrt(l1*l1+l2*l2-2*l1*l2*np.cos(np.pi-KF));RIN=lambda y:float(np.interp(y,[.50,.55,.60,.65],[.051,.061,.071,.080]))
    FX_=-.105;Ar=V3(FX_,AY,0)
    def make(s,sx):
        b=B();b.trunk(V3(sx,PY-.004,-.004),0,rad(1),0);b.leg('R',Ar,ry(-rad(8)),V3(-.05,0,1.));return b
    def com(s,sx,A=None,Rf=None,po=None):
        b=make(s,sx);b.leg('L',V3(.105,AY,0),R0,V3(.05,0,1.)) if A is None else b.leg('L',A,Rf,po);return b
    for s in HOLD:
        w=sm(0,.5,s);u=sm(.18,1,s);sx=0.
        for _ in range(3):   # where the pelvis has to be for the weight to sit over the right foot, given where the left leg now is
            b=make(s,sx);H=b.hip('R');K=b.f['shankR'][1];Hl=b.hip('L')
            xin=lambda y:H[0]+(K[0]-H[0])*(H[1]-y)/(H[1]-K[1])+RIN(y)
            # the ankle ends as high as the knee can fold (KF), below the left hip; the sole lies on the thigh, so the ankle joint stands one sole-thickness off its skin
            ya=Hl[1]-.19
            for _ in range(6):ax=xin(ya-.05)+AY-.008;ya=Hl[1]-np.sqrt(max(dmin**2-(ax-Hl[0])**2-.03**2,1e-4))
            A1=V3(ax,ya,.030);A=V3(.105,AY,0)*(1-u)+A1*u+V3(.10,0,.10)*np.sin(np.pi*u)
            tl=np.arctan2(xin(ya+.04)-xin(ya-.16),.20);Rt=rz(-tl)@np.array([[0,1,0],[0,0,-1],[-1,0,0.]])   # sole against the thigh, toes down, following the thigh's own slope
            po=un(V3(.05+1.0*u,.0,1.-.80*u));Rf=slerp(R0,Rt,u);b.leg('L',A,Rf,po)
            sx=brentq(lambda x:com(s,x,A+V3(x-sx,0,0),Rf,po).com_()[0]-(FX_+float(os.environ.get("TRCX",".030")))*w,-.22,.05)
        b=make(s,sx);b.leg('L',A,Rf,po);T,c=b.f['thorax']
        wv=sm(.15,1,s);f=un(V3(0,-1+2*wv,.25*(1-wv)))
        for S,sg in(('L',1),('R',-1)):   # palms meet on the middle line of the chest, fingers up
            h0=b.sh(S)+V3(sg*.075,-RA*.97,.03);h1=c+T@(V3(sg*.031,1.262,.175)-C['thorax']);p=h0*(1-wv)+h1*wv+V3(sg*.05,0,.10)*np.sin(np.pi*wv);n=V3(-sg,0,0)
            wo=sm(.10,.85,wv);b.one(S,p,un(V3(sg*.2,-.3,-1.))*(1-wo)+un(V3(sg*1.,-.9,-.1))*wo,hand=frame(f,un(n-f*(n@f))),palm=True,prot=0,elev=0)
        b.log['L'].update(sx=sx*1e3,ya=ya);FR.append(b.f);LG.append(b.log['L'])
    # built standing on the right leg, shown standing on the left: the page gives its numbers for the left side and scales the right (solo), so the working leg has to be the left one
    Mx=np.diag([-1.,1,1]);sw=lambda k:k[:-1]+'RL'['LR'.index(k[-1])] if k[-1] in 'LR' else k;FR=[{sw(k):(Mx@a@Mx,p*[-1,1,1]) for k,(a,p) in f.items()} for f in FR]
    rep('tree',FR,LG,'pelvis moves %.0f mm, ankle up to %.3f'%(LG[60]['sx'],LG[60]['ya']));return dict(frames=pack(FR)),FR
def warrior2():   # feet 1.19 m apart on a line; the left foot points along it, the left knee bends over its ankle, the right leg stays straight; arms level, head turned to the left hand
    FR=[];LG=[];X=.593;LL=(l1+l2)*.992;hw=C['thighL'][0];dy=C['thighL'][1]-C['pelvis'][1]
    for s in HOLD:
        hip=.708-.106*s;x0=-(X-hw)+np.sqrt(LL**2-(hip-AY)**2)-(LL-0.800)*0;x0=max(x0,0.)*1.0;b=B();b.trunk(V3(x0,hip-dy,0),0,0,0)
        b.leg('L',V3(X,AY,0),ry(rad(8+82*sm(0,.5,s))),V3(1.,1.2,.05));b.leg('R',V3(-X,AY,0),ry(rad(-8+18*sm(0,.5,s))),V3(-.3,.2,1.))
        H,p=b.f['head'];b.f['head']=(ry(rad(72)*sm(.3,1,s))@H,p);arms_side(b,rad(6)+rad(84)*sm(0,.9,s));FR.append(b.f);LG.append(b.log['L'])
    rep('warrior2',FR,LG);return dict(frames=pack(FR)),FR
def warrior1():   # a long stride: left foot forward, knee over the ankle; right leg straight behind with the foot turned out; hips to the front, arms up
    FR=[];LG=[];LL=(l1+l2)*.992;dy=C['thighL'][1]-C['pelvis'][1];ZF,ZB=.40,-.50
    for s in HOLD:
        hip=.762-.115*s;zb=np.sqrt(LL**2-(hip-AY)**2);hz=ZB+zb;tl=rad(7)*s;b=B();b.trunk(V3(0,hip-dy,hz-C['thighL'][2]+C['pelvis'][2]),tl,tl-rad(9)*s,-rad(6)*s)
        b.leg('L',V3(.10,AY,ZF),ry(rad(4)),V3(.02,.6,1.));b.leg('R',V3(-.10,AY,ZB),ry(-rad(8+34*sm(0,.5,s))),V3(-.15,.1,1.));arms_up(b,rad(4)+rad(float(os.environ.get("YUP","172"))-4)*s);FR.append(b.f);LG.append(b.log['L'])
    rep('warrior1',FR,LG);return dict(frames=pack(FR)),FR
def downdog():   # from a high plank: hands and the balls of the feet stay where they are, the hips go up and back until arms and back are one line
    FR=[];LG=[];Rhand=np.stack([V3(-1,0,0),V3(0,0,-1),V3(0,-1,0)],1);ball=V3(.085,.030,0)
    def make(th,tr,hd=0):
        b=B();A,Rf=prone(b,th,curve=0);P=rx(np.pi/2-tr+rad(3));H=V3(0,*b.hip('L')[1:]);b.body(H-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,rx(np.pi/2-tr),rx(np.pi/2-tr-rad(hd)));return b,A,Rf
    # it starts in the plank of the push-up: shoulders 55.6 cm up, where straight arms just reach the floor
    th0=brentq(lambda t:make(t,t)[0].sh('L')[1]-.556,rad(8),rad(40));b0,_,_=make(th0,th0);HZ=b0.shoulder('L',85,4,0)[2]-.045;W=V3(.20,PALM-.004,HZ);Wp=W+V3(0,.03,0);sj=lambda b,s:b.shoulder('L',85+85*s,-6+10*s,6*s)   # the shoulder joint rides up towards the ear as the arm goes overhead: about 6 cm more reach
    R0=np.linalg.norm(sj(b0,0)-Wp);print('C downdog: hands %.2f m ahead of the toes, shoulder to hand in the plank %.3f'%(HZ,R0))
    def put(b,s):b.log={'L':{},'R':{}};b.both(W,V3(.8,.2,-1),hand=Rhand,palm=True,prot=-6+10*s,elev=6*s);return b.log['L']
    def TR(th,s):   # the trunk angle at which straight arms (98.5 % of their length) just reach the hands; of the two answers the one with the shoulders nearer the hands
        f=lambda t:(lambda l:l['reach']-float(os.environ.get('DDR','.993'))+l['gap']*.01)(put(make(th,t)[0],s));ts=np.radians(np.arange(-70,61,5.));v=[f(t) for t in ts];k=[q for q in range(len(ts)-1) if v[q]<=0<v[q+1]]
        return brentq(f,ts[k[-1]],ts[k[-1]+1],xtol=1e-4) if k else ts[int(np.argmin(v))]
    for s in HOLD:
        th=th0+rad(float(os.environ.get('DDTH','33')))*s;tr=TR(th,s);b,A,Rf=make(th,tr,hd=18*(1-s)-6*s)
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(A),Rf,g(V3(.03,-1,.15)) if s<.3 else g(V3(.03,.2,1.)),toe=rx(rad(6)))
        put(b,s);b.log['L']['lean']=np.degrees(tr);FR.append(b.f);LG.append(b.log['L'])
    rep('downdog',FR,LG,'trunk above level %.0f..%.0f, legs from %.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG),np.degrees(th0)));return dict(frames=pack(FR)),FR
def cobra():   # lying face down, hands beside the chest; the chest comes up by bending the back, hips and legs stay on the floor
    FR=[];LG=[];Rhand=np.stack([V3(-1,0,0),V3(0,0,-1),V3(0,-1,0)],1)
    def make(s):
        b=B();ex=rad(36)*s;P=rx(np.pi/2-rad(4)*s);Tm=rx(np.pi/2-ex);Hm=rx(np.pi/2-ex-rad(14)-rad(16)*s);b.body(V3(0,.12,0),P,Tm,Hm)
        for S in 'LR':b.fk(S,90+2*s,0,76)
        b.carry(20);return b
    y0=low(make(0),sel=lambda y:y>.2)
    for s in HOLD:
        b=make(s);dy=-low(b,sel=lambda y:y>.2)-.004
        for k in list(b.f):R_,p_=b.f[k];b.f[k]=(R_,p_+V3(0,dy,0))
        Sh=b.sh('L');W=V3(.205,PALM-.004,make(0).sh('L')[2]-.10);b.both(W,V3(-.2,1.,-.7),hand=Rhand,palm=True,prot=-8,elev=0);b.log['L']['lean']=36*s;FR.append(b.f);LG.append(b.log['L'])
    rep('cobra',FR,LG);return dict(frames=pack(FR)),FR
ALL6='chair tree warrior2 warrior1 downdog cobra'.split()
if __name__=='__main__':
    for n in sys.argv[1:] or ALL6:
        d,FR=globals()[n]();lift(FR,MAT);d['frames']=pack(FR);json.dump(d,open('v26/mov/%s.json'%n,'w'),separators=(',',':'));v=skinned(FR[60]);print('          %s: lowest skin at the hold %.0f mm, bones %d'%(n,v[:,1].min()*1e3,len(d['frames'])))
