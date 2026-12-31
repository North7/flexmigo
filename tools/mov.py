# three gym movements on our rig: forward lunge (left then right), barbell Romanian deadlift, 45 degree leg press.
# Joint paths are our own estimate from how the exercise is normally coached; only geometry (feet planted, reach, balance) is solved.
import json,numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation as Ro
R=json.load(open('rig.json'));c0={k:np.array(v,float) for k,v in R['c0'].items()};BN=R['bones'];rad=np.radians;N=120
rx,ry,rz=[(lambda ax:lambda a:Ro.from_euler(ax,a).as_matrix())(k) for k in 'xyz'];X=np.array([1.,0,0]);un=lambda v:v/np.linalg.norm(v)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t**3*(t*(6*t-15)+10)
l1=np.linalg.norm(c0['shankL']-c0['thighL']);l2=np.linalg.norm(c0['footL']-c0['shankL'])
def basis(u,h):h=h-(h@u)*u;h=un(h);return np.stack([h,u,np.cross(h,u)],1)
def seg(r,q,h):return basis(un(q),h)@basis(un(r),X).T
def two(H,A,a,b,pole):
    d=A-H;L=np.linalg.norm(d);Lc=min(L,(a+b)*.9998);u=d/L;p=(a*a-b*b+Lc*Lc)/(2*Lc);h=np.sqrt(max(a*a-p*p,0));q=pole-(pole@u)*u;q=un(q);return H+u*p+q*h,q,L/(a+b)
flip=lambda v:v*np.array([-1.,1,1]);M=np.diag([-1.,1,1])
class Body:
    def __init__(s):s.f={}
    def trunk(s,pel,lean,chest,head,yaw=0):
        P=ry(yaw)@rx(lean);s.f['pelvis']=(P,pel);T=ry(yaw)@rx(chest);C=pel+P@(c0['thorax']-c0['pelvis']);s.f['thorax']=(T,C);s.f['head']=(ry(yaw)@rx(head),C+T@(c0['head']-c0['thorax']))
    def leg(s,S,A,Rf,pole,toe=None):
        g=(lambda v:v) if S=='L' else flip;P,pel=s.f['pelvis'];H=pel+P@(g(c0['thighL'])-c0['pelvis']);K,q,r=two(H,A,l1,l2,pole);h=np.cross(q,un(H-A)) if 0 else np.cross(un(q),un(A-H))
        if h[0]<0:h=-h
        Rt=seg(g(c0['shankL']-c0['thighL']),K-H,h);Rs=seg(g(c0['footL']-c0['shankL']),A-K,h);k=np.arccos(np.clip(un(K-H)@un(A-K),-1,1))
        s.f['thigh'+S]=(Rt,H);s.f['shank'+S]=(Rs,K);s.f['foot'+S]=(Rf,A);s.f['toe'+S]=(Rf if toe is None else toe,A+Rf@g(c0['toeL']-c0['footL']));Q=Rt@rx(k*.62);s.f['pat'+S]=(Q,K+Q@np.array([0,0,-.010*min(k,1.)]));return k,r,H,K
    def arm(s,S,Wr,Rh,pole,roll,pron):   # wrist place + hand turn; roll = share of the turn taken by the upper arm (radians about its length)
        g=(lambda v:v) if S=='L' else flip;sg=1 if S=='L' else -1;T,C=s.f['thorax'];Sh=C+T@(g(c0['humL'])-c0['thorax'])
        a=np.linalg.norm(c0['ulnaL']-c0['humL']);fw=c0['handL']-c0['ulnaL'];b=np.linalg.norm(fw);E,q,r=two(Sh,Wr,a,b,pole);Wr=E+un(Wr-E)*b
        # upper arm: along its line, turned about it; the hinge axis follows the bend when there is one
        d=un(E-Sh);r0=un(g(c0['ulnaL']-c0['humL']));sw=Ro.align_vectors([d],[r0])[0].as_matrix();Rh_=Ro.from_rotvec(d*roll*sg).as_matrix()@sw
        fd=un(Wr-E);cur=Rh_@un(g(fw));ax=np.cross(cur,fd);n=np.linalg.norm(ax);bend=Ro.from_rotvec(ax/n*np.arctan2(n,cur@fd)).as_matrix() if n>1e-6 else np.eye(3);Ru=bend@Rh_
        r_=E+Ru@g(c0['radL']-c0['ulnaL']);fa=np.array(R['foreaxis']);Rr=Ru@Ro.from_rotvec(g(fa)/np.linalg.norm(fa)*pron*sg).as_matrix();W2=r_+Rr@g(c0['handL']-c0['radL'])
        s.f['hum'+S]=(Rh_,Sh);s.f['ulna'+S]=(Ru,E);s.f['rad'+S]=(Rr,r_);s.f['hand'+S]=(Rr if Rh is None else Rh,W2);return r,W2
    def com(s,extra=()):
        f=s.f;mid=lambda a,b:(a+b)/2;T,C=f['thorax'];P=f['pelvis'][1];tot=.434*(mid(C,P)+T@np.array([0,.08,.01]))+.081*(f['head'][1]+f['head'][0]@np.array([0,.1,.02]));m=.515
        for S in'LR':
            g=lambda n:f[n+S][1];tot=tot+.1*mid(g('thigh'),g('shank'))+.0465*mid(g('shank'),g('foot'))+.0145*mid(g('foot'),g('toe'))+.028*mid(g('hum'),g('ulna'))+.022*mid(g('ulna'),g('hand'));m+=.211
        for w,p in extra:tot=tot+w*p;m+=w
        return tot/m
