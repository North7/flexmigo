import os
# twelve upper-body movements on our rig, now with collar bones and shoulder blades.
# Joint paths are our own estimate from how each exercise is normally coached. Solved, not guessed: hands on the bar, elbows as hinges, feet planted, blades gliding on the rib cage.
import sys,os,json,numpy as np
sys.path.insert(0,'.');import mov as m0
from mov import *
from scipy.optimize import minimize,least_squares
U=json.load(open('v11/rig.json'));BN=U['bones'];C={k:np.array(v,float) for k,v in U['c0'].items()};PH=np.arange(N)/N;V3=lambda *a:np.array(a,float);IN=np.eye(3)
rep_=lambda a,b,c,d:sm(a,b,PH)*(1-sm(c,d,PH))
LA=np.linalg.norm(C['ulnaL']-C['humL']);LF=np.linalg.norm(C['handL']-C['ulnaL']);FA=np.array(U['foreaxis'])/np.linalg.norm(U['foreaxis'])
# ---- rib cage as an ellipsoid; the blade keeps the distance it has at rest
rb=np.array(U['rib_pts']);SP=np.array(U['scap_pts']);rb=rb[(rb[:,1]>1.18)]
def field(p,q=None):   # signed distance (about) to the cage, positive outside
    q=Q_ if q is None else q;c=np.array([0,q[0],q[1]]);r=np.array(q[2:5]);d=p-c;k=np.sqrt(((d/r)**2).sum(-1));g=np.sqrt(((d/r**2)**2).sum(-1));return k*(k-1)/np.maximum(g,1e-6)
_r=least_squares(lambda q:(lambda e:np.where(e>0,3*e,e))(field(rb,q)),[1.22,-.01,.13,.22,.10],bounds=([1.0,-.05,.09,.12,.06],[1.35,.05,.18,.45,.16]));Q_=_r.x;print('cage',Q_.round(3),'fit mm',np.quantile(field(rb)*1e3,[.05,.5,.95]).round(1))
SPm=SP[SP[:,0]<np.quantile(SP[:,0],.62)][::3];D0=field(SPm)
print('rest gap mm',(D0*1e3).min().round(),(D0*1e3).max().round());w_,v_=np.linalg.eigh(np.cov(SP[(SP[:,1]<1.40)].T));NS=v_[:,0]*np.sign(v_[2,0])   # normal of the blade, pointing forward
print('blade normal',NS.round(2));LS=un(np.cross(V3(0,1,0),NS))
GC={}
def girdle(e,prot=0,elev=0):   # left blade in the frame of the chest. e = how far the upper arm is raised (deg)
    key=(round(e*2)/2,round(prot*2)/2,round(elev*2)/2)
    if key in GC:return GC[key]
    e,prot,elev=key;up=.44*(lambda x:x*x/(x+18))(max(0,e-8));ce=.13*max(0,e-15)+elev;cr=-prot+.10*max(0,e-20)
    Rc=ry(rad(cr))@rz(rad(ce));ac=C['clavL']+Rc@(C['scapL']-C['clavL']);Rn=lambda a:Ro.from_rotvec(NS*a).as_matrix()
    def rot(x):return ry(x[0])@Ro.from_rotvec(LS*x[1]).as_matrix()@Rn(rad(up))
    def cost(x):p=ac+(SPm-C['scapL'])@rot(x).T;return np.r_[(field(p)-D0)*30,.35*(x[0]+rad(prot)*.5),.35*x[1]]
    r=least_squares(cost,[0,0],bounds=([-.7,-.45],[.9,.45]));R_=rot(r.x);d=(field(ac+(SPm-C['scapL'])@R_.T)-D0)*1e3;GC[key]=(Rc,ac,R_,np.abs(d).max(),r.x);return GC[key]
