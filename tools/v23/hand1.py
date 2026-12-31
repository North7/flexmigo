# finger bones for the skin's hands: joints, axes and per-vertex weights in the page's rest space (MakeHuman rig and weights, CC0)
# run from the work folder: v/bin/python v23/hand1.py <walker>
import sys,json,numpy as np;sys.path.insert(0,".")
src=open('mh2.py').read()
a="P,Q,WW=cc(P,F,WW);np.savez('v8/mhfull.npz',P=P,Q=Q,W=WW)";assert a in src
src=src.replace(a,"P,Q,WW=cc(P,F,np.c_[WW,EXTRA[u]])")
a="u=np.unique(F);rm=np.full(N,-1);rm[u]=np.arange(len(u));F=rm[F];P=P[u];WW=np.c_[WW[u],FU[u]]";assert a in src
FB=[f'finger{f}-{k}.{s}' for s in 'LR' for f in range(1,6) for k in(1,2,3)]
src=src.replace(a,"EXTRA=np.stack([W0[:,idx[n]] for n in FB],1);V_REL=V.copy();"+a)
a="from mh1 import V,F,J,N";assert a in src
src=src.replace(a,a+";V_MH=V.copy();F_MH=F.copy()")
G={'FB':FB};exec(compile(src,'mh2','exec'),G)
P,Q,WW,J,T,W0,names=[G[k] for k in('P','Q','WW','J','T','W0','names')]
ref=np.load('v8/mhfull.npz');print('same as shipped build:',np.abs(P-ref['P']).max(),np.abs(WW[:,:22]-ref['W']).max())
np.savez('v23/full.npz',P=P,Q=Q,FW=WW[:,22:])
# joints after the relaxed pose, as mh2 bends them
rot=G['rot'];out={}
rig=json.load(open('mh/rig.default.json'))
def bl(v):return np.array([v[0],-v[2],v[1]])   # ours (y up) -> Blender (z up)
def ub(v):return np.array([v[0],v[2],-v[1]])
def roll_mat(vec,roll):
    n=vec/np.linalg.norm(vec);x,y,z=n;th=1+y;B=np.zeros((3,3))
    B[0,1]=-x;B[1,0]=x;B[1,1]=y;B[1,2]=z;B[2,1]=-z;B[0,0]=1-x*x/th;B[2,2]=1-z*z/th;B[2,0]=B[0,2]=-x*z/th
    # Blender stores rows as axes here: transpose to columns = axes
    B=B.T;return rot(n,roll)@B
for s in 'lr':
    U=s.upper();Rh,h,wr=T['hand'+U].__defaults__;S0=G['S0']
    toP=lambda p:(p-h)@Rh.T*S0+wr;toD=lambda d:Rh@d
    j=lambda a,b:J[f'{s}-finger-{a}-{b}'];across=j(5,1)-j(2,1);mid=j(3,4)-j(3,1);palm=np.cross(across,mid);palm/=np.linalg.norm(palm)
    if np.dot((J[f'{s}-finger-1-4']-j(1,1)),palm)<0:palm=-palm
    dig=[]
    for f,(b1,b2,b3) in {1:(4,10,14),2:(14,22,12),3:(18,25,14),4:(21,27,15),5:(24,28,16)}.items():
        dr=j(f,4)-j(f,1);dr/=np.linalg.norm(dr);fl=dr-palm*np.dot(dr,palm);m0=mid-palm*np.dot(mid,palm);sp_=np.arctan2(np.dot(np.cross(fl,m0),palm),np.dot(fl,m0))*(.62 if f>1 else .30);A=rot(palm,sp_);ax=np.cross(A@dr,palm);ax/=np.linalg.norm(ax)
        M=np.eye(4);R=rot(ax,np.radians(b1))@A;pts=[];Ms=[]
        for k,ang in enumerate((None,b2,b3)):
            if ang is not None:R=rot(ax,np.radians(ang))
            p=j(f,k+1);X=np.eye(4);q=(M@np.r_[p,1])[:3];X[:3,:3]=R;X[:3,3]=q-R@q;M=X@M;pts.append(q);Ms.append(M[:3,:3].copy())
        pts.append((M@np.r_[j(f,4),1])[:3])
        # the rig's own bone axes (roll), carried through the relaxed bend
        loc=[]
        for k in(1,2,3):
            b=rig[f'finger{f}-{k}.{U}'];v=bl(j(f,k+1)-j(f,k));Mb=roll_mat(v,b['roll']);loc.append([Ms[k-1]@ub(Mb[:,c]) for c in range(3)])
        dig.append(dict(f=f,p=[toP(x) for x in pts],ax=toD(ax),palm=toD(palm),loc=[[toD(c) for c in L] for L in loc],base=(b1,b2,b3)))
        if s=='l':print(f,'flex axis vs rig x,z of bone1,2,3:',[(round(float(ax@(Ms[k]@ub(roll_mat(bl(j(f,k+2)-j(f,k+1)),rig[f'finger{f}-{k+1}.{U}']['roll'])[:,0]))),2),round(float(ax@(Ms[k]@ub(roll_mat(bl(j(f,k+2)-j(f,k+1)),rig[f'finger{f}-{k+1}.{U}']['roll'])[:,2]))),2)) for k in range(3)])
    out[s]=dig
    print(s,'joints (rest space, m):');[print(' ',d['f'],np.round(d['p'],4).tolist()) for d in dig]
import pickle;pickle.dump(out,open('v23/joints.pkl','wb'))
