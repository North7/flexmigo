# Every movement on the page measured against what a body can do: python v25/gauntlet.py [move ...]   (all if none named)
# After Booca All Sports' "motion gauntlet" (numbers say where to look; they do not say a movement is good). Per movement, over the whole repetition and both arms:
#   shoulder turned about the upper arm's own length (outward more than 118 or inward more than 95 is flagged, only while the arm is lifted less than 100, where the number means what it says),
#   elbow bend (over 152), wrist bent back / curled forward (over 92 / 62), wrist bent sideways (over 28 toward the thumb, 35 toward the little finger), wrist twisted (over 12: a wrung wrist),
#   and, where a bar is part of the movement, how deep the bar's surface is inside skin that is not hand or forearm (deeper than 3 mm is flagged; a bar that lies on the body reads about 0).
import sys,os,json,numpy as np;sys.path[:0]=['.','v13','v11']
from scipy.spatial.transform import Rotation as Ro
from lib import rd
RD=os.environ['GD']
K=json.load(open(RD+'walk.json'));BN=K['bones'];C=np.array(K['c0']).reshape(-1,3);ix=BN.index;un=lambda v:v/np.linalg.norm(v);MX=np.diag([-1.,1,1])
r0=un(C[ix('ulnaL')]-C[ix('humL')]);f0=un(C[ix('handL')]-C[ix('ulnaL')]);FA=f0
_b=open(RD+'skin.bin','rb').read();_L={"count":66125,"p":[0,290849,8],"j":[501424,43712,4],"w":[545136,92619,4]}
V=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J=rd(_b,_L,'j').astype(int);Wt=rd(_b,_L,'w')/255.;Wt/=Wt.sum(1,keepdims=True)
FORE=[ix(n+s) for s in'LR' for n in('ulna','rad','hand')];fw=np.zeros(len(V))
for b in FORE:fw+=(Wt*(J==b)).sum(1)
BODY=fw<.3;Vb,Jb,Wb=V[BODY][::2],J[BODY][::2],Wt[BODY][::2]
def tw(R,ax):q=Ro.from_matrix(R).as_quat();a=2*np.arctan2(q[:3]@ax,q[3]);return np.degrees((a+np.pi)%(2*np.pi)-np.pi)
def arm(Rm,S):
    g=(lambda n:Rm[ix(n)]) if S=='L' else (lambda n:MX@Rm[ix(n[:-1]+'R' if n[-1]=='L' else n)]@MX)
    T=g('thorax');H=T.T@g('humL');d=H@r0;lift=np.degrees(np.arccos(np.clip(d@r0,-1,1)));ax=np.cross(r0,d);n=np.linalg.norm(ax);Sw=Ro.from_rotvec(ax/n*np.arctan2(n,r0@d)).as_matrix() if n>1e-8 else np.eye(3)
    U=g('ulnaL');pr=tw(U.T@g('radL'),FA);pr=pr+360 if pr<-60 else pr;w=Ro.from_matrix(g('radL').T@g('handL')).as_rotvec(degrees=True)
    return lift,tw(Sw.T@H,r0),np.degrees(np.arccos(np.clip((g('humL')@r0)@(U@f0),-1,1))),pr,w[0],w[2],w[1]
rows=[]
for m in sys.argv[1:] or [l.split()[0] for l in open('v19/moves.txt') if l.split()]+['walk','squat']:
    p=RD+m+'.json'
    if not os.path.exists(p):continue
    d=json.load(open(p));F=np.array(d['frames']);nb,nf=F.shape[:2];B=np.array(d['bar']) if isinstance(d.get('bar'),list) and len(d['bar'])==nf and np.ndim(d['bar'])==2 else None
    if nb<25:   # older files: collar bone and blade ride on the chest
        F=np.concatenate([F,np.repeat(F[1:2],4,0)],0)
    A=[];gap=[]
    for k in range(0,nf,4):
        Rm=Ro.from_quat(F[:,k,:4]).as_matrix()
        for S in'LR':A.append(arm(Rm,S))
        if B is not None and np.shape(B)[1]==2:
            X=np.zeros_like(Vb)
            for c in range(4):j=np.minimum(Jb[:,c],nb-1);X+=Wb[:,c:c+1]*(np.einsum('vij,vj->vi',Rm[j],Vb-C[j])+F[j,k,4:])
            gap.append((np.hypot(X[:,1]-B[k,0],X[:,2]-B[k,1]).min()-.014)*1e3)
    A=np.array(A);lo=A[:,0]<100;fl=[]
    t=A[lo,1] if lo.any() else np.zeros(1)
    if t.min()<-118:fl.append('shoulder turned out %d'%-t.min())
    if t.max()>95:fl.append('shoulder turned in %d'%t.max())
    if A[:,2].max()>152:fl.append('elbow %d'%A[:,2].max())
    if A[:,4].max()>92:fl.append('wrist bent back %d'%A[:,4].max())   # the number is positive for a wrist bent back (hand flat on the floor reads 80-90), negative for one curled forward
    if A[:,4].min()<-62:fl.append('wrist curled forward %d'%-A[:,4].min())
    if A[:,5].min()<-28 or A[:,5].max()>35:fl.append('wrist sideways %d..%d'%(A[:,5].min(),A[:,5].max()))
    if abs(A[:,6]).max()>12:fl.append('wrist twisted %d'%abs(A[:,6]).max())
    if gap and min(gap)<-3:fl.append('bar %d mm inside the body'%-min(gap))
    rows.append((len(fl),m,fl,'turn %4.0f..%3.0f elbow %3.0f wrist %4.0f..%3.0f side %4.0f..%3.0f twist %2.0f'%(t.min(),t.max(),A[:,2].max(),A[:,4].min(),A[:,4].max(),A[:,5].min(),A[:,5].max(),abs(A[:,6]).max())+(' bar gap %4.0f'%min(gap) if gap else '')))
rows.sort(key=lambda r:(-r[0],r[1]));bad=[r for r in rows if r[0]]
print('%d movements measured, %d with something to look at'%(len(rows),len(bad)))
for n,m,fl,s in rows:print('%-11s %s | %s'%(m,s,'; '.join(fl) if fl else 'ok'))