class Up(Body):
    def __init__(s):s.f={};s.log={}
    def _put(s,S,d):
        for k,(a,p) in d.items():s.f[k+S]=(a,p) if S=='L' else (M@a@M,flip(p))
    def _chest(s,S):T,c=s.f['thorax'];return (T,c) if S=='L' else (M@T@M,flip(c))
    def shoulder(s,S,e,prot,elev):
        T,c=s._chest(S);Rc,ac,Rs,err,_=girdle(e,prot,elev);w=lambda p:c+T@(p-C['thorax']);s.err=max(getattr(s,'err',0),err)
        s._put(S,dict(clav=(T@Rc,w(C['clavL'])),scap=(T@Rs,w(ac))));return w(ac)+T@Rs@(C['humL']-C['scapL'])
    # left-hand conventions: t = where the thumb end of the hand points along the bar; fingers run on from the forearm, bent back by ext
    def reach(s,S,target,pole,t=None,ext=0,prot=0,elev=0,hand=None,palm=False):
        T,c=s._chest(S);e=getattr(s,'e'+S,40.);W=None;r0=un(C['ulnaL']-C['humL']);f0=un(C['handL']-C['ulnaL'])
        for it in range(60):
            Sh=s.shoulder(S,e,prot,elev);b=target(Sh) if callable(target) else target;po=pole(Sh) if callable(pole) else pole
            if W is None:W=b if palm else b+un(Sh-b)*.08
            E,q,r=two(Sh,W,LA,LF,po);W_=E+un(W-E)*LF;d=un(E-Sh);fd=un(W_-E);e=np.degrees(np.arccos(np.clip(d@(T@V3(0,-1,0)),-1,1)))
            u=un(W-Sh);ax=un(np.cross(u,q));Rhu=basis(d,np.cross(ax,d))@basis(r0,np.cross(X,r0)).T
            cur=Rhu@f0;a_=np.cross(cur,fd);n=np.linalg.norm(a_);Ru=(Ro.from_rotvec(a_/n*np.arctan2(n,cur@fd)).as_matrix() if n>1e-7 else IN)@Rhu
            if hand is not None:Rh=hand
            else:
                x=un(t);f=un(fd-(fd@x)*x);f=Ro.from_rotvec(x*rad(ext)).as_matrix()@f;y=-f;Rh=np.stack([x,y,np.cross(x,y)],1)
            Wn=b if palm else b-Rh@GRIP
            qx=Ro.from_matrix(Ru.T@Rh).as_quat();pr=2*np.arctan2(qx[:3]@FA,qx[3]);pr=(pr+np.pi)%(2*np.pi)-np.pi
            if pr<-rad(60):pr+=2*np.pi
            Rr=Ru@Ro.from_rotvec(FA*np.clip(pr,-rad(8),rad(172))).as_matrix();r_=E+Ru@(C['radL']-C['ulnaL']);W2=r_+Rr@(C['handL']-C['radL']);er=Wn-W2
            if it>8 and np.linalg.norm(er)<2e-5:break
            W=W+.7*er
            if np.linalg.norm(W-Sh)>(LA+LF)*.9995:W=Sh+un(W-Sh)*(LA+LF)*.9995
        rel=Ro.from_matrix(Rr.T@Rh).as_rotvec(degrees=True);setattr(s,'e'+S,e);s._put(S,dict(hum=(Rhu,Sh),ulna=(Ru,E),rad=(Rr,r_),hand=(Rh,W2)))
        s.log[S]=dict(elev=e,elbow=np.degrees(np.arccos(np.clip(d@fd,-1,1))),pron=np.degrees(pr),wflex=rel[0],wdev=rel[2],wtw=rel[1],reach=r,gap=1e3*np.linalg.norm(er),wr=0);return Sh,b
    def both(s,target,pole,**k):
        for S in 'LR':o=s.reach(S,target,pole,**k)
        return o
    def carry(s,e=10):   # arms unused
        for S in 'LR':
            Sh=s.shoulder(S,e,0,0);T,c=s._chest(S);s._put(S,{k:(T,Sh+T@(C[k+'L']-C['humL'])) for k in('hum','ulna','rad','hand')})
