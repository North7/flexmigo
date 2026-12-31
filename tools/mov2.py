# seven more leg movements: machine leg extension, prone leg curl, barbell hip thrust, calf raise on a step, seated hip abduction and adduction, barbell back squat.
# Joint paths are our own estimate from how the exercise is normally coached; geometry (feet, reach, balance, hands on the grips) is solved.
import sys
from mov import *
from scipy.optimize import minimize
DOWN=np.array([0,-1.,0]);PH=np.arange(N)/N
def rep_(a,b,c,d):return sm(a,b,PH)*(1-sm(c,d,PH))
def sag(b,S,ta,k,ab=0,plant=0,knee_out=0):   # leg given by thigh angle (0 = down, -90 = forward), knee bend and opening to the side
    g=(lambda v:v) if S=='L' else flip;sg=1 if S=='L' else -1;P,pel=b.f['pelvis'];H=pel+P@(g(c0['thighL'])-c0['pelvis']);Y=ry(ab*sg);d1=Y@rx(ta)@DOWN;d2=Y@rx(ta+k)@DOWN;K=H+d1*l1;A=K+d2*l2;q=K-(H+A)/2
    if k<rad(12):q=Y@rx(ta+k/2)@np.array([0,0,1.])
    return b.leg(S,A,Y@rx(ta+k+plant),q)
def fit(setup,frames,pole,p0=(0,1.)):   # share of arm turn taken at shoulder and forearm: bend the elbow about its own axis, keep the wrist straight
    def cost(p):
        c=0
        for i in frames:
            for S,sg in(('L',1),):
                b,bar,Rh=setup(i);grip(b,S,bar,Rh,pole(i),p[0],p[1]);f=b.f;rel=f['humL'][0].T@f['ulnaL'][0];v=Ro.from_matrix(rel).as_rotvec();w=Ro.from_matrix(f['radL'][0].T@f['handL'][0]).as_rotvec();c+=v[1]**2+v[2]**2+1.2*(w@w)+.03*(p[0]**2+(p[1]-.8)**2)+4*max(0,v[0])**2
        return c
    best=min((minimize(cost,np.array([a,q]),method='Nelder-Mead',options=dict(maxiter=60,xatol=.02,fatol=1e-3)) for a in(-1.6,-.6,.4,1.4) for q in(.2,1.4)),key=lambda r:r.fun)
    b,bar,Rh=setup(frames[0]);grip(b,'L',bar,Rh,pole(frames[0]),*best.x);f=b.f;ang=lambda a,c:np.degrees(Ro.from_matrix(f[a][0].T@f[c][0]).as_rotvec()).round();print('   arm turn',best.x.round(2),'elbow',ang('humL','ulnaL'),'wrist',ang('radL','handL'));return best.x
def both(b,p,bar,Rh,pole):
    e=0
    for S,sg in(('L',1),('R',-1)):
        m=(lambda v:v) if S=='L' else flip;r,er=grip(b,S,m(bar),Rh if S=='L' else M@Rh@M,m(pole),*p);e=max(e,er)
    return e
SEAT=np.array([0,.56,-.22]);TL=-rad(14)
def seated(lean=TL,head=None):
    b=Body();b.trunk(SEAT,lean,lean,lean+rad(12) if head is None else head);return b
SG=np.array([.305,.545,-.20]);SR=rx(rad(-12))@ry(-rad(92))   # hand grips beside the seat
def legext():
    s_=rep_(.05,.40,.50,.94);po=lambda i:np.array([.45,-.2,-1.]);p=fit(lambda i:(seated(-rad(20)),SG,SR),[0],po);FR=[];R_=[]
    for s in s_:
        b=seated(-rad(20));k=rad(100)-rad(93)*s;[sag(b,S,-rad(93),k,rad(3),rad(6)-rad(10)*s) for S in'LR'];e=both(b,p,SG,SR,po(0));FR.append(b.f);R_.append([float(np.degrees(k)),e])
    R_=np.array(R_);print('legext knee',R_[:,0].min(),R_[:,0].max(),'grip mm',R_[:,1].max()*1e3);return dict(frames=pack(FR),knee=(rad(1)*R_[:,0]).round(4).tolist(),hip=SEAT.tolist()),FR
