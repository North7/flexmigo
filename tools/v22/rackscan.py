# front rack: which hand and elbow placements keep the hand and forearm out of the trunk, the neck and the upper arm (these knot the shirt in the cloth run)
import sys,itertools;sys.path[:0]=['v14','v11','.']
from up14 import *
from scipy.spatial import cKDTree
z=np.load('v11/body.npz');SVr,SJ,SW,SF=z['V'],z['J'].astype(int),z['W'],z['F']
aw=lambda js:(SW*np.isin(SJ,js)).sum(1)
FA=np.where((aw([9,10,11])>.6)&(SVr[:,0]>0))[0];TRK=np.where(aw([8,9,10,11,17,18,19,20])<.15)[0];UA=np.where((aw([8])>.6)&(SVr[:,0]>0))[0]   # left forearm+hand ; trunk, neck, head ; left upper arm
def nrm(v):
    n=np.zeros_like(v);c=np.cross(v[SF[:,1]]-v[SF[:,0]],v[SF[:,2]]-v[SF[:,0]])
    for j in range(3):np.add.at(n,SF[:,j],c)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def inside(v,n,A,Bs,lim=.03):
    d,j=cKDTree(v[Bs]).query(v[A]);h=((v[A]-v[Bs][j])*n[Bs][j]).sum(1);k=(d<lim)&(h<-.002);return int(k.sum()),float(-h[k].min()*-1) if k.any() else 0.
BAR=V3(0,1.432,.088)
def pose(pole,fx,tilt,roll,prot,elev,gx,L=.085,NO=.030):
    b=B();stand(b,V3(0,PY,0),0,0,0);T,c=b.f['thorax'];a=rad(tilt);f=un(V3(fx,-np.sin(a),-np.cos(a)));x0=Ro.from_rotvec(f*rad(roll)).as_matrix()@V3(-1,0,0);x=un(x0-(x0@f)*f);y=-f;Rh=np.stack([x,y,np.cross(x,y)],1);n=Rh[:,2]
    Bc=c+T@(BAR-C['thorax']);b.both(V3(gx,Bc[1],Bc[2])-f*L-n*NO,pole,hand=Rh,palm=True,prot=prot,elev=elev);lg=b.log['L'];v=skinned(b.f,np.arange(len(SVr)));nn=nrm(v)
    return (b.f['ulnaL'][1]-b.f['humL'][1]).round(3),lg,inside(v,nn,FA,TRK),inside(v,nn,FA,UA)
if __name__=='__main__':
    for nm,a in(('first batch',(V3(.5,-.4,1.),-.5,30,20,20,10,.25)),('today high',(V3(.3,0,1.),-.7,45,45,20,10,.25))):
        e,lg,t,u=pose(*a);print('C',nm,'elbow',e.tolist(),'in trunk/neck pts,mm',t[0],round(t[1]*1e3),'in upper arm',u[0],round(u[1]*1e3),'flex %.0f dev %.0f wflex %.0f'%(lg['elbow'],lg['wdev'],lg['wflex']))
    out=[]
    for pole,fx,tilt,roll,gx,L in itertools.product([V3(.3,0,1.),V3(.5,-.15,1.),V3(.5,-.3,1.),V3(.2,-.2,1.)],[-.1,-.4,-.7],[25,45],[15,45],[.25,.29,.33],[.085,.11]):
        try:e,lg,t,u=pose(pole,fx,tilt,roll,20,10,gx,L)
        except Exception:continue
        if lg['gap']<1 and abs(lg['wdev'])<=30 and lg['wflex']<=100 and lg['elbow']<=146 and 0<lg['pron']<170:out.append((t[0]+u[0],-e[1],e.tolist(),pole.tolist(),fx,tilt,roll,gx,L,t,u,round(lg['elbow']),round(lg['wdev']),round(lg['wflex'])))
    out.sort(key=lambda q:(q[0]//15,q[1]))
    for q in out[:14]:print('C',q[2:])
    print('C n',len(out))