def stand(b,pel,lean=0,chest=None,head=None,w=.105,toe=8,kn=.05,z=0.):
    chest=lean if chest is None else chest;head=0 if head is None else head;b.trunk(pel,lean,chest,head)
    r=b.leg('L',V3(w,AY,z),ry(rad(toe)),V3(kn,0,1.));b.leg('R',V3(-w,AY,z),ry(-rad(toe)),V3(-kn,0,1.));return r
ZB=np.load('v11/body.npz');SV=ZB['V'];J_=ZB['J'].astype(int);W_=ZB['W'];ARMB=[BN.index(k+S) for k in('hum','ulna','rad','hand') for S in 'LR'];arm_=(W_*np.isin(J_,ARMB)).sum(1)>.30;TR=~arm_
CB=np.array([C[b] for b in BN])
def skinned(f,m=TR):
    R_=np.array([f[b][0] for b in BN]);P_=np.array([f[b][1] for b in BN]);v=SV[m];j=J_[m];w=W_[m];return np.einsum('vk,vkij,vkj->vi',w,R_[j],v[:,None]-CB[j])+np.einsum('vk,vkj->vj',w,P_[j])
def pack(FR):
    m0.BN=BN;return m0.pack(FR)
def surf(b,axis,sel,dirn):   # how far the body reaches along dirn inside a window (for bars that touch the chest)
    pass
