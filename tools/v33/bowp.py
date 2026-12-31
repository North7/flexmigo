# forearm centre line as the page draws it, both bodies, at a moment of a movement. python v33/bowp.py [move ...]
import sys,json,re,numpy as np;sys.path[:0]=['.','v13','v11'];MV=sys.argv[1:] or['bench','bentrow','skull','deadlift','bsquat','curl']
from lib import rd,RD,skinL
from scipy.spatial.transform import Rotation as Ro
W='$FLEXMIGO/walker/'
K=json.load(open(W+'walk.json'));BN=K['bones'];C0=np.array(K['c0']).reshape(-1,3);ix=BN.index
_b=open(W+'skin.bin','rb').read();_L=skinL()
V=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J=rd(_b,_L,'j').astype(int);Wt=rd(_b,_L,'w')/255.;Wt/=Wt.sum(1,keepdims=True)
F_=json.load(open(W+'fem.json'));C1=np.array(F_['c1']);S1=np.array(F_['s']);Vf=np.fromfile(W+'fem.bin','<i2')[:len(V)*3].reshape(-1,3)*1e-4
sb=(Wt*S1[J]).sum(1);tb=(Wt[...,None]*(C1-S1[:,None]*C0)[J]).sum(1);R_=(Vf-tb)/sb[:,None]-V
FG=json.load(open('v33/fg.json'));FA=C0[11]-C0[9];FA/=np.linalg.norm(FA)
arm=np.where((V[:,0]>0)&((np.isin(J,[8,9,10,11])*Wt).sum(1)>.6)&(V[:,1]>.80))[0];j,w=J[arm],Wt[arm]
sm=lambda x:x*x*(3-2*x)
PAR=[(9,8),(10,9),(11,10)]
def posed(m,fem,k=None,shift='old'):
    A=np.array(json.load(open(W+m+'.json'))['frames']);k=A.shape[1]//4 if k is None else k;Q=Ro.from_quat(A[:,k,:4]).as_matrix();P=A[:,k,4:].copy();S=S1 if fem else np.ones(25);C=C1 if fem else C0
    if fem:
        for i,p in PAR:P[i]=P[p]+Q[p]@(C1[i]-C1[p])
    p=V[arm]+(R_[arm] if fem else 0);y=V[arm,1];q=(Q[9].T@Q[10]);t=2*np.arctan2(Ro.from_matrix(q).as_quat()[:3]@FA,Ro.from_matrix(q).as_quat()[3])
    while t<-1.6:t+=2*np.pi
    while t>4.68:t-=2*np.pi
    f=np.array(FG[m]['s'][0]);wh=(w*np.isin(j,[9,10,11])).sum(1);e=1-sm(np.clip((y-.88)/.21,0,1))
    p0=p.copy()
    if shift=='old':p=p+f*(wh*e)[:,None]
    B=lambda b,x:P[b]+(x-C0[b])*S[b]@Q[b].T
    a=(w*(j==9)).sum(1);b=(w*(j==10)).sum(1);o=np.zeros_like(p)
    for c in range(4):
        for bb in np.unique(j[:,c]):
            i=j[:,c]==bb
            if bb in(9,10):continue
            o[i]+=w[i,c,None]*B(bb,p[i])
    s=b/np.maximum(a+b,1e-9)
    def T(x,an):
        v=x-C0[9];c_,s_=np.cos(an)[:,None],np.sin(an)[:,None];return C0[9]+v*c_+np.cross(FA,v)*s_+FA*(v@FA)[:,None]*(1-c_)
    o+=(a+b)[:,None]*((1-s)[:,None]*B(9,T(p,s*t))+s[:,None]*B(10,T(p,(s-1)*t)))
    if shift in('fix','fix0'):   # centre line: straight from the elbow to the wrist; the section turns about that line
        h_=(p0-C0[9])@FA;Ln=np.linalg.norm(C0[11]-C0[9]);cp=C0[9]+FA*h_[:,None];E=B(9,C0[9]);Wr=B(11,C0[11]+(f if shift=='fix' else 0))
        R9,R10=Q[9]*S[9],Q[10]*S[10];r=T(p0-cp+C0[9],s*t)-C0[9];r2=T(p0-cp+C0[9],(s-1)*t)-C0[9];rr=(1-s)[:,None]*(r@R9.T)+s[:,None]*(r2@R10.T)
        x=np.clip(h_/Ln,0,1)[:,None];cen=E*(1-x)+Wr*x+np.minimum(h_,0)[:,None]*(R9@FA)+np.maximum(h_-Ln,0)[:,None]*(R10@FA)
        o=np.zeros_like(p0)
        for c in range(4):
            for bb in np.unique(j[:,c]):
                i=j[:,c]==bb
                if bb in(9,10):continue
                o[i]+=w[i,c,None]*B(bb,p0[i]+(f if bb==11 and shift=='fix' else 0))
        o+=(a+b)[:,None]*(cen+rr)
    if shift=='new':
        g=np.clip((C0[9]-V[arm])@FA*-1/np.linalg.norm(C0[11]-C0[9]),0,1);o+=(Q[11]@(f*S[11]))*(wh*g)[:,None]
    return o,P,Q,t
def centres(X,E,Wr):
    ax=Wr-E;l=np.linalg.norm(ax);ax/=l;a1=np.cross(ax,[0,0,1.] if abs(ax[2])<.8 else [0,1.,0]);a1/=np.linalg.norm(a1);a2=np.cross(a1,ax);qr=(V[arm]-C0[9])@FA/np.linalg.norm(C0[11]-C0[9]);o=[]
    for lo in np.arange(.05,1.0,.1):
        m=(qr>lo)&(qr<lo+.1);A=X[m]-E;u,v=A@a1,A@a2;D_=np.array([[np.cos(z),np.sin(z)] for z in np.arange(12)*np.pi/12]);pr=A@np.c_[a1,a2]@D_.T;mid=(pr.max(0)+pr.min(0))/2;o.append(np.linalg.lstsq(D_,mid,rcond=None)[0]*1000)
    return np.array(o)
def bow(c):u=np.linspace(0,1,len(c))[:,None];r=np.linalg.norm(c-(c[0]*(1-u)+c[-1]*u),axis=1);return r.max()
if __name__=='__main__':
    for m in MV:
        A=np.array(json.load(open(W+m+'.json'))['frames']);k=A.shape[1]//4;Q=Ro.from_quat(A[:,k,:4]).as_matrix();P=A[:,k,4:];print(m,'wrist against the elbow line, mm',np.linalg.norm(P[11]-(P[9]+Q[9]@(C0[11]-C0[9])))*1000//1,'| radius end to hand joint',np.linalg.norm(P[11]-(P[10]+Q[10]@(C0[11]-C0[10])))*1000//1,'| radius head off',np.linalg.norm(P[10]-(P[9]+Q[9]@(C0[10]-C0[9])))*1000//1)
        for fem in(0,1):
            for sh in('old','fix0','fix'):
                X,P,Q,t=posed(m,fem,shift=sh);c=centres(X,P[9],P[11]);print('%-9s %s %-4s turn %4.0f bow %4.1f'%(m,'her' if fem else 'him',sh,np.degrees(t),bow(c)),' '.join('(%+.0f,%+.0f)'%tuple(x) for x in c))
