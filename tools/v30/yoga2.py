# Yoga, second pass (2026-12-31): the poses are set from their teaching points first (research/瑜伽標準要點.md), muscles and cloth follow.  python v30/yoga2.py [name ...] -> v30/mov/<name>.json
import sys,os;sys.path[:0]=['v26','v21','v14','v11','.']
from up26 import *
import up26
# Standing with the arms down, the first version hung them straight below the shoulder joints: the hands sank into the hips .
# They now hang a little out from the body, as in the other standing movements, and come in line with the shoulders only as they rise.
def arms_up(b,a,spread=0.):
    T=b.f['thorax'][0];out=float(os.environ.get('YOUT','.13'))*max(np.cos(a),0.)**2
    for S,sg in(('L',1),('R',-1)):d=T@un(V3(sg*(spread*np.sin(a/2)**2+out),-np.cos(a),np.sin(a)));up26._arm(b,S,d,T@V3(sg*.8,-.2,.6),frame(d,T@V3(-sg,0,0)),0,8*np.sin(a/2)**2)
up26.arms_up=arms_up
def downdog():   # as it is taught: from hands and knees, toes tucked; knees lift, hips go up and back, legs straighten and the heels come down to the floor. Hands and the balls of the feet never move
    FR=[];LG=[];Rhand=np.stack([V3(-1,0,0),V3(0,0,-1),V3(0,-1,0)],1);tf=C['toeL']-C['footL'];LL=(l1+l2)*.9985;ER=float(os.environ.get('DDR','.9985'));DF=rad(float(os.environ.get('DDF','22')));ky=.052;P0=rad(float(os.environ.get('DDP0','66')))
    def body(H,tr,hd):
        b=B();P=rx(np.pi/2-tr+rad(3));b.body(V3(0,H[1],H[2])-P@(V3(0,*C['thighL'][1:])-C['pelvis']),P,rx(np.pi/2-tr),rx(np.pi/2-tr-rad(hd)));return b
    def foot(p):Rf=rx(p);return V3(.085,C['toeL'][1]+.006*min(p/rad(50),1),0)-Rf@tf,Rf   # the ball of the foot keeps its spot; p = how far the heel is lifted
    def put(b,W,s):b.log={'L':{},'R':{}};b.both(W,V3(.8,.2,-1),hand=Rhand,palm=True,prot=-6+10*s,elev=6*s);return b.log['L']
    def TR(H,W,s):   # the trunk angle at which straight arms just reach the hands; of the two answers the one with the shoulders nearer the hands
        f=lambda t:(lambda l:l['reach']-ER+l['gap']*.01)(put(body(H,t,0),W,s));ts=np.radians(np.arange(-75,61,5.));v=[f(t) for t in ts];k=[q for q in range(len(ts)-1) if v[q]<=0<v[q+1]]
        return brentq(f,ts[k[-1]],ts[k[-1]+1],xtol=1e-4) if k else ts[int(np.argmin(np.abs(v)))]
    # the pose itself: soles flat, shins leaning DF towards the hands, legs straight; the hands stand where arms and back make one line
    A1,R1=foot(0.);H1=V3(0,A1[1]+LL*np.cos(DF),A1[2]+LL*np.sin(DF))
    def line(hz):
        W=V3(.20,PALM-.004,hz);t=TR(H1,W,1);b=body(H1,t,0);put(b,W,1);ua=b.f['ulnaL'][1]-b.f['humL'][1];d=V3(0,np.sin(t),np.cos(t));return np.degrees(np.arctan2(np.cross(d,un(ua))[0],d@un(ua))),t
    hz=np.arange(.80,1.36,.02);al=[line(h)[0] for h in hz];k=int(np.argmin(np.abs(np.array(al)-float(os.environ.get('DDLINE','0')))));HZ=hz[k];W=V3(.20,PALM-.004,HZ);print('C downdog: hands %.2f m ahead of the balls of the feet; arm against the line of the back there %.0f deg (scan %s)'%(HZ,al[k],np.round(al[::4]).astype(int).tolist()))
    # where it starts: on hands and knees, hips over the knees, toes tucked under
    A0,_=foot(P0);K0=V3(0,ky,A0[2]+np.sqrt(l2**2-(A0[1]-ky)**2));H0=V3(0,ky+l1*.9995,K0[2]);print('          start: knees %.2f m ahead of the toes, hips %.2f up; pose: hips %.2f up, %.2f ahead of the ankles'%(K0[2],H0[1],H1[1],H1[2]-A1[2]))
    for s in HOLD:
        u=sm(0,.85,s);p=P0*(1-sm(.30,1,s));A,Rf=foot(p);H=H0+(H1-H0)*u+V3(0,.03,-.02)*np.sin(np.pi*u);d=H-V3(0,A[1],A[2])
        if np.linalg.norm(d)>LL:H=V3(0,A[1],A[2])+un(d)*LL
        tr=TR(H,W,s);b=body(H,tr,10*(1-s)-4*s)
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(A),Rf,g(V3(.03,-.45,1.)),toe=rx(rad(6)*min(p/rad(40),1)))
        put(b,W,s);b.log['L']['lean']=np.degrees(tr);FR.append(b.f);LG.append(b.log['L'])
    rep('downdog',FR,LG,'trunk above level %.0f..%.0f'%(min(l['lean'] for l in LG),max(l['lean'] for l in LG)));return dict(frames=pack(FR)),FR