def report(n,FR,LG,bars=None,rad_=.02):
    g=lambda k:np.array([l[k] for l in LG]);P=np.array([[f[b][1] for b in BN] for f in FR])
    print('%-9s elbow %.0f..%.0f arm %.0f..%.0f pron %.0f..%.0f wrist %.0f..%.0f dev %.0f..%.0f reach %.3f gap %.2f wr %.1f step %.1f mm'%(n,g('elbow').min(),g('elbow').max(),g('elev').min(),g('elev').max(),g('pron').min(),g('pron').max(),g('wflex').min(),g('wflex').max(),g('wdev').min(),g('wdev').max(),g('reach').max(),g('gap').max(),g('wr').max(),(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=2).max()*1e3)))
    if bars is not None:   # closest approach of a straight bar (two end points a frame) to the trunk, head and legs
        o=[]
        for i in range(0,len(FR),6):
            v=skinned(FR[i]);a,c=bars[i];u=c-a;t=np.clip(((v-a)@u)/(u@u),0,1);d=np.linalg.norm(v-a-t[:,None]*u,axis=1);k=d.argmin();o.append((d[k]-rad_,*SV[TR][k]))
        o=np.array(o);k=o[:,0].argmin();print('          bar to body: min %.0f mm at frame %d, body spot'%(o[k,0]*1e3,k*6),o[k,1:].round(2),' at ends/middle',(o[[0,len(o)//2],0]*1e3).round())
line=lambda y,z,h=.6:(V3(-h,y,z),V3(h,y,z))
OV=V3(-1,0,0)   # overhand on a level bar: thumbs towards each other
FLAT=V3(0,.548,-.02)
def lying(b,arch=5):   # on a flat bench, feet on the floor
    b.trunk(FLAT,rad(-90+arch),rad(-90-arch*.8),rad(-86));A=V3(.235,AY,.36);b.leg('L',A,ry(rad(20)),V3(.35,1,.35));b.leg('R',flip(A),ry(-rad(20)),V3(-.35,1,.35))
def bench():
    s_=1-rep_(.05,.42,.50,.90);FR=[];LG=[];BA=[]   # 1 = arms straight, 0 = bar on the chest
    b=Up();lying(b);b.carry(60);v=skinned(b.f);rz_=SV[TR];sel=(np.abs(v[:,0])<.10)&(np.abs(rz_[:,1]-1.255)<.02);lo=v[sel][:,1].max()+.020;zc=v[sel][:,2].mean();sh=b.shoulder('L',70,-14,-2)
    print('chest top',lo.round(3),zc.round(3),'shoulder',sh.round(3))
    for s in s_:
        b=Up();lying(b);y=lo+(sh[1]+.560-lo)*s;z=zc+(sh[2]+.035-zc)*(s**1.25);bar=V3(.335,y,z)
        b.both(bar,V3(.85,-1,.55),t=OV,ext=20,prot=-14,elev=-2);FR.append(b.f);LG.append(b.log['L']);BA.append([y,z])
    report('bench',FR,LG,[line(*q) for q in BA],.014);return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def fly():
    s_=1-rep_(.05,.44,.52,.92);FR=[];LG=[];H=[]
    for s in s_:
        b=Up();lying(b);ph=rad(12)+rad(80)*(1-s);d=V3(np.sin(ph),np.cos(ph),.10);d=un(d);po=V3(np.cos(ph),-np.sin(ph),.15);t=un(V3(0,0,-1)+.0*d);R_=.555-.012*(1-s)
        sh,h=b.both(lambda Sh:Sh+d*R_,po,t=t,ext=8,prot=-10-4*(1-s)+8*s,elev=0);FR.append(b.f);LG.append(b.log['L']);H.append(b.f['handL'])
    report('fly',FR,LG);return dict(frames=pack(FR)),FR
hv=SV[(W_*np.isin(J_,[BN.index('handL')])).sum(1)>.9];hv=hv[(hv[:,1]<.880)&(hv[:,1]>.835)&(hv[:,0]<.285)];PALM=np.quantile(hv[:,2],.97)-C['handL'][2];print('palm depth',PALM.round(3))
def pushup():
    s_=1-rep_(.05,.44,.50,.90);FR=[];LG=[];ball=V3(.085,.030,0);tf=C['toeL']-C['footL'];HZ=None;Rhand=np.stack([V3(-1,0,0),V3(0,0,-1),V3(0,-1,0)],1)@Ro.from_rotvec([0,0,0]).as_matrix()
    def make(th,s):
        b=Up();lean=np.pi/2-th;Rf=rx(lean-rad(16));A=ball-Rf@tf;H=A+(l1+l2)*.9985*V3(0,np.sin(th),np.cos(th));H=V3(.087,H[1],H[2]);P=rx(lean);pel=H-P@(C['thighL']-C['pelvis']);b.trunk(pel,lean,lean-rad(1),lean-rad(20))
        for S,g in(('L',lambda v:v),('R',flip)):b.leg(S,g(A),Rf,g(V3(.03,-1,.15)),toe=rx(rad(6)))
        return b
    top=brentq(lambda t:make(t,1).f['thorax'][1][1]+(rx(np.pi/2-t-rad(1))@(C['humL']-C['thorax']))[1]-.556,rad(8),rad(40));bot=brentq(lambda t:make(t,0).f['thorax'][1][1]+(rx(np.pi/2-t-rad(1))@(C['humL']-C['thorax']))[1]-.190,rad(-8),rad(30))
    b=make(top,1);HZ=(b.shoulder('L',85,4,0))[2]-.045;print('plank angle',np.degrees([bot,top]).round(1),'hands z',HZ.round(3))
    for s in s_:
        b=make(bot+(top-bot)*s,s);w=V3(.262,PALM-.004,HZ-.03);b.both(w,V3(.75,.25,-1),hand=Rhand,palm=True,prot=-10+22*s,elev=0);FR.append(b.f);LG.append(b.log['L'])
    report('pushup',FR,LG);v=skinned(FR[56]);print('          lowest body point at bottom mm',(v[SV[TR][:,1]>1.0][:,1].min()*1e3).round(),'toes',(v[:,1].min()*1e3).round());return dict(frames=pack(FR)),FR
BY=2.12
def pullup():
    s_=rep_(.05,.42,.52,.94);FR=[];LG=[]
    for s in s_:
        b=Up();ln=-rad(4)-rad(13)*s;shy=BY-.612+.505*s;shz=-.035-.135*sm(0,.9,s);P=rx(ln);pel=V3(0,shy,shz)-P@(V3(0,C['humL'][1],C['humL'][2])-C['pelvis'])
        b.trunk(pel,ln+rad(2),ln,ln*.3-rad(9)*s)
        for S,g,k in(('L',lambda v:v,0),('R',flip,1)):
            H=pel+rx(ln+rad(2))@(g(C['thighL'])-C['pelvis']);ta=rad(4)-rad(9)*s;kn=rad(58)+rad(6)*k;d1=rx(ta)@V3(0,-1,0);d2=rx(ta+kn)@V3(0,-1,0);A=H+d1*l1+d2*l2;A[0]=(1 if S=='L' else -1)*(.060)
            b.leg(S,A,rx(ta+kn+rad(28)),V3(.05*(1 if S=='L' else -1),0,1))
        b.both(V3(.315,BY,0),V3(1,-.75,.50),t=OV,ext=4,prot=2-14*s,elev=7*(1-s)-6*s);FR.append(b.f);LG.append(b.log['L'])
    report('pullup',FR,LG,[line(BY,0)]*N,.016);return dict(frames=pack(FR),y=BY),FR
PSEAT=V3(0,.500,-.05)
def pulldown():
    s_=rep_(.05,.42,.50,.94);FR=[];LG=[];BA=[]
    for s in s_:
        b=Up();ln=-rad(7)-rad(13)*s;b.trunk(PSEAT,ln+rad(2),ln,ln*.35-rad(6)*s);A=V3(.15,AY,.33);b.leg('L',A,ry(rad(8)),V3(.1,1,.6));b.leg('R',flip(A),ry(-rad(8)),V3(-.1,1,.6))
        T,c=b.f['thorax'];S0=c+T@(C['humL']-C['thorax']);top=V3(.375,S0[1]+.570,.075);bot=V3(.375,S0[1]+.010,S0[2]+.150);p=top+(bot-top)*s;p[2]+=.05*np.sin(np.pi*s)
        b.both(p,V3(1,-.8,.05),t=OV,ext=4,prot=2-14*s,elev=8*(1-s)-6*s);FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    report('pulldown',FR,LG,[line(*q) for q in BA],.013);return dict(frames=pack(FR),bar=np.round(BA,4).tolist(),hip=PSEAT.tolist()),FR
RSEAT=V3(0,.470,-.10)
def row():
    s_=rep_(.05,.40,.50,.93);FR=[];LG=[];BA=[]
    for s in s_:
        b=Up();ln=rad(16)-rad(21)*s;b.trunk(RSEAT,ln*.7,ln,ln*.4);A=V3(.13,.385,.605);b.leg('L',A,ry(rad(5))@rx(-rad(28)),V3(.12,1,.1));b.leg('R',flip(A),ry(-rad(5))@rx(-rad(28)),V3(-.12,1,.1))
        T,c=b.f['thorax'];S0=c+T@(C['humL']-C['thorax']);far=V3(.058,S0[1]-.215,S0[2]+.545);v=RSEAT+rx(ln)@(V3(0,1.10,.150)-C['pelvis']);near=V3(.058,v[1],v[2]+.035);p=far+(near-far)*s
        b.both(p,V3(.42,-1,-.35),t=un(V3(0,1,.10)),ext=2,prot=13-27*s,elev=2-4*s);FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    report('row',FR,LG,[(V3(0,q[0]-.06,q[1]),V3(0,q[0]+.06,q[1])) for q in BA],.012);return dict(frames=pack(FR),bar=np.round(BA,4).tolist(),hip=RSEAT.tolist()),FR
def bentrow():
    s_=rep_(.05,.40,.48,.92);FR=[];LG=[];BA=[];A=V3(.125,AY,0);lean0=rad(58);kn=rad(27)
    def make(a,s):
        ln=lean0-rad(4)*s;K=A+V3(0,np.cos(a),np.sin(a))*l2;H=K+V3(0,np.cos(kn-a),-np.sin(kn-a))*l1;pel=V3(0,H[1],H[2])-rx(ln)@(V3(0,*C['thighL'][1:])-C['pelvis']);b=Up();b.trunk(pel,ln,ln-rad(2),ln-rad(28));b.leg('L',A,ry(rad(8)),V3(.08,0,1));b.leg('R',flip(A),ry(-rad(8)),V3(-.08,0,1))
        T,c=b.f['thorax'];S0=c+T@(C['humL']-C['thorax']);low=V3(.275,S0[1]-.585,S0[2]-.030);v=c+T@(V3(0,1.135,.128)-C['thorax'])+T@V3(0,0,.024);p=low+(V3(.275,v[1],v[2])-low)*s;p[2]+=.012*np.sin(np.pi*s);return b,p
    aa=[brentq(lambda a:(lambda q:q[0].com_([(BARM,q[1]*V3(0,1,1))])[2]-.045)(make(a,s)),rad(-20),rad(35)) for s in(0,1)]
    for s in s_:
        b,p=make(aa[0]+(aa[1]-aa[0])*s,s);b.both(p,V3(.55,.75,-.75),t=OV,ext=2,prot=9-23*s,elev=0);FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    report('bentrow',FR,LG,[line(*q) for q in BA],.014);return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def com_(s,extra=()):   # weight centre before the arms are placed: arms counted at the shoulders, hanging
    f=s.f;mid=lambda a,b:(a+b)/2;T,c=f['thorax'];P=f['pelvis'][1];tot=.434*(mid(c,P)+T@V3(0,.08,.01))+.081*(f['head'][1]+f['head'][0]@V3(0,.1,.02));m=.515
    for S in 'LR':g=lambda n:f[n+S][1];tot=tot+.1*mid(g('thigh'),g('shank'))+.0465*mid(g('shank'),g('foot'))+.0145*mid(g('foot'),g('toe'))+.05*(c+T@(C['hum'+S]-C['thorax'])+V3(0,-.25,0));m+=.211
    for w,p in extra:tot=tot+w*p;m+=w
    return tot/m
Up.com_=com_
def shrug():
    s_=rep_(.06,.38,.52,.90);FR=[];LG=[]
    for s in s_:
        b=Up();stand(b,V3(0,PY-.004,0),0,rad(1.5),0,z=-.01)
        b.both(lambda Sh:Sh+V3(.100,-.580,.012),V3(.35,0,-1),t=V3(-.10,0,1),ext=0,prot=-3*s,elev=-1+24*s);FR.append(b.f);LG.append(b.log['L'])
    report('shrug',FR,LG,[(b_['handL'][1]+b_['handL'][0]@(GRIP+V3(-.12,0,0)),b_['handL'][1]+b_['handL'][0]@(GRIP+V3(.12,0,0))) for b_ in FR],.05);return dict(frames=pack(FR)),FR
def ohp():
    s_=rep_(.05,.44,.54,.94);FR=[];LG=[];BA=[]
    for s in s_:
        b=Up();bk=1-sm(.35,.95,s);ln=-rad(4.5)*bk;stand(b,V3(0,PY-.006,.022*bk),ln*.4,ln*1.6,-rad(7)*np.sin(np.pi*min(1,s*1.5))**2-rad(2),w=.14,toe=12,z=0)
        T,c=b.f['thorax'];S0=c+T@(C['humL']-C['thorax']);y=S0[1]+.012+float(os.environ.get('OHTOP','.605'))*s+.028*s;z=S0[2]+.148-(.130)*sm(.40,1.0,s);p=V3(float(os.environ.get('OHGX','.285')),y,z)
        b.both(p,V3(float(os.environ.get('OHPX','1.1')),-1,float(os.environ.get('OHPZ','.62'))),t=OV,ext=20,prot=3-3*s,elev=6*s);FR.append(b.f);LG.append(b.log['L']);BA.append(p[1:])
    report('ohp',FR,LG,[line(*q) for q in BA],.014);return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
def latraise():
    s_=rep_(.05,.42,.50,.92);FR=[];LG=[]
    for s in s_:
        b=Up();stand(b,V3(0,PY-.006,-.012),rad(3),rad(5),rad(1),z=-.01);a=rad(11)+rad(77)*s;fw=.10+.22*s;d=un(V3(np.sin(a),-np.cos(a),fw*np.sin(a)+.02));R_=.592
        b.both(lambda Sh:Sh+d*R_,lambda Sh:V3(np.cos(a)*.1,np.sin(a)*.1,-1),t=un(V3(-.18-.0*s,0,1)),ext=0,prot=1,elev=2*s);FR.append(b.f);LG.append(b.log['L'])
    report('latraise',FR,LG,[(b_['handL'][1]+b_['handL'][0]@(GRIP+V3(-.10,0,0)),b_['handL'][1]+b_['handL'][0]@(GRIP+V3(.10,0,0))) for b_ in FR],.045);return dict(frames=pack(FR)),FR
def curl():
    s_=rep_(.05,.42,.50,.93);FR=[];LG=[]
    for s in s_:
        b=Up();stand(b,V3(0,PY-.004,-.004),0,rad(1.5),0,z=-.01);fl=rad(3)+rad(13)*s;el=rad(10)+rad(122)*s;ab=rad(10);d=un(V3(np.sin(ab),-np.cos(fl)*np.cos(ab),np.sin(fl)));f=un(V3(np.sin(ab)*(1-1.2*s),-np.cos(fl+el),np.sin(fl+el)))
        tw=sm(.10,.60,s);t=un(V3(np.sin(tw*np.pi/2)*1.0+.02,0,np.cos(tw*np.pi/2)));t=un(t-(t@f)*f)
        def tg(Sh):
            W=Sh+d*LA+f*LF;y=-f;x=t;Rh=np.stack([x,y,np.cross(x,y)],1);return W+Rh@GRIP
        b.both(tg,lambda Sh:un(d-f*.98+V3(0,0,-1e-3)) if el>rad(15) else V3(.1,0,-1),t=t,ext=0,prot=0,elev=0);FR.append(b.f);LG.append(b.log['L'])
    report('curl',FR,LG,[(b_['handL'][1]+b_['handL'][0]@(GRIP+V3(-.10,0,0)),b_['handL'][1]+b_['handL'][0]@(GRIP+V3(.10,0,0))) for b_ in FR],.045);return dict(frames=pack(FR)),FR
def pushdown():
    s_=rep_(.05,.38,.48,.92);FR=[];LG=[];BA=[]
    for s in s_:
        b=Up();stand(b,V3(0,PY-.012,-.035),rad(8),rad(11),rad(6),w=.12,z=0.);T,c=b.f['thorax'];S0=c+T@(C['humL']-C['thorax']);fl=rad(2);el=rad(100)-rad(90)*s;E=S0+V3(.035,-np.cos(fl)*LA*.99,np.sin(fl)*LA+.0);f=un(V3(-.10,-np.cos(el+fl),np.sin(el+fl)));p=E+f*(LF+.078);p[0]=.165;dp=p-S0;p[2]+=.012
        b.both(lambda Sh:Sh+(p-S0),V3(.35,-.35,-1),t=OV,ext=6,prot=2,elev=-2);FR.append(b.f);LG.append(b.log['L']);h_=b.f['handL'];BA.append((h_[1]+h_[0]@GRIP)[1:])
    report('pushdown',FR,LG,[line(*q,.24) for q in BA],.014);return dict(frames=pack(FR),bar=np.round(BA,4).tolist()),FR
ALL='bench pushup fly pullup pulldown row bentrow shrug ohp latraise curl pushdown'.split()
if __name__=='__main__':
    for e in(0,45,90,135,165):print('blade at arm',e,'ribs mm %.1f'%girdle(e)[3],'turn/tilt',np.degrees(girdle(e)[4]).round())
    for n in sys.argv[1:] or ALL:d,FR=globals()[n]();json.dump(d,open('v11/mov/%s.json'%n,'w'),separators=(',',':'))
