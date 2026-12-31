# her pose from his, the way the page does it (FEM.pose in app.js): his turns on her bone lengths, feet kept, bar moved by lift. her(R,p,e,up,amt)
import json,numpy as np;from scipy.spatial.transform import Rotation as Ro
wk=__import__('os').environ.get('WK','$FLEXMIGO/walker').rstrip('/')+'/';fj=json.load(open(wk+'fem.json'));C1=np.array(fj['c1']);S=np.array(fj['s']);C0=np.array(json.load(open(wk+'walk.json'))['c0'])
TREE=[(1,0),(2,1),(3,0),(5,3),(6,5),(7,6),(12,0),(14,12),(15,14),(16,15),(21,1),(22,21),(8,22),(9,8),(10,9),(11,10),(23,1),(24,23),(17,24),(18,17),(19,18),(20,19)];G=np.array([[.26,.812,.0805],[-.26,.812,.0805]]);un=lambda v:v/np.linalg.norm(v)
def turn(a,b):return Ro.align_vectors([b],[a])[0].as_matrix() if np.linalg.norm(np.cross(a,b))>1e-9 else np.eye(3)
def swing(a,b):
    a,b=un(a),un(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-10 else Ro.from_rotvec(c/s*np.arctan2(s,a@b)).as_matrix()
FLOOR=('deadlift','sumo');UPPER=[0,1,2,8,9,10,11,17,18,19,20,21,22,23,24]
def her(R,p,e=0.,up=0.,amt=1.,gx=0.,floor=False):   # gx: her palms stay this far from the middle of the bar (m); 0 = wherever his angles put them (they slide) #   # R,p: his turns and joints -> her turns and joints, and how far her hands carry the bar (y,z)
    R=R.copy();P=p.copy()
    for i,q in TREE:P[i]=R[q]@(C1[i]-C1[q])+P[q]
    for i,q in((4,3),(13,12)):P[i]=R[q]@(C1[i]-C1[q])+P[q]+(p[i]-R[q]@(C0[i]-C0[q])-p[q])*S[q]
    w=np.clip(.5+(p[15,1]-p[6,1])/.08,0,1);d=(p[6]-P[6])*w+(p[15]-P[15])*(1-w);d[1]+=C1[6,1]-C0[6,1];P+=d
    if abs(e)>1e-4 or gx:
        n=R[1]@np.array([0,up,1.]);n[0]=0;n=un(n)
        for o in(8,17):
            s,E,W=P[o].copy(),P[o+1].copy(),P[o+3].copy();u,f=E-s,W-E;L,M=np.linalg.norm(u),np.linalg.norm(f);h_=o+3;j_=o==17;px=(R[h_]@((G[int(j_)]-C0[h_])*S[h_])+W)[0];D=W+n*e*amt-s;D[0]+=((gx*(1-2*j_)-px)*amt if gx else 0);c=min(np.linalg.norm(D),(L+M)*.999);D=un(D);pole=un(u-D*(u@D));x=(L*L-M*M+c*c)/(2*c);E2=s+D*x+pole*np.sqrt(max(0,L*L-x*x));W2=s+D*c
            q1,q2=swing(u,E2-s),swing(f,W2-E2);R[o]=q1@R[o];P[o+2]=q2@(P[o+2]-E)+E2;P[o+1]=E2;R[o+1]=q2@R[o+1];R[o+2]=q2@R[o+2];P[o+3]=W2
    bar=lambda:sum(.5*(R[h_]@((G[i]-C0[h_])*(S[h_]-1))+P[h_]-p[h_]) for i,h_ in enumerate((11,20)));db=bar()
    if floor:   # a bar on the floor: she leans further from the hips until her plates stand on it as his do (floor in app.js)
        tf=np.clip((p[11,1]-.30)/.20,0,1);wf=1-tf*tf*(3-2*tf);d0=db[1]
        if wf>1e-3:
            for _ in range(3):
                pv=(P[3]+P[12])/2;lv=max(.12,(P[11,2]+P[20,2])/2-pv[2]);Q=Ro.from_rotvec([np.clip((db[1]-(1-wf)*d0)/lv,-.25,.25),0,0]).as_matrix()
                for i in UPPER:R[i]=Q@R[i];P[i]=Q@(P[i]-pv)+pv
                db=bar()
    return R,P,db
