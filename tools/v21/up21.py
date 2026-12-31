import os
# eight more movements: front squat, Bulgarian split squat, conventional deadlift, kettlebell swing, cable fly, straight-arm pulldown, dumbbell shoulder press, lying triceps extension.
# Joint paths are our own estimate from how each exercise is normally coached; solved as before: feet planted, hands on the bar or handle, elbows as hinges, the weight centre over the feet where a bar is carried.
import sys;sys.path[:0]=['v14','v11','.']
from up14 import *
from scipy.optimize import brentq
BARM=60/75;BR=.014;PLATE=.225;TOP=.4475
def hips(th,sh,t0=0.):   # hip joint over a planted foot: th = thigh back from upright, sh = shin forward
    return AY+l2*np.cos(sh)+l1*np.cos(th)-.004,l2*np.sin(sh)*np.cos(t0)-l1*np.sin(th)*.955
def frontsquat():   # bar on the front of the shoulders, elbows high; the trunk stays more upright than with the bar on the back
    s_=sm(.04,.46,PH)*(1-sm(.52,.90,PH));FR=[];LG=[];BA=[];A=V3(.135,AY,0);t0=rad(17)
    def make(s,lean):
        hy,hz=hips(rad(1)+rad(82)*s,rad(6)+rad(27)*s,t0);b=B();b.trunk(V3(0,hy,hz),lean*.9,lean+rad(2),lean*.3-rad(3));b.leg('L',A,ry(t0),V3(.36,0,1.));b.leg('R',flip(A),ry(-t0),V3(-.36,0,1.))
        T,c=b.f['thorax'];return b,c+T@(V3(0,1.432,.088)-C['thorax'])
    f_=un(V3(0.,-.1736,-.9848));x_=Ro.from_rotvec(f_*rad(float(os.environ.get('FSROLL',60)))).as_matrix()@V3(-1,0,0);x_=un(x_-(x_@f_)*f_);Rh0=np.stack([x_,-f_,np.cross(x_,-f_)],1)   # (older rack frame, kept for FSYAW=off: the hand rolled 60 degrees about its fingers, which let the bar run through the palm)
    for s in s_:
        L=brentq(lambda x:(lambda q:q[0].com_([(BARM,q[1])])[2]-.045)(make(s,x)),-rad(12),rad(70));b,bar=make(s,L)
        T=b.f['thorax'][0];EX=os.environ.get('FSEXT')
        if EX:b.both(V3(float(os.environ.get('FSGX',.31)),bar[1],bar[2]),T@V3(*[float(v) for v in os.environ.get('FSPOLE','.34,-.40,1.').split(',')]),t=V3(-1,0,0),ext=float(EX),prot=20,elev=10)
        elif os.environ.get('FSYAW','off')!='off':
            # palm up, fingers back, and the hand turned in its own plane so the wrist is not bent sideways: the bar then lies slanting across the palm
            ps=rad(float(os.environ.get('FSYAW','-40')));fb=un(V3(0.,float(os.environ.get('FSDROP',-.17)),-1.));x0=V3(-1,0,0);z0=np.cross(x0,-fb);Rz=Ro.from_rotvec(z0*ps).as_matrix();Rh1=Rz@np.stack([x0,-fb,z0],1)
            b.both(V3(float(os.environ.get('FSGX',.31)),bar[1],bar[2])-T@(Rh1@GRIP),T@V3(.34,-.40,1.),hand=T@Rh1,palm=True,prot=20,elev=10)
        else:b.both(V3(.31,bar[1],bar[2])-T@(Rh0@GRIP),T@V3(.34,-.40,1.),hand=T@Rh0,palm=True,prot=20,elev=10)
        if os.environ.get('FSHAND','1')!='0':
            # the arm stays as it was (the shirt run depends on it); only the hand turns at the wrist, until the bar lies in the palm: its palm side has no part along the bar, and the grip point sits on the bar
            # the forearm may turn about its own length too (short sleeves: the shirt does not feel it), so the wrist itself is left with little twist
            for S,sx in(('L',1),('R',-1)):
                Mx=np.diag([sx,1.,1.]);Rw,Wp=b.f['hand'+S];Ru=Mx@b.f['ulna'+S][0]@Mx;rl=b.f['rad'+S][1]*[sx,1,1];gy,gz=GRIP[1],GRIP[2];best=None
                for pr in np.radians(np.arange(-8,173,3.)):
                    Rr=Ru@Ro.from_rotvec(FA*pr).as_matrix();Wl=rl+Rr@(C['handL']-C['radL']);by,bz=bar[1]-Wl[1],bar[2]-Wl[2];st=min(np.sqrt(max(by*by+bz*bz-gz*gz,0))/abs(gy),1.)
                    for th in(np.arcsin(st),np.pi-np.arcsin(st),-np.arcsin(st),-np.pi+np.arcsin(st)):
                        ph=np.arctan2(bz,by)-np.arctan2(gy*np.sin(th),gz);zh=V3(0,np.cos(ph),np.sin(ph));yh=np.cos(th)*V3(1,0,0)+np.sin(th)*V3(0,-np.sin(ph),np.cos(ph));Rn=np.stack([np.cross(yh,zh),yh,zh],1)
                        rel=Ro.from_matrix(Rr.T@Rn).as_rotvec(degrees=True);c_=abs(rel[0])+1.6*abs(rel[2])+2.*abs(rel[1])
                        if best is None or c_<best[0]:best=(c_,Rn,rel,Rr,Wl,pr)
                c_,Rn,rel,Rr,Wl,pr=best;b.f['rad'+S]=(Mx@Rr@Mx,b.f['rad'+S][1]);b.f['hand'+S]=(Mx@Rn@Mx,Wl*[sx,1,1]);b.log[S].update(wflex=rel[0],wdev=rel[2],wtw=rel[1],pron=np.degrees(pr))
                if S=='L' and len(FR) in(0,60):print('   frame',len(FR),'grip point off the bar mm',np.round(((Wl+Rn@GRIP)[1:]-bar[1:])*1e3,1),'wrist bend, twist, side',np.round(rel,0),'forearm turn',round(np.degrees(pr)),'bar along the hand',np.round(Rn.T@V3(1,0,0),2),'wrist moved mm',np.round((Wl-Wp*[sx,1,1])*1e3,1))
        FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L)));BA.append(bar[1:])
    h=FR[60]['handL'][0];e=FR[60]['ulnaL'][1];w_=FR[60]['handL'][1];print('   hand: knuckle line',np.round(h[:,0],2),'fingers',np.round(-h[:,1],2),'palm faces',np.round(h[:,2],2),'| elbow',np.round(e,3),'wrist',np.round(w_,3),'shoulder',np.round(FR[60]['humL'][1],3),'| wflex %.0f wdev %.0f wtw %.0f'%(LG[60]['wflex'],LG[60]['wdev'],LG[60]['wtw']))
    rep('frontsquat',FR,LG,'trunk %.0f..%.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def splitsquat():   # left foot in front, the right instep on a bench behind; a dumbbell hanging in each hand
    s_=sm(.05,.44,PH)*(1-sm(.52,.92,PH));FR=[];LG=[];AF=V3(.105,AY,.17);AR=V3(-.105,TOP+.058,-.70)
    for s in s_:
        b=B();ln=rad(6)+rad(14)*s;b.trunk(V3(0,.842-.330*s,-.115-.060*s),ln,ln+rad(3),ln*.35);b.leg('L',AF,ry(rad(6)),V3(.06,0,1.));b.leg('R',AR,ry(-rad(3))@rx(rad(148)+rad(10)*s),V3(-.03,-1.,.55))
        b.both(lambda Sh:Sh+V3(.100,-.580,.012),V3(.35,0,-1),t=V3(-.10,0,1),ext=0,prot=0,elev=0);FR.append(b.f);LG.append(b.log['L'])
    f=FR[N//2];rep('splitsquat',FR,LG,'low: front knee %s rear knee %s'%(f['shankL'][1].round(2),f['shankR'][1].round(2)));return dict(frames=pack(FR)),FR
def deadlift(CZ=.0585,SHC=15,probe=False):   # from the floor: plates touch down at the bottom; arms stay straight, the bar travels up the legs. The back keeps about 35 degrees above level at the start, the knees bend as much as that needs
    s_=sm(.04,.44,PH)*(1-sm(.52,.92,PH));FR=[];LG=[];BA=[];LEGGAP=[];A=V3(.115,AY,0);gx=.262;R_=(LA+LF+.070)*float(os.environ.get('DLARM','.998'))   # arms hang straight under a heavy bar: .998 leaves the elbow 14-27 degrees off a straight line (this body's arm is built 12 off at rest; .999 and the hand no longer reaches the bar); .985 until 2026-12-30 left it bent 29-35, seen beside Booca All Sports' deadlift, where it is 3-9)
    
    # The bar's line . Measured lifts: the bar starts over the middle of the foot and moves 4 to 7 cm sideways in all (Int J Exerc Sci 5(3); PMC6162543).
    # Here: 9.5 cm in front of the ankle joint from the floor to above the knee, then it drifts 1 to 2 cm forward to where it rests on the thighs at the top. The shin may lean only as far as the bar allows at the bar's own height, so the knees are back by the time the bar passes them.
    KY0=AY+l2-.004;ZLOW=float(os.environ.get('DLBZ','.080'))
    def BZ(y):return ZLOW+(ZTOP-ZLOW)*sm(KY0+.03,Y1-.03,y)
    CZB=float(os.environ.get('DLCZ','.035'))
    def CZy(y):return CZB+(CZ-CZB)*sm(PLATE+.05,KY0+.05,y)
    # how far the skin of the shin and knee stands in front of the line from ankle joint to knee joint, measured on this body at rest (mm 30 at mid-shin, 41 under the knee, 60 on the kneecap)
    FS=lambda y:float(np.interp(y,[.15,.225,.30,.40,.44,.469],[.030,.030,.034,.046,.055,.068]))
    def shmax(y):   # the most the shin may lean forward with the bar at height y: its skin stays 5 mm behind the bar, the kneecap too; above the knee the shin is free again
        lo=np.arctan(max(BZ(y)-BR-.012-FS(min(y,.469)),0.)/max(min(y,KY0)-AY,.05))   # 12 mm to spare: the muscles on the outer side of the shin stand out a little more than the bone's front edge
        return lo+(rad(4)-lo)*sm(KY0+.10,KY0+.32,y)   # above the knee the shin stays close to upright all the way to standing (the knee would otherwise swing forward and back within a few centimetres of bar travel): the hips do the work there
    def setup(k,y=None):
        kn=rad(5)+rad(80)*k;sh=rad(3)+rad(SHC)*k
        if y is not None:sh=min(sh,shmax(y))
        hy,hz=hips(kn-sh,sh);K=V3(.115,AY+l2*np.cos(sh),l2*np.sin(sh));H=V3(.087,hy,hz)
        def front(y):   # where the front of the leg is at height y (bone line plus flesh), for this knee bend
            if y>K[1]:t=np.clip((y-K[1])/(H[1]-K[1]),0,1);return K[2]+(H[2]-K[2])*t+.062+.030*sm(0,.65,t)+.004
            t=np.clip((K[1]-y)/(K[1]-AY),0,1);return K[2]*(1-t)+.062-.012*sm(0,.7,t)+.004
        def make(lean):
            b=B();b.trunk(V3(0,hy,hz),lean*.72,lean,lean*.5);b.leg('L',A,ry(rad(8)),V3(.10,0,1.));b.leg('R',flip(A),ry(-rad(8)),V3(-.10,0,1.));return b
        return front,make
    front,make=setup(0.);ZTOP=float(os.environ.get('DLZT','.135'));Y1=brentq(lambda y:np.linalg.norm(V3(gx,y,ZTOP)-make(rad(2)).sh('L'))-R_,.55,1.0);print('C arm reach %.3f, bar at the top y %.3f z %.3f'%(R_,Y1,ZTOP))
    def at(y,k):   # knees bent by k: the trunk angle that lets straight arms reach the bar where it lies on the legs, and where the weight centre then is
        front,make=setup(k,y);bar=V3(0,y,BZ(y));g=lambda L:np.linalg.norm(V3(gx,*bar[1:])-make(L).sh('L'))-R_
        if g(rad(0))<0:L=rad(0)
        elif g(rad(89))>0:L=rad(89)
        else:L=brentq(g,rad(0),rad(89))
        b=make(L);return b,bar,L,b.com_([(BARM,bar)])[2]
    if probe:
        ks_=np.linspace(.3,1.45,24);cs_=[at(PLATE,k)[3]-CZ for k in ks_];r_=[brentq(lambda k:at(PLATE,k)[3]-CZ,ks_[q],ks_[q+1],xtol=1e-4) for q in range(23) if cs_[q]*cs_[q+1]<0];o=[]
        for k in r_:b,bar,L,cz=at(PLATE,k);o.append((round(float(np.degrees(L))),round(k,2),'knee bend %d'%(5+80*k),'hip y %.2f knee y %.2f'%(b.f['pelvis'][1][1],b.f['shankL'][1][1]),'bar z %.3f'%bar[2]))
        return o
    # knee bend along the way: wherever some bend keeps the weight over the middle of the foot, take it (the one next to its neighbour's); where the bar rounds the knee none does, so bridge that stretch, then smooth
    sg=np.linspace(0,1,41);ks=np.linspace(0,1.45,30);kt=np.full(41,np.nan);kt[0]=0.
    def roots(y):
        cs=np.array([at(y,k)[3]-CZy(y) for k in ks]);return[brentq(lambda k:at(y,k)[3]-CZy(y),ks[q],ks[q+1],xtol=1e-4) for q in range(len(ks)-1) if cs[q]*cs[q+1]<0]
    sg=np.linspace(0,1,41)
    def knees(y,L,k0):
        def g(k):front,make=setup(k,y);return np.linalg.norm(V3(gx,y,BZ(y))-make(L).sh('L'))-R_
        kk=np.linspace(0,1.45,59);gs=np.array([g(k) for k in kk]);r=[brentq(g,kk[q],kk[q+1],xtol=1e-4) for q in range(58) if gs[q]*gs[q+1]<0] or [kk[int(np.argmin(np.abs(gs)))]];return min(r,key=lambda x:abs(x-k0))
    if os.environ.get('DLPROBE'):   # what the start on the floor looks like for a few back angles
        for LB_ in(58,62,66,70,74,78):
            for kg in(.3,.6,.9,1.2):
                k=knees(PLATE,rad(LB_),kg);front,make=setup(k,PLATE);b=make(rad(LB_));bar=V3(0,PLATE,BZ(PLATE));print('C probe back %d above level: knee bend %3d (from guess %.1f), shin %4.1f, hip y %.2f z %+.2f, shoulder z %+.3f (bar %.3f), reach error %.3f, weight centre %+.3f, body alone %+.3f'%(90-LB_,5+80*k,kg,np.degrees(min(rad(3)+rad(SHC)*k,shmax(PLATE))),b.f['pelvis'][1][1],b.f['pelvis'][1][2],b.sh('L')[2],bar[2],np.linalg.norm(V3(gx,*bar[1:])-b.sh('L'))-R_,b.com_([(BARM,bar)])[2],b.com_([])[2]))
        return None,None
    # Two stretches, as lifters do it. From standing down to the knee the hips go back and the trunk tips over, the knees only unlock (to KA); from the knee to the floor the back keeps its angle and the knees bend.
    # On the first stretch the trunk angle is whatever lets straight arms reach the bar on its line; on the second the knee bend is.
    KA=float(os.environ.get('DLKA','.45'));yA=KY0-.02;Lt=np.zeros(41);kt2=np.zeros(41)
    for q,x in enumerate(sg):
        y=Y1+(PLATE-Y1)*x
        if y>=yA:kt2[q]=KA*np.sin(np.clip((Y1-y)/(Y1-yA),0,1)*np.pi/2)**1.2;Lt[q]=at(y,kt2[q])[2]
        else:Lt[q]=Lt[q-1];kt2[q]=knees(y,Lt[q],kt2[q-1])
    Lt=np.maximum.accumulate(Lt);print('C trunk table',np.degrees(Lt).round().astype(int).tolist());print('C knee table 2',kt2.round(2).tolist())
    for s in s_:
        y=Y1+(PLATE-Y1)*s;k=float(np.interp(s,sg,kt2));L=float(np.interp(s,sg,Lt))
        if y>=yA:L=at(y,k)[2]
        else:k=knees(y,L,k)
        front,make=setup(k,y);bar=V3(0,y,BZ(y));b=make(L);LEGGAP.append(bar[2]-BR-front(y));cz=b.com_([(BARM,bar)])[2]
        b.both(V3(gx,*bar[1:]),V3(.25,.2,-1.),t=OV,ext=0,prot=4*s,elev=-2);FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L),k=k,cz=cz));BA.append(bar[1:])
    print('C deadlift: bar z %.3f..%.3f (moves %.0f mm sideways); bar to leg line, mm, every 8th frame:'%(min(q[1] for q in BA),max(q[1] for q in BA),(max(q[1] for q in BA)-min(q[1] for q in BA))*1e3),np.round(np.array(LEGGAP[::8])*1e3).astype(int).tolist())
    print('C deadlift',[(round(l['lean']),round(l['k'],2),round(l['cz'],3)) for l in LG[::5][:13]])
    rep('deadlift',FR,LG,'trunk %.0f..%.0f knee amount %.2f..%.2f bar %.3f..%.3f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG),min(l['k'] for l in LG),max(l['k'] for l in LG),min(q[0] for q in BA),max(q[0] for q in BA)));return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def kbswing():   # 0 = the bell back between the legs, half way = level with the chest
    s_=np.sin(np.pi*PH)**2;FR=[];LG=[]
    for s in s_:
        h=1-s;h=h*h*(3-2*h);lean=rad(-3)+rad(62)*h;kn=rad(4)+rad(26)*h;sh=rad(2)+rad(7)*h;hy,hz=hips(kn-sh,sh);b=B();b.trunk(V3(0,hy,hz),lean*.72,lean,lean*.45);A=V3(.205,AY,0)
        b.leg('L',A,ry(rad(14)),V3(.3,0,1.));b.leg('R',flip(A),ry(-rad(14)),V3(-.3,0,1.));a=rad(-34)+rad(122)*s;d=V3(0,-np.cos(a),np.sin(a))
        b.both(lambda Sh:V3(.062,Sh[1]+d[1]*.555,Sh[2]+d[2]*.555),V3(.45,-s-.1,-(1-s)-.15),t=OV,ext=0,prot=6,elev=0);FR.append(b.f);LG.append(b.log['L'])
    rep('kbswing',FR,LG);return dict(frames=pack(FR)),FR
def cablefly():   # handles from high pulleys at both sides: arms wide and a little back -> hands together in front of the hips
    s_=rep_(.06,.42,.52,.92);FR=[];LG=[];d0=un(V3(.955,.14,-.26));d1=un(V3(.085,-.74,.67))
    for s in s_:
        b=B();stand(b,V3(0,PY-.010,-.025),rad(9),rad(14),rad(7),w=.13,z=0);d=un(d0*(1-s)+d1*s+V3(0,0,.30)*np.sin(np.pi*s));r=.545-.035*np.sin(np.pi*s)
        b.both(lambda Sh:Sh+d*r,V3(.25,-.25,-1.),t=un(V3(-.05,1-.45*s,.15+.75*s)),ext=0,prot=-8+18*s,elev=0);FR.append(b.f);LG.append(b.log['L'])
    rep('cablefly',FR,LG);return dict(frames=pack(FR)),FR
def sapulldown():   # facing the tower, arms almost straight: the bar comes down in an arc from above the head to the thighs
    s_=rep_(.06,.42,.52,.92);FR=[];LG=[];BA=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.016,-.050),rad(14),rad(21),rad(9),w=.13,z=0);a=rad(120)-rad(104)*s;d=V3(0,-np.cos(a),np.sin(a))
        b.both(lambda Sh:V3(.205,Sh[1]+d[1]*.560,Sh[2]+d[2]*.560),V3(.7,-.3,-.4),t=OV,ext=-4,prot=3,elev=7*(1-s));FR.append(b.f);LG.append(b.log['L']);h_=b.f['handL'];BA.append((h_[1]+h_[0]@GRIP)[1:])
    rep('sapulldown',FR,LG,'bar y %.2f..%.2f z %.2f..%.2f'%(min(q[0] for q in BA),max(q[0] for q in BA),min(q[1] for q in BA),max(q[1] for q in BA)));return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def dbpress():   # standing, a dumbbell beside each shoulder -> overhead
    s_=rep_(.05,.44,.54,.94);FR=[];LG=[]
    for s in s_:
        b=B();bk=1-sm(.35,.95,s);ln=-rad(3)*bk;stand(b,V3(0,PY-.006,.012*bk),ln*.4,ln*1.5,-rad(3),w=.14,toe=12,z=0);T,c=b.f['thorax'];S0=c+T@(C['humL']-C['thorax'])
        b.both(V3(.345-.125*s,S0[1]+.040+.585*s,S0[2]+.075-.065*s),V3(.9,-1,.25),t=OV,ext=14,prot=1-2*s,elev=6*s);FR.append(b.f);LG.append(b.log['L'])
    rep('dbpress',FR,LG);return dict(frames=pack(FR)),FR