def hang(b,S,flex,el,ab,roll,pron,wob=0):  # free hanging arm given by angles
    g=(lambda v:v) if S=='L' else flip;sg=1 if S=='L' else -1;T,C=b.f['thorax'];Sh=C+T@(g(c0['humL'])-c0['thorax']);H=rx(-flex)@rz(sg*ab)@ry(-sg*roll);U_=H@rx(-el);E=Sh+H@g(c0['ulnaL']-c0['humL'])
    fa=np.array(R['foreaxis']);Q=U_@Ro.from_rotvec(g(fa)/np.linalg.norm(fa)*pron*sg).as_matrix();r=E+U_@g(c0['radL']-c0['ulnaL']);b.f['hum'+S]=(H,Sh);b.f['ulna'+S]=(U_,E);b.f['rad'+S]=(Q,r);b.f['hand'+S]=(Q,r+Q@g(c0['handL']-c0['radL']))
def mirror(f):return {(k[:-1]+('R' if k[-1]=='L' else 'L') if k[:-1] in('thigh','pat','shank','foot','toe','hum','ulna','rad','hand') else k):(M@a@M,flip(p)) for k,(a,p) in f.items()}
def pack(FR):
    o=[]
    for n in BN:
        q=np.array([Ro.from_matrix(f[n][0]).as_quat() for f in FR]);c=np.array([f[n][1] for f in FR])
        for i in range(1,len(q)):
            if q[i]@q[i-1]<0:q[i]*=-1
        o.append(np.c_[q,c].round(5).tolist())
    return o