def chair():   # the classical pose asks for thighs level; with the heels down the shins cannot lean that far, so it is taken as deep as the ankles allow (about 35 degrees): thighs some 20 degrees above level, chest about square to them, arms beside the ears
    os.environ.setdefault('CHTH','68');os.environ.setdefault('CHSH','30');os.environ.setdefault('CHCZ','-.048');os.environ.setdefault('YUP','177');return up26.chair()
def warrior2():   # feet wide on one line; the left foot points along it and the left knee bends until the shin is upright and the thigh all but level (knee over the ankle); the right leg stays straight, its foot turned a little in; trunk upright, arms level, head turned to the left hand
    FR=[];LG=[];LL=(l1+l2)*.992;hw=C['thighL'][0];dy=C['thighL'][1]-C['pelvis'][1];up=rad(float(os.environ.get('W2UP','5')));H1=AY+l2*.999+l1*np.sin(up);X=(l1*np.cos(up)+2*hw+np.sqrt(LL**2-(H1-AY)**2))/2;h0=AY+np.sqrt(LL**2-(X-hw)**2)
    print('C warrior2: ankles %.2f m apart, hips come down from %.2f to %.2f'%(2*X,h0,H1))
    for s in HOLD:
        hip=h0+(H1-h0)*s;x0=max(-(X-hw)+np.sqrt(max(LL**2-(hip-AY)**2,0)),0.);b=B();b.trunk(V3(x0,hip-dy,0),0,0,0)
        b.leg('L',V3(X,AY,0),ry(rad(8+82*sm(0,.5,s))),V3(1.,1.2,.05));b.leg('R',V3(-X,AY,0),ry(rad(-8+20*sm(0,.5,s))),V3(-.3,.2,1.))
        H,p=b.f['head'];b.f['head']=(ry(rad(72)*sm(.3,1,s))@H,p);up26.arms_side(b,rad(6)+rad(84)*sm(0,.9,s));FR.append(b.f);LG.append(b.log['L'])
    rep('warrior2',FR,LG);return dict(frames=pack(FR)),FR
def warrior1():   # a long stride: left shin upright, left thigh all but level; right leg straight behind, heel down, foot turned out about 40 degrees. The pelvis tips forward and opens a little towards the back leg (no hip reaches that far back otherwise); the back arches so the chest stands upright; arms up beside the ears
    FR=[];LG=[];LL=(l1+l2)*.992;dy=C['thighL'][1]-C['pelvis'][1];dz=C['thighL'][2]-C['pelvis'][2];up=rad(float(os.environ.get('W1UP','6')));ZF=.42;H1=AY+l2*.999+l1*np.sin(up);TILT=rad(float(os.environ.get('W1TILT','22')));YAW=rad(float(os.environ.get('W1YAW','14')))
    hz1=ZF-l1*np.cos(up);ZB=hz1-np.sqrt(LL**2-(H1-AY)**2);h0=AY+np.sqrt(LL**2-((ZF-ZB)/2)**2)*.998;print('C warrior1: ankles %.2f m apart, hips come down from %.2f to %.2f'%(ZF-ZB,h0,H1))
    for s in HOLD:
        hip=h0+(H1-h0)*s;hz=ZB+np.sqrt(max(LL**2-(hip-AY)**2,0));b=B();P=ry(-YAW*s)@rx(TILT*s);T=rx(rad(3)*s);Hd=rx(-rad(8)*s)
        pel=V3(0,hip,hz)-P@(V3(0,*C['thighL'][1:])-C['pelvis']);b.body(pel,P,T,Hd)
        b.leg('L',V3(.10,AY,ZF),ry(rad(4)),V3(.02,.6,1.));b.leg('R',V3(-.10,AY,ZB),ry(-rad(8+32*sm(0,.5,s))),V3(-.15,.1,1.));up26.arms_up(b,rad(4)+rad(float(os.environ.get("YUP","177"))-4)*s);FR.append(b.f);LG.append(b.log['L'])
    rep('warrior1',FR,LG);return dict(frames=pack(FR)),FR
if __name__=='__main__':
    for n in sys.argv[1:] or ALL6:
        d,FR=globals()[n]();lift(FR,MAT);d['frames']=pack(FR);json.dump(d,open('v30/mov/%s.json'%n,'w'),separators=(',',':'));v=skinned(FR[60]);print('          %s: lowest skin at the hold %.0f mm, bones %d'%(n,v[:,1].min()*1e3,len(d['frames'])))
