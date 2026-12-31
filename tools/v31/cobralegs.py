# cobra: thighs, shins and the backs of the feet lie on the mat the whole time (teaching standard). Each part is turned about its own upper joint, in the plane it already moves in, until its skin touches the mat; shape of the skin counts, not the bone.
import json,sys;from fsq import *
from scipy.spatial.transform import Rotation as Ro;from scipy.ndimage import gaussian_filter1d as gf
d=json.load(open(WK+'cobra.json'));F=np.array(d['frames'],float);nf=F.shape[1];TOP=float(sys.argv[1])*1e-3;G=F.copy();ks=list(range(0,nf,6))
g=lambda b,t=.5:(w_*np.isin(J,b)).sum(1)>t
CH=[(3,4,5,6,7),(5,4,6,7),(6,7)];TS=[[g([3]),g([12])],[g([5]),g([14])],[g([6,7]),g([15,16])]]
AN=[np.zeros((len(ks),2)) for _ in CH]
def at(k):
    R=Ro.from_quat(G[:,k,:4]).as_matrix();P=G[:,k,4:].copy()
    while len(R)<25:R=np.r_[R,R[1:2]];i=len(P);P=np.r_[P,(P[1]+R[1]@(C0[i]-C0[1]))[None]]
    return R,P
def turn(R,P,bs,o,a):
    q=Ro.from_rotvec([a,0,0]).as_matrix();c=P[o].copy()
    for b in bs:R[b]=q@R[b];P[b]=c+q@(P[b]-c)
for i,k in enumerate(ks):
    R,P=at(k)
    for s in(0,1):
        for lev,bs in enumerate(CH):
            bb=[b+9*s for b in bs];o=bb[0];tr=TS[lev][s];lo,hi=-.9,.9
            def low(a):
                r,p=R.copy(),P.copy();turn(r,p,bb,o,a);return skinp(r,p,XM,C0,tr)[:,1].min()-TOP
            # + turns the far end down (leg points to -z): bisection on contact
            f=[(a,low(a)) for a in np.linspace(-.7,.7,15)];z=[(f[j][0],f[j+1][0]) for j in range(14) if f[j][1]*f[j+1][1]<=0]
            if not z:
                a=min(f,key=lambda t:abs(t[1]))[0]
            else:
                a0,a1=min(z,key=lambda t:abs(t[0]+t[1]));l0=low(a0)
                for _ in range(14):
                    m=.5*(a0+a1);lm=low(m)
                    if lm*l0<=0:a1=m
                    else:a0,l0=m,lm
                a=.5*(a0+a1)
            AN[lev][i,s]=a;turn(R,P,bb,o,a)
A=[np.stack([np.interp(np.arange(nf),ks+[nf],np.r_[gf(a[:,s],.8,mode='wrap'),gf(a[:,s],.8,mode='wrap')[:1]]) for s in(0,1)],1) for a in AN]
print('turned deg thigh',np.degrees(A[0][::20,0]).round(1),'shin',np.degrees(A[1][::20,0]).round(1),'foot',np.degrees(A[2][::20,0]).round(1))
for k in range(nf):
    R,P=at(k)
    for s in(0,1):
        for lev,bs in enumerate(CH):bb=[b+9*s for b in bs];turn(R,P,bb,bb[0],A[lev][k,s])
    for b in range(len(G)):
        q=Ro.from_matrix(R[b]).as_quat();r=G[b,k-1,:4] if k else F[b,k,:4];G[b,k,:4]=q*(1 if q@r>=0 else -1);G[b,k,4:]=P[b]
for k in(0,60):
    R,P=at(k);e=lambda a,b:np.degrees((Ro.from_matrix(R[a]).inv()*Ro.from_matrix(R[b])).magnitude());print(k,'hip %.0f knee %.0f ankle %.0f'%(e(0,3),e(3,5),e(5,6)))
json.dump({'frames':[[[round(float(v),5) for v in f] for f in b] for b in G]},open('v31/mov/cobra.json','w'),separators=(',',':'))
