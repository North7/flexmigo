# her own world for the solver, same file names as his (work/F/...): skin, anatomy, joint centres, track, bar. fem_world.py <move> ; run in work/
import sys,json,numpy as np;from scipy.spatial import cKDTree;from scipy.spatial.transform import Rotation as Ro
mv=sys.argv[1];wk=__import__('os').environ.get('WK','$FLEXMIGO/walker').rstrip('/')+'/';fj=json.load(open(wk+'fem.json'));raw=np.fromfile(wk+'fem.bin','<i2');fo=np.r_[0,np.cumsum(fj['n'])];RAW=raw[:fo[-1]*3].reshape(-1,3)*1e-4;C1=np.array(fj['c1']);S=np.array(fj['s']);K=json.load(open('v11/web/walk.json'));C0=np.array(K['c0'])
K['c0']=C1.tolist();json.dump(K,open('F/v11/web/walk.json','w'))
def nrm(X,T):
    c=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);v=np.zeros_like(X);[np.add.at(v,T[:,q],c) for q in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-15)
g=np.load('../web/pageskin.npz');p,ix=g['p'],g['ix'];ph=RAW[:fo[1]];z=dict(np.load('v11/body.npz'));V,F=z['V'].astype(float),z['F'];vn=nrm(V,F);pn=nrm(p,ix);hn=nrm(ph,ix)
_,c=cKDTree(p[ix].mean(1)).query(V,k=16);best=np.full(len(V),1e9);bt=np.zeros((len(V),3),int);bk=np.zeros((len(V),3));dt=lambda u,v:(u*v).sum(1)
for q in range(16):
    t=ix[c[:,q]];a,b,d=p[t[:,0]],p[t[:,1]],p[t[:,2]];e,f,w=b-a,d-a,V-a;ee,ff,ef=dt(e,e),dt(f,f),dt(e,f);d1,d2=dt(e,w),dt(f,w);D=ee*ff-ef**2+1e-20;v=(ff*d1-ef*d2)/D;u=(ee*d2-ef*d1)/D;k=np.maximum(np.stack([1-v-u,v,u],1),0);k/=k.sum(1,keepdims=True)
    r=np.linalg.norm((k[:,:,None]*p[t]).sum(1)-V,axis=1)+.01*np.maximum(-(((k[:,:,None]*pn[t]).sum(1))*vn).sum(1),0);m=r<best;best[m]=r[m];bt[m]=t[m];bk[m]=k[m]
h=((V-(bk[:,:,None]*p[bt]).sum(1))*(bk[:,:,None]*pn[bt]).sum(1)).sum(1);VF=(bk[:,:,None]*ph[bt]).sum(1)+h[:,None]*(bk[:,:,None]*hn[bt]).sum(1);print('body skin off the page skin mm',np.quantile(best*1e3,[.5,.99,1]).round(2),'her height',VF[:,1].max().round(3),'his',V[:,1].max().round(3))
z['V']=VF.astype(z['V'].dtype);np.savez('F/v11/body.npz',**z);q=dict(g);q['p']=ph;np.savez('../web/pageskin_f.npz',**q)
for i in range(3):
    a=np.fromfile('v35/lay%d.f4'%i,'<f4').reshape(-1,13).copy();a[:,:3]=RAW[fo[i+1]:fo[i+2]];a.tofile('F/v35/lay%d.f4'%i)
# her pose from his, as the page does it (FEM.pose)
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from fem_pose import FLOOR,her
AP=(28,3)
def apart(R,p,k):   # start with arms and legs a little apart, as clothes are fitted; gone by frame 60
    if k<=0:return R,p
    R,p=R.copy(),p.copy()
    for ch,a in(((8,9,10,11),AP[0]),((17,18,19,20),-AP[0]),((3,4,5,6,7),AP[1]),((12,13,14,15,16),-AP[1])):
        Q=Ro.from_euler('z',a*k,degrees=True).as_matrix();o=p[ch[0]].copy()
        for i in ch:R[i]=Q@R[i];p[i]=Q@(p[i]-o)+o
    return R,p
if __name__=='__main__':
    T=np.load('v19/sim/track_%s.npz'%mv)['M'];rod=np.fromfile('v19/sim/%s.rod'%mv,'<f4').reshape(-1,2).copy();out=[];l=fj['lift'].get(mv);up=fj['lift'].get(mv+'Up',0)or 0;L=len(rod);GX=(fj.get('grip')or{}).get(mv,0);NL,_,ST=[int(q) for q in next(r for r in open('v19/moves.txt') if r.split()[:1]==[mv]).split()[1:4]]
    for f in range(len(T)):
        R=T[f][:,:,:3];p=np.einsum('bij,bj->bi',R,C0)+T[f][:,:,3];R,p=apart(R,p,1-(lambda x:x*x*(3-2*x))(np.clip(f/60,0,1)));t=np.clip(f/40,0,1);x=max(f-ST,0)/NL%1*len(l or [0]);i=int(x);e=(l[i%len(l)]*(1-x+i)+l[(i+1)%len(l)]*(x-i))*1e-3 if l else 0;R,P,db=her(R,p,e,up,t*t*(3-2*t),GX,mv in FLOOR);out.append(np.concatenate([R,(P-np.einsum('bij,bj->bi',R,C1))[:,:,None]],2))
        if f<L:rod[f]+=db[1:]
        if f in(0,100,230):print('frame',f,'her bar moves mm',(db*1e3).round(1),'feet y',P[[6,15],1].round(3),'his',p[[6,15],1].round(3),'pelvis',P[0].round(3),p[0].round(3))
    np.savez('F/v19/sim/track_%s.npz'%mv,M=np.array(out));rod.astype('<f4').tofile('F/v19/sim/%s.rod'%mv);T0=np.load('v19/sim/track_ohp.npz')['M'][0];print('his solid starts at the first frame of ohp; bsquat first frame differs by',np.abs(T0-T[0]).max())
    from importlib import util;import os;os.chdir('F');sys.path[:0]=['v11'];from kp import posed;np.savez('../../ppfF/b/body0.npz',V=posed(out[0],VF,z['J'].astype(int),z['W'].astype(float)),F=F,M0=out[0])
