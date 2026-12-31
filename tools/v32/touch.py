# signed gap between two parts of the skin (mm, below 0 = inside), him and her (her arms after fem.json lift):  tree foot-thigh; crunch, situp, backext arms-trunk
import json,sys;sys.path.insert(0,'v31');from fsq import *
from scipy.spatial.transform import Rotation as Ro;from scipy.spatial import cKDTree
al=np.ones(len(XM),bool);tri=None
def full(F,k):
    R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy()
    while len(R)<25:R=np.r_[R,R[1:2]];i=len(P);P=np.r_[P,(P[1]+R[1]@(C0[i]-C0[1]))[None]]
    return R,P
def nrm(q,X0):   # outward direction from neighbours: resting normal is not kept, so use the bone-side: point minus the axis of its part
    T=cKDTree(q);return T
W=lambda b:(w_*np.isin(J,b)).sum(1)
def gap(q,A,B,N):   # smallest signed distance of points A to surface B; N outward normals of all points
    T=cKDTree(q[B]);d,j=T.query(q[A],k=4);n=N[B][j].mean(1);n/=np.linalg.norm(n,axis=1)[:,None];return ((q[A]-q[B][j].mean(1))*n).sum(1)*1e3,d[:,0]*1e3
def normals(X):   # from the page's triangles
    global tri
    if tri is None:tri=TRI
    n=np.zeros_like(X);f=np.cross(X[tri[:,1]]-X[tri[:,0]],X[tri[:,2]]-X[tri[:,0]])
    for c in range(3):np.add.at(n,tri[:,c],f)
    return n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
def lift(R,P,e,up):   # app.js FEM.stand
    R,P=R.copy(),P.copy();n=R[1]@np.array([0,up,1.]);n[0]=0;n/=np.linalg.norm(n);u_=lambda v:v/np.linalg.norm(v)
    def tov(a,b):
        a,b=u_(a),u_(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-9 else Ro.from_rotvec(c/s*np.arctan2(s,a@b)).as_matrix()
    for o in(8,17):
        S,E,Wr=P[o],P[o+1],P[o+3];u=E-S;f=Wr-E;L,M=np.linalg.norm(u),np.linalg.norm(f);d=Wr+n*e-S;c=min(np.linalg.norm(d),(L+M)*.999);d=u_(d);pole=u_(u-d*(u@d));x=(L*L-M*M+c*c)/2/c;E2=S+d*x+pole*np.sqrt(max(0,L*L-x*x));W2=S+d*c
        q1=tov(u,E2-S);q2=tov(f,W2-E2);R[o]=q1@R[o];P[o+2]=q2@(P[o+2]-E)+E2;P[o+1]=E2;R[o+1]=q2@R[o+1];R[o+2]=q2@R[o+2];P[o+3]=W2
    return R,P
Hh=lambda s:W([11,20][s:s+1])>.6
def fold_gap(q,R,P,s):   # hand and forearm over the front of the trunk, thorax frame
    from scipy.interpolate import griddata
    L=(q-P[1])@R[1];tr=(W([0,1])>.75)&(np.abs(XM[:,0])<.2)&(XM[:,1]>1.0)&(XM[:,1]<1.45)&(XM[:,2]>-.03);sh=tr|((W([8,17])>.3)&(XM[:,1]>1.3));o=[]
    for nm,m in(('hand',W([[11,20][s]])>.6),('forearm',W([[9,10],[18,19]][s])>.7)):
        A=L[m];h=griddata(L[sh][:,:2],L[sh][:,2],A[:,:2]);g=(A[:,2]-h)*1e3;g=g[np.isfinite(g)];o.append('%s min %.0f, a tenth below %.0f, middle %.0f'%(nm,g.min(),np.percentile(g,10),np.median(g)) if len(g)>20 else nm+' off the trunk')
    return '; '.join(o)
if __name__=='__main__':
    li=FJ.get('lift',{})
    for m in('crunch','situp','backext'):
        F=np.array(json.load(open(WK+m+'.json'))['frames'])
        for k in(0,60):
            R,P=full(F,k)
            for s in(0,1):
                print(m,k,'LR'[s],'him:',fold_gap(skinp(R,P,XM,C0,al),R,P,s))
                H=her(R,P);R2,P2=lift(R,H,li[m][0]*1e-3,li[m+'Up']);print('          her:',fold_gap(skinp(R2,P2,XF,C1,al),R2,P2,s),'| without lift:',fold_gap(skinp(R,H,XF,C1,al),R,H,s))
