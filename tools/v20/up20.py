# three forearm movements, sitting on the end of a flat bench with the forearms resting on the thighs: wrist curl (palms up), reverse wrist curl (palms down), forearm rotation (thumb up, turning out and in).
# Trunk angles follow the sitting pose in Karada Pose (CC0, lib/1068: pelvis 16, chest 27, head 15 degrees forward). The rest is solved on our rig as before: feet planted, forearm laid on the thigh, only the wrist or the forearm moves.
import sys;sys.path[:0]=['v14','v11','.']
from up14 import *
TOP=.4475;HIPY=TOP+.0975          # bench top, and how high the hip joint sits above a pad (same as the machine seats)
def sit(lean=16,chest=27,head=15,w=.172,kz=.012):   # knees wide enough for two dumbbells side by side
    b=B();pel=V3(0,HIPY,0);b.trunk(pel,rad(lean),rad(chest),rad(head))
    for S,g in(('L',1),('R',-1)):b.leg(S,V3(g*w,AY,.435+kz),ry(g*rad(7)),V3(g*.22,.2,1.))
    return b
def rest(b):   # where the wrist and the elbow lie when the forearm rests along the left thigh: wrist just past the knee
    H=b.f['thighL'][1];K=b.f['shankL'][1];u=un(K-H);Wr=K+V3(.004,.092,.050);hb=-un(V3(u[0],0,u[2]));r=.074;E=Wr+hb*np.sqrt(LF*LF-r*r)+V3(0,r,0);return Wr,E,u   # thigh about 9 cm thick over its axis there, forearm 4 cm: the elbow sits 7 cm higher than the wrist
seat=lambda c:sit(lean=16+(c-27)*.32,chest=c,head=11)   # the more the chest leans, the more the pelvis rolls with it; the head lifts a little less
def fit(chest):   # lean of the chest that lets the elbow come down onto the thigh
    b=seat(chest);Wr,E,u=rest(b);b.both(Wr,lambda Sh:un(E-(Sh+Wr)/2),t=V3(1,0,0),palm=True);return np.linalg.norm(b.f['ulnaL'][1]-E),b
def lay():
    c=min(np.arange(20,72,1.),key=lambda c:fit(c)[0]);d,b=fit(c);return c,d
CH,ERR=46.,fit(46.)[0]   # 2026-12-30: laying the whole forearm on the thigh needs 61 degrees of lean and looks hunched; at 46 the forearm rests near the wrist and the elbow stays about 4 cm above the thigh
def move(name,hand):
    FR=[];LG=[]
    for i,ph in enumerate(PH):
        b=seat(CH);Wr,E,u=rest(b);t,ext,dz=hand(ph,u);b.both(Wr+dz,lambda Sh:un(E-(Sh+Wr)/2),t=t,ext=ext,palm=True);FR.append(b.f);LG.append(b.log['L'])
    rep(name,FR,LG,'chest lean %.0f, elbow off its place %.1f mm'%(CH,ERR*1e3));return dict(frames=pack(FR)),FR
S_=rep_(.06,.40,.52,.92)
def wristcurl():   # palms up: the hand hangs back over the knee, then curls up
    return move('wristcurl',lambda ph,u:(V3(1,0,0),38-88*S_[int(round(ph*N))%N],V3(0,0,0)))
def revwrist():    # palms down: the hand hangs, then lifts back
    return move('revwrist',lambda ph,u:(V3(-1,0,0),-36+78*S_[int(round(ph*N))%N],V3(0,-.004,0)))
def forearmrot():  # thumb up; turn the palm up, back through the middle, turn it down, back
    def h(ph,u):a=rad(90-74*np.sin(2*np.pi*ph));x=V3(np.cos(a),np.sin(a),0);return un(x-(x@u)*u),0,V3(0,.004,0)
    return move('forearmrot',h)
if __name__=='__main__':
    for n in sys.argv[1:] or ['wristcurl','revwrist','forearmrot']:
        d,FR=globals()[n]();json.dump(d,open('v20/mov/%s.json'%n,'w'),separators=(',',':'))
        b_=seat(CH);print('   elbow should be at',rest(b_)[1].round(3),'pelvis lean %.0f'%(16+(CH-27)*.32));f=FR[0];print('   hip',f['thighL'][1].round(3),'knee',f['shankL'][1].round(3),'ankle',f['footL'][1].round(3),'elbow',f['ulnaL'][1].round(3),'wrist',f['handL'][1].round(3),'shoulder',f['humL'][1].round(3))