AY=c0['footL'][1];PY=c0['pelvis'][1]
# ---------- lunge. The back foot stays on the ball of the foot; the front foot lands flat
def lunge():
    ST=.86;Z0=-.40;n=N//2;FR=[];rep=[];toe=c0['toeL']-c0['footL']
    for i in range(n):
        u=i/n;go=sm(.05,.27,u)*(1-sm(.66,.92,u));lift=np.sin(np.pi*np.clip((u-.05)/.22,0,1))**2*.075+np.sin(np.pi*np.clip((u-.66)/.26,0,1))**2*.085
        dn=sm(.20,.46,u)*(1-sm(.51,.76,u));b=Body()
        pz=Z0+.025+.53*(.80*sm(.05,.29,u)+.20*sm(.24,.46,u))*(1-(.18*sm(.52,.68,u)+.82*sm(.62,.93,u)));y=PY-.012-.365*dn-.045*go*(1-dn)
        fz=Z0+ST*go;pit=rad(14)*np.sin(np.pi*np.clip((u-.14)/.13,0,1))**2-rad(18)*np.sin(np.pi*np.clip((u-.64)/.10,0,1))**2  # toes up before landing, push off from the heel after
        heel=rad(62)*dn+rad(30)*go*(1-dn);Rb=rx(heel);tb=np.array([-.092,c0['toeL'][1],Z0+toe[2]]);Ab=tb-Rb@flip(toe)
        L=.9985*(l1+l2);hip=lambda y,s:np.array([.087*s,y,pz]);Af=np.array([.092,AY+lift,fz])
        for _ in range(3):
            for A,s in((Af,1),(Ab,-1)):
                h=np.hypot(A[0]-.087*s,A[2]-pz);y=min(y,A[1]+np.sqrt(max(L*L-h*h,0)))
        b.trunk(np.array([0,y,pz]),rad(5)*go+rad(3)*dn,rad(3)+rad(6)*dn+rad(2)*go,rad(3)*dn)
        k,r,H,K=b.leg('L',Af,ry(rad(4))@rx(-pit),np.array([.06,.1,1.]));k2,r2,H2,K2=b.leg('R',Ab,Rb,np.array([-.03,-.25*dn,1.]),toe=np.eye(3))
        for S,a in(('L',-.5),('R',1.)):hang(b,S,rad(5)+rad(10)*a*go*(1-.5*dn)-rad(3)*dn,rad(14)+rad(6)*go,rad(8)+rad(5)*dn,rad(8),rad(78))
        FR.append(b.f);rep.append([np.degrees(k),np.degrees(k2),r,r2,K2[1],K[2]-fz,b.com()[2]-fz,y])
    rep=np.array(rep);j=int(rep[:,0].argmax());print('lunge bottom u',j/n,'front knee %.0f back knee %.0f reach %.3f %.3f back knee height %.3f knee past ankle %.3f'%tuple(rep[j,:6]),'max reach',rep[:,2:4].max(0).round(4),'min back knee y',rep[:,4].min().round(3))
    FR=FR+[mirror(f) for f in FR];return dict(frames=pack(FR)),FR
# ---------- hand around a bar: the bar centre in the hand's own resting frame
GRIP=np.array([.2600,.8120,.0805])-c0['handL']
def grip(b,S,bar,Rh,pole,roll,pron):
    g=(lambda v:v) if S=='L' else flip;W=bar-Rh@g(GRIP);Q=W.copy()
    for _ in range(14):r,W2=b.arm(S,Q,Rh,pole,roll,pron);Q=Q+(W-W2)
    r,W2=b.arm(S,Q,Rh,pole,roll,pron);return r,np.linalg.norm(W2-W)
# ---------- Romanian deadlift: hips back, knees nearly still, bar brushing the legs, whole weight over the middle of the foot
BARM=60/70;BR=.014
def rdl():
    p=np.arange(N)/N;s_=sm(.04,.46,p)*(1-sm(.52,.90,p));FR=[];BAR=[];rep=[];z0=np.array([.115,AY,0.]);La=np.linalg.norm(c0['ulnaL']-c0['humL'])+np.linalg.norm(c0['handL']-c0['ulnaL'])
    for s in s_:
        lean=rad(72)*s+rad(2)*(1-s);ch=rad(77)*s+rad(1)*(1-s);hd=rad(50)*s;kn=rad(9)+rad(15)*sm(0,.5,s)
        def make(a):
            K=z0+np.array([0,np.cos(a),np.sin(a)])*l2;H=K+np.array([0,np.cos(kn-a),-np.sin(kn-a)])*l1;pel=np.array([0,H[1],H[2]]);pel=pel-rx(lean)@(np.array([0,c0['thighL'][1],c0['thighL'][2]])-c0['pelvis'])
            b=Body();b.trunk(pel,lean,ch,hd);r=b.leg('L',z0,ry(rad(7)),np.array([.05,0,1.]));b.leg('R',flip(z0),ry(-rad(7)),np.array([-.05,0,1.]))
            T,C=b.f['thorax'];Sh=C+T@(c0['humL']-c0['thorax']);gx=.262
            # bar rides on the front of the leg: thigh above the knee, shin below
            def front(y):
                if y>K[1]:t=np.clip((y-K[1])/(H[1]-K[1]),0,1);return K[2]+(H[2]-K[2])*t+.062+.030*sm(0,.65,t)+.004
                t=np.clip((K[1]-y)/(K[1]-z0[1]),0,1);return K[2]+(z0[2]-K[2])*t+.062-.012*sm(0,.7,t)+.004
            Rh=ry(np.pi)
            def gap(y):
                y=float(y);W=np.array([gx,y,front(y)+BR])-Rh@GRIP;return np.linalg.norm(W-Sh)-La*.97
            y=brentq(gap,.15,1.0);bar=np.array([0,y,front(y)+BR]);e=0
            for S,sg in(('L',1),('R',-1)):
                r_,er=grip(b,S,bar+np.array([gx*sg,0,0]),ry(np.pi*sg),np.array([.25*sg,0,-1.]),rad(-72)*-1*-1,rad(104));e=max(e,er)
            return b,bar,r,e
        g=lambda a:(lambda q:q[0].com([(BARM,q[1])])[2]-.045)(make(a));a=brentq(g,rad(-16),rad(22));b,bar,r,e=make(a);FR.append(b.f);BAR.append(bar);rep.append([np.degrees(a),np.degrees(r[0]),bar[1],bar[2],e,b.f['pelvis'][1][2]])
    rep=np.array(rep);print('rdl shank lean',rep[:,0].min().round(1),rep[:,0].max().round(1),'knee',rep[:,1].min().round(),rep[:,1].max().round(),'bar y',rep[:,2].max().round(3),rep[:,2].min().round(3),'bar z',rep[:,3].min().round(3),rep[:,3].max().round(3),'grip err mm',rep[:,4].max()*1e3,'hip z',rep[:,5].min().round(3))
    return dict(frames=pack(FR),bar=np.array(BAR)[:,1:].round(4).tolist()),FR
