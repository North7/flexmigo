# her own folded arms: same pose as his, wrist, elbow and hand re-aimed on her skin (bra-shaped bust). writes the turns relative to the chest into v32/hugher.json, "write" -> fem.json arms
import sys;sys.path[:0]=['v32','v31'];from hug import *
jj=json.load(open(WK+'fem.json'));nb=jj['bust'];raw=np.fromfile(WK+'fem.bin','<i2');k=raw[-5*nb:].reshape(-1,5);i=k[:,0].astype(int)*32768+k[:,1];i=i-fo[0] if i.max()>=len(XF) else i;XB=XF.copy();XB[i]+=k[:,2:]*1e-4
ut=lambda v:v/np.linalg.norm(v)
def tov(a,b):
    a,b=ut(a),ut(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-9 else Ro.from_rotvec(c/s*np.arctan2(s,a@b)).as_matrix()
b=base()
for S in'RL':put(b,S,json.load(open('v32/hug_skin.json'))[S])
R0,P_=bones(b.f);H0=her(R0,P_);ST={'R':17,'L':8}
def pose(R,P,S,x):   # x: wrist shift xyz (cm), elbow swing (deg), hand turn (deg, 3)
    o=ST[S];R,P=R.copy(),P.copy();A,E,Wr=P[o],P[o+1],P[o+3];u=E-A;f=Wr-E;L,M_=np.linalg.norm(u),np.linalg.norm(f);d=Wr+np.array(x[:3])*.01-A;c=np.clip(np.linalg.norm(d),abs(L-M_)*1.01,(L+M_)*.999);d=ut(d);pole=ut(u-d*(u@d));pole=Ro.from_rotvec(d*rad(x[3])).apply(pole);t=(L*L-M_*M_+c*c)/2/c;E2=A+d*t+pole*np.sqrt(max(0,L*L-t*t));W2=A+d*c
    q1=tov(u,E2-A);q2=tov(f,W2-E2);R[o]=q1@R[o];P[o+2]=q2@(P[o+2]-E)+E2;P[o+1]=E2;R[o+1]=q2@R[o+1];R[o+2]=q2@R[o+2];P[o+3]=W2;R[o+3]=Ro.from_rotvec(np.radians(x[4:7])).as_matrix()@R[o+3];return R,P
rel0={S:R0[ST[S]+2].T@R0[ST[S]+3] for S in'LR'}
def cost(x,S,low,R,P,rep=False):
    R,P=pose(R,P,S,x);m=FM|AR[S][0]|AR[S][1];q=np.full_like(XB,np.nan);q[m]=skinp(R,P,XB,C1,m);tr=surf(q,FM,low);h=under(q,AR[S][0],tr);f=under(q,AR[S][1],tr);g=lambda v,t:float((np.where(v<t,6*(t-v),np.minimum(v-t,.05))**2).mean()) if len(v) else 1e-2
    c=3*g(h,.004)+g(f,.004)+40*float((np.clip(.001-np.r_[h,f],0,1)**2).mean());o=ST[S];w=np.degrees(np.linalg.norm(Ro.from_matrix(rel0[S].T@R[o+2].T@R[o+3]).as_rotvec()));c+=2e-6*max(0,w-12)**2+3e-7*x[3]**2+2e-5*(x[0]**2+x[1]**2)+.6*max(0,P[o+1][2]-.21)**2
    if rep:print(S,'hand mm: least %.0f mid %.0f | forearm least %.0f mid %.0f'%(h.min()*1e3,np.median(h)*1e3,f.min()*1e3,np.median(f)*1e3),'wrist changed by %.0f deg'%w,'elbow',P[o+1].round(3),'x',np.round(x,1).tolist());return q[AR[S][0]|AR[S][1]],R,P
    return c
R,P=R0,H0;low=None
for S in'RL':
    x0=np.array([0,0,3.,0,0,0,0]);st=np.array([2.,2,2,12,12,12,12])
    for t in range(3):
        sim=np.vstack([x0]+[x0+st*np.eye(7)[i] for i in range(7)]);r=minimize(cost,x0,(S,low,R,P),method='Nelder-Mead',options=dict(initial_simplex=sim,maxiter=170,xatol=1e-3,fatol=1e-9));x0=r.x;st=st*.6
    low,R,P=cost(x0,S,low,R,P,True)
A=[Ro.from_matrix(R[1].T@R[i]).as_quat().round(5).tolist() for i in(8,9,10,11,17,18,19,20)];json.dump(A,open('v32/hugher.json','w'))
if 'write' in sys.argv:
    j=json.load(open(WK+'fem.json'));j['arms']={m:A for m in('crunch','situp','backext')}
    for m in j['arms']:j['lift'].pop(m,0);j['lift'].pop(m+'Up',0)
    json.dump(j,open(WK+'fem.json','w'),separators=(',',':'));print('written')