OPEN=(rad(5),rad(37))
def hip(out):
    s_=rep_(.05,.38,.48,.94);po=lambda i:np.array([.45,-.2,-1.]);p=fit(lambda i:(seated(),SG,SR),[0],po);FR=[];TH=[]
    for s in s_:
        a=OPEN[0]+(OPEN[1]-OPEN[0])*(s if out else 1-s);b=seated();[sag(b,S,-rad(90),rad(88),a) for S in'LR'];e=both(b,p,SG,SR,po(0));FR.append(b.f);TH.append(a)
    print('open',np.degrees([min(TH),max(TH)]).round(),'grip mm',e*1e3,'ankle y',b.f['footL'][1].round(3));return dict(frames=pack(FR),open=np.round(TH,4).tolist(),hip=SEAT.tolist()),FR
hipabd=lambda:hip(1)
hipadd=lambda:hip(0)
LIE=np.array([0,.74,-.02])
def legcurl():
    s_=rep_(.05,.40,.48,.94);po=lambda i:np.array([.9,-.1,-.5]);hx=np.array([.27,.30,.52]);Rh=rx(rad(-15))@ry(-rad(92))
    def base():b=Body();b.trunk(LIE,rad(86),rad(97),rad(84));return b
    p=fit(lambda i:(base(),hx,Rh),[0],po);FR=[];KN=[]
    for s in s_:
        b=base();k=rad(9)+rad(103)*s;[sag(b,S,rad(78),k,0,rad(14)-rad(16)*s) for S in'LR'];e=both(b,p,hx,Rh,po(0));FR.append(b.f);KN.append(k)
    print('legcurl knee',np.degrees([min(KN),max(KN)]).round(),'grip mm',e*1e3,'knee',b.f['shankL'][1].round(3),'ankle straight',FR[0]['footL'][1].round(3),'shoulder',b.f['humL'][1].round(3));return dict(frames=pack(FR),knee=np.round(KN,4).tolist(),hip=LIE.tolist()),FR
BENCH=np.array([0,.43,0]);BACK=np.array([0,1.255,-.105]);BO=np.array([.27,-.020,.168])
def thrust():
    s_=rep_(.05,.40,.52,.94);A=np.array([.125,AY,.80]);FR=[];BAR=[];R_=[]
    def base(s):
        lean=-rad(50)-rad(41)*s;b=Body();P=rx(lean);pel=BENCH-P@(BACK-c0['pelvis']);b.trunk(pel,lean+rad(3)*(1-s),lean,lean+rad(14)+rad(26)*s);return b,pel+rx(lean)@BO,rx(lean-rad(6))@ry(np.pi)
    po=lambda i:rx(-rad(50)-rad(41)*i)@np.array([.9,0,-.7]);p=fit(base,[0.,.5,1.],po,(-1.2,1.8))
    for s in s_:
        b,bar,Rh=base(s);r=b.leg('L',A,ry(rad(10)),np.array([.16,1,.4]));b.leg('R',flip(A),ry(-rad(10)),np.array([-.16,1,.4]));e=both(b,p,bar,Rh,po(s));FR.append(b.f);BAR.append(bar[1:]);R_.append([np.degrees(r[0]),b.f['pelvis'][1][1],e])
    R_=np.array(R_);print('thrust knee',R_[:,0].min().round(),R_[:,0].max().round(),'hip y',R_[:,1].min().round(3),R_[:,1].max().round(3),'grip mm',R_[:,2].max()*1e3,'bar y',np.min(BAR,0)[0].round(3));return dict(frames=pack(FR),bar=np.round(BAR,4).tolist()),FR
