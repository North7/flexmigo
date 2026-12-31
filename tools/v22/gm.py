# good morning with the arms solved the way the back squat's are (mov2.py): the shirt sat wrong on the shoulders with the newer arm solver. python v22/gm.py -> v22/mov/goodmorning.json
import sys,json;sys.argv=sys.argv[:1];sys.path.insert(0,'.')
from mov2 import *
def goodmorning():   # bar on the upper back, knees only unlocked: the hips go back and the trunk comes down to about level
    s_=sm(.04,.46,PH)*(1-sm(.52,.92,PH));FR=[];BAR=[];A=np.array([.12,AY,0]);t0=rad(10);M=40/70
    def make(s,sh):
        L=rad(3)+rad(68)*s;kn=rad(6)+rad(16)*s;th=kn-sh;hy=AY+l2*np.cos(sh)+l1*np.cos(th)-.004;hz=l2*np.sin(sh)*np.cos(t0)-l1*np.sin(th)*.955;b=Body();b.trunk(np.array([0,hy,hz]),L*.80,L-rad(1),L*.35-rad(3));[hang(b,S,0,rad(120),rad(35),0,rad(78)) for S in'LR']
        b.leg('L',A,ry(t0),np.array([.18,.0,1.]));b.leg('R',flip(A),ry(-t0),np.array([-.18,0,1.]));T,C=b.f['thorax'];return b,C+T@(RACK-c0['thorax']),L
    def shin(s):   # how far the shins tip back: whatever keeps the weight over the middle of the foot
        g=lambda x:(lambda q:q[0].com([(M,q[1])])[2]-.05)(make(s,x));xs=np.linspace(rad(-30),rad(20),21);gs=[g(x) for x in xs];i=[q for q in range(20) if gs[q]*gs[q+1]<0]
        return brentq(g,xs[i[0]],xs[i[0]+1],xtol=1e-4) if i else xs[int(np.argmin(np.abs(gs)))]
    SH=[shin(s) for s in s_]
    def st(i):b,bar,L=make(s_[i],SH[i]);T=b.f['thorax'][0];return b,bar+T@np.array([.36,0,0]),T@rx(rad(-20))@rz(np.pi-rad(12))
    po=lambda i:rx(make(s_[i],SH[i])[2])@np.array([1.2,-1.,-.45]);p=fit(st,[0,60],po);E=[]
    for i,s in enumerate(s_):
        b,h,Rh=st(i);bar=make(s,SH[i])[1];E.append(both(b,p,h,Rh,po(i)));FR.append(b.f);BAR.append(bar[1:])
    print('goodmorning shin',np.degrees(min(SH)).round(),np.degrees(max(SH)).round(),'grip mm',max(E)*1e3,'bones',len(pack(FR)));return dict(frames=pack(FR),bar=np.round(BAR,4).tolist())
json.dump(goodmorning(),open('v22/mov/goodmorning.json','w'),separators=(',',':'))
