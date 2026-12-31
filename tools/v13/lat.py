# the upper edge of latissimus holds on to the lower corner of the shoulder blade → v13/lat.npz (J,W bytes)
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
K,buf,P,ID,J,W,N,T,cn=load('v13/before/');nm=[x[0].lower() if x else '' for x in K['names']]+['head'];ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
R_,A0,A1=[float(x) for x in (sys.argv[1:4] or(.045,1.14,1.22))]
J2=J.astype('u1').copy();W2=np.round(W*255).astype(int);side=np.array(['right' in x.split() for x in nm]+[False]*50)[ID]
for sd,(H,S) in enumerate(((8,22),(17,24))):
    li=np.array([bool(re.match('(left|right) latissimus dorsi',x)) for x in nm]+[False]*50)[ID]&(side==sd);v=np.where(li)[0];sc=np.where(np.array([bool(re.match('(left|right) scapula$',x)) for x in nm]+[False]*50)[ID]&(side==sd))[0]
    tip=P[sc[P[sc,1]<P[sc,1].min()+.045]];d=cKDTree(tip).query(P[v])[0];k=float(sys.argv[4])*np.exp(-(np.maximum(d-.012,0)/R_)**2)*ss(A0,A1,P[v,1])*ss(.03,.075,np.abs(P[v,0]))
    f=np.zeros((len(v),25));[np.add.at(f,(np.arange(len(v)),J[v,q]),W[v,q]) for q in range(4)];o=f.copy();print('tip',tip.mean(0).round(3),'lat near',(d<.03).sum(),'arm share there %.2f blade %.2f chest %.2f'%tuple(f[d<.02][:,[H,S,1]].mean(0)))
    x=k[:,None]*f;x[:,S]=0;f-=x;f[:,S]+=x.sum(1)
    n=cKDTree(P[v]).query(P[v],k=30);w=np.exp(-.5*(n[0]/.008)**2);w/=w.sum(1,keepdims=True)
    for _ in range(3):f=(f[n[1]]*w[:,:,None]).sum(1)
    b=ss(.02,.10,k)[:,None];f=o*(1-b)+f*b;q=np.argsort(-f,1)[:,:4];x=np.take_along_axis(f,q,1);x/=x.sum(1,keepdims=True);u=np.floor(x*255+1e-6).astype(int);u[:,0]+=255-u.sum(1);J2[v]=q;W2[v]=u;print('now arm %.2f blade %.2f chest %.2f'%tuple(f[d<.02][:,[H,S,1]].mean(0)),'changed',(b>0).mean().round(2))
np.savez('v13/lat.npz',J=J2,W=W2.astype('u1'))