# ---------- 45 degree leg press: trunk still on the pad, the plate slides along the rail
def press():
    p=np.arange(N)/N;s_=sm(.04,.46,p)*(1-sm(.52,.90,p));FR=[];SL=[];rep=[];pel=np.array([0,.455,-.36]);sd=np.array([0,1,1])/np.sqrt(2);RF=rx(-rad(135))
    tr=-rad(58);H=pel;Lk=lambda k:np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(k));off=np.array([.125,0,0])+.055*np.array([0,1,-1])/np.sqrt(2)   # feet a little above the line of the hips on the plate
    for s in s_:
        k=rad(13)+rad(82)*s
        g=lambda t:np.linalg.norm(off+sd*t-np.array([.087,0,0]))-Lk(k);t=brentq(g,.1,.95);A=pel+off+sd*t;b=Body();b.trunk(pel,tr+rad(4)*s,tr,tr+rad(14))
        r=b.leg('L',A,RF@ry(-rad(0))@ry(rad(9)),np.array([.22,1,-.55]));b.leg('R',flip(A),RF@ry(-rad(9)),np.array([-.22,1,-.55]))
        e=0
        for S,sg in(('L',1),('R',-1)):
            hx=np.array([.315*sg,.455,-.365]);Rh=rx(rad(-38))@ry(-rad(92)*sg)
            q,er=grip(b,S,hx,Rh,np.array([.55*sg,-.25,-1.]),rad(-20),rad(74));e=max(e,er)
        FR.append(b.f);SL.append(t);rep.append([np.degrees(r[0]),e,np.degrees(np.arccos(un(b.f['shankL'][1]-H)@un(rx(tr)@np.array([0,1.,0]))))])
    rep=np.array(rep);SL=np.array(SL);print('press knee',rep[:,0].min().round(),rep[:,0].max().round(),'sled',SL.min().round(3),SL.max().round(3),'grip err mm',rep[:,1].max()*1e3,'thigh-trunk angle',rep[:,2].min().round(),rep[:,2].max().round())
    return dict(frames=pack(FR),sled=SL.round(4).tolist(),hip=pel.tolist()),FR
if __name__=='__main__':
    for n,f in(('lunge',lunge),('rdl',rdl),('press',press)):
        d,FR=f();json.dump(d,open('mov/%s.json'%n,'w'),separators=(',',':'));P=np.array([[f[b][1] for b in BN] for f in FR]);print(n,'max joint step mm/frame',(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=2).max()*1e3).round(1),'planted foot slide mm',[(np.linalg.norm(np.diff(P[:,BN.index(k)],axis=0),axis=1).max()*1e3).round(2) for k in('footL','toeR')])