STEP=.13
def calf():
    s_=rep_(.05,.36,.46,.92);FR=[];C=[];toe=c0['toeL']-c0['footL'];tb=np.array([.10,c0['toeL'][1]+STEP,.112])
    for s in s_:
        h=-rad(11)+rad(43)*s;Y=ry(rad(4));Rb=Y@rx(h);A=tb-Rb@toe;L=.9975*(l1+l2)
        def make(z):
            y=A[1]+np.sqrt(L*L-(A[0]-.087)**2-(A[2]-z)**2);b=Body();b.trunk(np.array([0,y,z]),rad(1),rad(1),0);[b.leg(S,A if S=='L' else flip(A),Rb if S=='L' else M@Rb@M,np.array([.04*(1 if S=='L' else -1),0,1.]),toe=Y if S=='L' else M@Y@M) for S in'LR'];[hang(b,S,rad(4),rad(13),rad(9),rad(8),rad(78)) for S in'LR'];return b
        z=brentq(lambda z:make(z).com()[2]-(tb[2]-.028*(1-s)-.004),-.12,.25);b=make(z);FR.append(b.f);C.append([z,b.f['pelvis'][1][1]])
    C=np.array(C);print('calf hip z',C[:,0].min().round(3),C[:,0].max().round(3),'rise',np.ptp(C[:,1]).round(3));return dict(frames=pack(FR)),FR
RACK=np.array([0,1.392,-.118])
def bsquat():
    s_=sm(.04,.46,PH)*(1-sm(.52,.90,PH));FR=[];BAR=[];R_=[];A=np.array([.135,AY,0]);t0=rad(17);
    def make(s,lean):
        th=rad(1)+rad(84)*s;sh=rad(6)+rad(25)*s;hy=AY+l2*np.cos(sh)+l1*np.cos(th)-.004;hz=l2*np.sin(sh)*np.cos(t0)-l1*np.sin(th)*.955;b=Body();P=rx(lean);b.trunk(np.array([0,hy,hz]),lean+rad(4)*np.sin(np.pi*min(s,1)/2)*0,lean-rad(1),lean*.42-rad(4));[hang(b,S,0,rad(120),rad(35),0,rad(78)) for S in'LR'];r=b.leg('L',A,ry(t0),np.array([.36,.0,1.]));b.leg('R',flip(A),ry(-t0),np.array([-.36,0,1.]))
        T,C=b.f['thorax'];return b,C+T@(RACK-c0['thorax']),r
    L=[brentq(lambda x:(lambda q:q[0].com([(BARM,q[1])])[2]-.045)(make(s,x)),-rad(5),rad(75)) for s in s_]
    def st(i):b,bar,r=make(s_[i],L[i]);T=b.f['thorax'][0];return b,bar+T@np.array([.36,0,0]),T@rx(rad(-20))@rz(np.pi-rad(12))
    po=lambda i:rx(L[i])@np.array([1.2,-1.,-.45]);p=fit(st,[0,60],po)
    for i,s in enumerate(s_):
        b,h,Rh=st(i);bar=make(s,L[i])[1];k=make(s,L[i])[2][0];e=both(b,p,h,Rh,po(i));FR.append(b.f);BAR.append(bar[1:]);R_.append([np.degrees(k),np.degrees(L[i]),b.f['thighL'][1][1]-b.f['shankL'][1][1],e])
    R_=np.array(R_);print('bsquat knee',R_[:,0].min().round(),R_[:,0].max().round(),'trunk',R_[:,1].min().round(),R_[:,1].max().round(),'hip above knee',R_[:,2].min().round(3),'grip mm',R_[:,3].max()*1e3,'bar z',np.ptp(np.array(BAR)[:,1]).round(3));return dict(frames=pack(FR),bar=np.round(BAR,4).tolist()),FR
if __name__=='__main__':
    for n in sys.argv[1:] or['legext','legcurl','thrust','calf','hipabd','hipadd','bsquat']:
        d,FR=globals()[n]();json.dump(d,open('mov/%s.json'%n,'w'),separators=(',',':'));P=np.array([[f[b][1] for b in BN] for f in FR]);print(n,'max joint step mm/frame',(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=2).max()*1e3).round(1))
