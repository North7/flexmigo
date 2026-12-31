# eight more (second batch of 2026-12-30): goblet squat, sumo deadlift, glute bridge, good morning, incline dumbbell press, close-grip bench press, upright row, barbell curl.
# Joint paths are our own estimate from how each exercise is normally coached; same solver as v21.
import sys;sys.path[:0]=['v21','v14','v11','.']
from up21 import *
KB=16/75;BAR40=40/75;PROBE=False
def goblet():   # a kettlebell held by its horns at the chest, elbows down; otherwise the front squat
    s_=sm(.04,.46,PH)*(1-sm(.52,.90,PH));FR=[];LG=[];A=V3(.17,AY,0);t0=rad(28)
    def make(s,lean):   # knees well out over the toes, so the hips sink between the heels instead of far behind them
        th=rad(1)+rad(84)*s;sh=rad(6)+rad(33)*s;hy=AY+l2*np.cos(sh)+l1*np.cos(th)-.004;hz=l2*np.sin(sh)*np.cos(t0)-l1*np.sin(th)*(.955-.20*s);b=B();b.trunk(V3(0,hy,hz),lean*.9,lean+rad(1),lean*.3-rad(2));b.leg('L',A,ry(t0),V3(.62,0,1.));b.leg('R',flip(A),ry(-t0),V3(-.62,0,1.))
        T,c=b.f['thorax'];return b,c+T@(V3(0,1.30,.215)-C['thorax'])
    for s in s_:
        L=brentq(lambda x:(lambda q:q[0].com_([(KB,q[1])])[2]-.068)(make(s,x)),-rad(12),rad(70));b,h=make(s,L);T=b.f['thorax'][0]
        b.both(h+V3(.071,-.042,0),T@V3(.45,-1.,-.25),t=un(V3(0,1.,.15)),ext=0,prot=4,elev=0);FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L)))
    rep('goblet',FR,LG,'trunk %.0f..%.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return dict(frames=pack(FR)),FR
def sumo():   # feet wide and turned out, hands inside the knees; the trunk stays more upright than in the conventional lift
    # 2026-12-30: the bar went through the thigh above the knee. The bar now keeps to one line (8 cm in front of the ankles up to above the knee, then forward to the thighs), and the knees are pushed out sideways, not forward:
    # at every bar height the knee may come forward only as far as leaves the shin, the knee itself and the lower thigh behind the bar. Measured lifters: stance 70 cm, feet out 42 degrees, hands 47 cm apart (Escamilla 2000).
    s_=sm(.04,.44,PH)*(1-sm(.52,.92,PH));FR=[];LG=[];BA=[];A=V3(.31,AY,0);t0=rad(42);gx=float(os.environ.get('SUGX','.20'));R_=(LA+LF+.070)*float(os.environ.get('DLARM','1.01'));LL=(l1+l2)*.992
    ZLOW=float(os.environ.get('SUBZ','.066'));ZTOP=float(os.environ.get('SUZT','.135'));KY0=AY+l2-.004
    def kmax(yb,zb):   # how far forward the knee joint may be with the bar at (yb, zb)
        if yb<KY0-.03:fr=max((yb-AY)/(KY0-AY),.2);return (zb-BR-.008-float(np.interp(fr,[.2,.4,.75,1.],[.036,.040,.050,.058])))/fr
        return zb-BR-.008-.060   # the same rule all the way up: the bar's own line moves forward there, and the knee with it
    def make(y,z,L,yb=None,zb=None):
        b=B();b.trunk(V3(0,y,z),L*.72,L,L*.5)
        def legs(a):po=V3(np.sin(a),0,np.cos(a));b.leg('L',A,ry(t0),po);b.leg('R',flip(A),ry(-t0),flip(po));return b.f['shankL'][1][2]
        a=t0
        if yb is not None:
            km=kmax(yb,zb)
            if legs(t0)>km:a=brentq(lambda q:legs(q)-km,t0,rad(89),xtol=2e-3) if legs(rad(89))<km else rad(89)
        legs(a);b.pole=a;return b
    def hipd(y):b=B();b.trunk(V3(0,y,0),0,0,0);return np.linalg.norm(A-b.hip('L'))-LL
    YT=brentq(hipd,.6,1.0)-.004;b=make(YT,.012,rad(1));Y1=b.sh('L')[1]-np.sqrt(R_**2-(gx-b.sh('L')[0])**2-(ZTOP-b.sh('L')[2])**2)
    def BZ(y):return ZLOW+(ZTOP-ZLOW)*sm(KY0+.03,Y1-.03,y)
    CTOP=make(YT,.012,rad(1)).com_([(BARM,V3(0,Y1,ZTOP))])[2]
    def at(y,yb,zb):   # hips at height y: how far back they sit and how far the trunk leans, so that straight arms reach the bar and the weight stays over the middle of the foot
        def lean(z):
            g=lambda L:np.linalg.norm(V3(gx,yb,zb)-make(y,z,L,yb,zb).sh('L'))-R_
            return rad(0) if g(rad(0))<0 else rad(89) if g(rad(89))>0 else brentq(g,rad(0),rad(89),xtol=1e-4)
        ct=CTOP+(.045-CTOP)*sm(0,.30,(Y1-yb)/(Y1-PLATE))   # standing, the weight centre is where it is; lower down it is held 4.5 cm in front of the ankles
        c=lambda z:make(y,z,lean(z),yb,zb).com_([(BARM,V3(0,yb,zb))])[2]-ct
        zs=np.linspace(-.32,.10,15);cs=[c(z) for z in zs];i=[q for q in range(14) if cs[q]*cs[q+1]<0]
        z=brentq(c,zs[i[-1]],zs[i[-1]+1],xtol=1e-4) if i else zs[int(np.argmin(np.abs(cs)))];L=lean(z);return make(y,z,L,yb,zb),z,L
    if PROBE:
        for y in np.linspace(YT-.45,YT-.10,8):b,z,L=at(y,PLATE,ZLOW);print('C probe hip y %.3f z %.3f lean %.0f com %.3f knee y %.2f x %.2f z %.3f pole %.0f'%(y,z,np.degrees(L),b.com_([(BARM,V3(0,PLATE,ZLOW))])[2],b.f['shankL'][1][1],b.f['shankL'][1][0],b.f['shankL'][1][2],np.degrees(b.pole)))
        return None,None
    YB=brentq(lambda y:at(y,PLATE,ZLOW)[2]-rad(57),YT-.45,YT-.20,xtol=2e-3);print('C sumo hips',round(YT,3),round(YB,3),'bar top',round(Y1,3))
    for s in s_:
        yb=Y1+(PLATE-Y1)*s;zb=BZ(yb);b,z,L=(make(YT,.012,rad(1)),.012,rad(1)) if s<1e-4 else at(YT+(YB-YT)*s**.9,yb,zb)
        b.both(V3(gx,yb,zb),V3(.25,.2,-1.),t=OV,ext=0,prot=4*s,elev=-2);FR.append(b.f);LG.append(dict(b.log['L'],lean=np.degrees(L),z=z,pole=np.degrees(b.pole),kz=b.f['shankL'][1][2]));BA.append([yb,zb])
    print('C sumo (lean, hip z, knee-out angle, knee z mm)',[(round(l['lean']),round(l['z'],3),round(l['pole']),round(l['kz']*1e3)) for l in LG[::6][:11]])
    rep('sumo',FR,LG,'trunk %.0f..%.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def bridge():   # on the back, knees bent, feet flat: the hips go up until shoulders, hips and knees are in one line
    s_=rep_(.05,.40,.52,.94);FR=[];LG=[];FT=V3(.105,AY,-.10);Rh=np.stack([V3(-1,0,0),V3(0,0,-1),V3(0,-1,0)],1);z0=-.50;S0=None
    def lay(s,z):
        b=B();a=rad(1)+rad(25)*s;feet=lambda:(b.leg('L',FT,ry(rad(5)),V3(.06,1,.3)),b.leg('R',flip(FT),ry(-rad(5)),V3(-.06,1,.3)))
        supine(b,rx(rad(-90)-a-rad(7)*s),rx(rad(-90)-a*.8),rx(rad(-85)),z,feet=feet);return b
    for s in s_:
        b=lay(s,z0);S0=b.sh('L')[2] if S0 is None else S0;b=lay(s,z0-(b.sh('L')[2]-S0))   # the shoulders stay where they lie; the hips come up and a little towards them
        b.both(lambda Sh:V3(.26,PALM-.004,Sh[2]+.505),V3(1.,-.6,.1),hand=Rh,palm=True,prot=-4,elev=0);FR.append(b.f);LG.append(dict(b.log['L'],hip=b.f['pelvis'][1][1]))
    rep('bridge',FR,LG,'hip y %.2f..%.2f'%(min(l['hip'] for l in LG),max(l['hip'] for l in LG)));lift(FR,MAT);return dict(frames=pack(FR)),FR
def goodmorning():   # bar on the upper back, knees only unlocked: the hips go back and the trunk comes down to about level
    s_=sm(.04,.46,PH)*(1-sm(.52,.92,PH));FR=[];LG=[];BA=[];A=V3(.12,AY,0);t0=rad(10);RACK=V3(0,1.392,-.118)
    def make(s,sh):
        L=rad(3)+rad(68)*s;kn=rad(6)+rad(16)*s;hy,hz=hips(kn-sh,sh,t0);b=B();b.trunk(V3(0,hy,hz),L*.80,L-rad(1),L*.35-rad(3));b.leg('L',A,ry(t0),V3(.18,0,1.));b.leg('R',flip(A),ry(-t0),V3(-.18,0,1.))
        T,c=b.f['thorax'];return b,c+T@(RACK-C['thorax']),L
    for s in s_:
        g=lambda x:(lambda q:q[0].com_([(BAR40,q[1])])[2]-.05)(make(s,x));xs=np.linspace(rad(-30),rad(20),21);gs=[g(x) for x in xs];i=[q for q in range(20) if gs[q]*gs[q+1]<0]
        sh=brentq(g,xs[i[0]],xs[i[0]+1],xtol=1e-4) if i else xs[int(np.argmin(np.abs(gs)))];b,bar,L=make(s,sh);T=b.f['thorax'][0]
        b.both(bar+T@V3(.36,0,0),T@V3(1.2,-1.,-.45),hand=T@rx(rad(-20))@rz(np.pi-rad(12)),prot=0,elev=0);FR.append(b.f);LG.append(dict(b.log['L'],sh=np.degrees(sh),lean=np.degrees(L)));BA.append(bar[1:])
    rep('goodmorning',FR,LG,'shin %.0f..%.0f trunk %.0f..%.0f'%(min(l['sh'] for l in LG),max(l['sh'] for l in LG),min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def incdb():   # the incline bench of the barbell version, a dumbbell in each hand
    s_=1-rep_(.05,.42,.50,.90);FR=[];LG=[];ln=rad(-60);pel=V3(0,.545,.03)
    def lie():b=B();b.trunk(pel,ln-rad(4),ln+rad(6),ln+rad(8));A=V3(.235,AY,.44);b.leg('L',A,ry(rad(20)),V3(.35,1,.35));b.leg('R',flip(A),ry(-rad(20)),V3(-.35,1,.35));return b
    b=lie();sh=b.shoulder('L',70,-14,-2)
    for s in s_:
        b=lie();p=V3(I_(.350,.200,s**.9),I_(sh[1]+.060,sh[1]+.560,s),sh[2]+I_(.085,.025,s));b.both(p,V3(.85,-1,.30),t=un(V3(-1,0,-.18+.1*s)),ext=14,prot=-14+3*s,elev=-2);FR.append(b.f);LG.append(b.log['L'])
    rep('incdb',FR,LG);return dict(frames=pack(FR)),FR
def cgbench():   # hands shoulder-width, elbows close to the ribs, the bar comes down on the lower chest
    s_=1-rep_(.05,.42,.50,.90);FR=[];LG=[];BA=[]
    b=B();lying(b);b.carry(60);v=skinned(b.f);rz_=SV[TR];sel=(np.abs(v[:,0])<.10)&(np.abs(rz_[:,1]-1.215)<.02);lo=v[sel][:,1].max()+.020;zc=v[sel][:,2].mean();sh=b.shoulder('L',70,-14,-2);print('C cgbench chest',lo.round(3),zc.round(3),'shoulder',sh.round(3))
    for s in s_:
        b=B();lying(b);y=lo+(sh[1]+float(os.environ.get('CGTOP','.602'))-lo)*s;z=zc+(sh[2]+.030-zc)*(s**1.25)
        b.both(V3(.178,y,z),V3(.30,-1,.80),t=OV,ext=20,prot=-10,elev=-2);FR.append(b.f);LG.append(b.log['L']);BA.append([y,z])
    rep('cgbench',FR,LG);return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def uprow():   # overhand grip 50 cm wide, the bar pulled to the chest (2026-12-31: 38 cm and up to the collar bones bent the wrists 42 degrees sideways; now 27); elbows lead, a little higher than the hands
    s_=rep_(.05,.40,.50,.92);FR=[];LG=[];BA=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.004,-.004),0,rad(1.5),0,z=-.01);S=b.sh('L');y=I_(S[1]-.565,S[1]-float(os.environ.get('UTOP','.170')),s);z=.125+.022*sm(.5,1,s)
        b.both(V3(float(os.environ.get('UGX','.25')),y,z),V3(1.,-.55+float(os.environ.get('UPY','1.45'))*s,-.45+.75*s),t=OV,ext=float(os.environ.get('UEXT','-18'))*s,prot=0,elev=12*s);FR.append(b.f);LG.append(b.log['L']);BA.append([y,z])
    rep('uprow',FR,LG);return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def bbcurl():   # straight bar, palms up, hands a little wider than the shoulders; upper arms stay beside the ribs
    s_=rep_(.05,.42,.50,.93);FR=[];LG=[];BA=[]
    for s in s_:
        b=B();stand(b,V3(0,PY-.004,-.004),0,rad(1.5),0,z=-.01);fl=rad(4)+rad(14)*s;el=rad(8)+rad(124)*s;ab=rad(6);d=un(V3(np.sin(ab),-np.cos(fl)*np.cos(ab),np.sin(fl)));f=un(V3(np.sin(ab),-np.cos(fl+el),np.sin(fl+el)));t=un(V3(1.,0,0)-(V3(1.,0,0)@f)*f)
        def tg(Sh):
            W=Sh+d*LA+f*LF;y=-f;x=t;Rh=np.stack([x,y,np.cross(x,y)],1);return W+Rh@GRIP
        b.both(tg,lambda Sh:un(d-f*.98+V3(0,0,-1e-3)) if el>rad(15) else V3(.1,0,-1),t=t,ext=0,prot=0,elev=0);FR.append(b.f);LG.append(b.log['L']);h_=b.f['handL'];g_=h_[1]+h_[0]@GRIP;BA.append(g_[1:]);LG[-1]['gx']=g_[0]
    rep('bbcurl',FR,LG,'hand x %.3f..%.3f'%(min(l['gx'] for l in LG),max(l['gx'] for l in LG)));return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
ALL8='goblet sumo bridge goodmorning incdb cgbench uprow bbcurl'.split()
if __name__=='__main__':
    for n in sys.argv[1:] or ALL8:
        try:d,FR=globals()[n]();json.dump(d,open('v22/mov/%s.json'%n,'w'),separators=(',',':'))
        except Exception as e:
            import traceback;print(n,'FAILED',repr(e));traceback.print_exc(limit=-3,file=sys.stdout)