def skull():   # lying on a flat bench: upper arms stay up, only the elbows bend and bring the bar down to the forehead
    s_=rep_(.05,.42,.52,.92);FR=[];LG=[];BA=[];tu=rad(10)
    for s in s_:
        b=B();lying(b);ph=rad(14)+rad(100)*s
        def tg(Sh):E=Sh+V3(.0,np.cos(tu),-np.sin(tu))*LA;return E+un(V3(-.035,np.cos(tu+ph),-np.sin(tu+ph)))*LF
        b.both(tg,lambda Sh:V3(.05,1.,.5),t=OV,ext=0,prot=-6,elev=0,palm=True);FR.append(b.f);LG.append(b.log['L']);h_=b.f['handL'];BA.append((h_[1]+h_[0]@GRIP)[1:])
    rep('skull',FR,LG,'bar y %.2f..%.2f z %.2f..%.2f'%(min(q[0] for q in BA),max(q[0] for q in BA),min(q[1] for q in BA),max(q[1] for q in BA)));return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
ALL8='frontsquat splitsquat deadlift kbswing cablefly sapulldown dbpress skull'.split()
if __name__=='__main__':
    for n in sys.argv[1:] or ALL8:
        try:d,FR=globals()[n]();json.dump(d,open('v21/mov/%s.json'%n,'w'),separators=(',',':'))
        except Exception as e:
            import traceback;print(n,'FAILED',repr(e));traceback.print_exc(limit=-2,file=sys.stdout)
