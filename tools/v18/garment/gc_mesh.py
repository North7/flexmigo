# GarmentCode panels -> triangle mesh per panel; stitched edges get the same number of points so they can be sewn one to one. panels.json out.npz edge_cm
import json,sys,numpy as np
from scipy.spatial import Delaunay,cKDTree
P=json.load(open(sys.argv[1]));H=float(sys.argv[3])
def curve(p,e,t):
    a,b=[np.array(p['vertices'][k],float) for k in e['endpoints']];t=np.asarray(t)[:,None];c=e.get('curvature')
    if not c:return a+(b-a)*t
    ty=c['type'];pr=c['params'];d=b-a;pe=np.array([-d[1],d[0]])
    if ty=='circle':
        r,large,right=pr;L=np.linalg.norm(d);h=np.sqrt(max(r*r-L*L/4,0));n=pe/L;s=1 if bool(large)==bool(right) else -1;ce=(a+b)/2-n*h*s*(1 if right else 1) if False else None
        best=None
        for sg in(1,-1):
            ce=(a+b)/2+n*h*sg;A0=np.arctan2(*(a-ce)[::-1]);A1=np.arctan2(*(b-ce)[::-1])
            for w in(-2*np.pi,0,2*np.pi):
                sp=A1-A0+w
                if abs(sp)<=2*np.pi and (abs(sp)>np.pi)==bool(large) and (sp<0)!=bool(right):best=ce+r*np.stack([np.cos(A0+sp*t[:,0]),np.sin(A0+sp*t[:,0])],1)
        return best
    Q=[a+d*q[0]+pe*q[1] for q in pr]
    if ty=='quadratic':return (1-t)**2*a+2*t*(1-t)*Q[0]+t*t*b
    return (1-t)**3*a+3*t*(1-t)**2*Q[0]+3*t*t*(1-t)*Q[1]+t**3*b
def even(p,e,n):
    q=curve(p,e,np.linspace(0,1,400));s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];x=np.interp(np.linspace(0,s[-1],n+1),s,np.linspace(0,1,400));return curve(p,e,x),s[-1]
def inside(poly,q):
    x,y=q.T;c=np.zeros(len(q),bool);a=poly;b=np.roll(poly,-1,0)
    for (x0,y0),(x1,y1) in zip(a,b):
        m=(y0>y)!=(y1>y)
        if y1!=y0:c^=m&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return c
OUT={}
for g,q in P.items():
    n={}
    for k,p in q['panels'].items():
        for i,e in enumerate(p['edges']):n[k,i]=max(1,int(round(even(p,e,4)[1]/H)))
    st=[((s[0]['panel'],s[0]['edge']),(s[1]['panel'],s[1]['edge'])) for s in q['stitches']]
    for a,b in st:m=max(1,round((n[a]+n[b])/2));n[a]=n[b]=m
    X2=[];T=[];PN=[];EV={};off=0;names=list(q['panels'])
    for pi,k in enumerate(names):
        p=q['panels'][k];E=p['edges'];bd=[];
        for i,e in enumerate(E):
            c,_=even(p,e,n[k,i]);s=len(bd);bd+=list(c[:-1]);EV[k,i]=(s,n[k,i])
        bd=np.array(bd);m=len(bd)
        for i in range(len(E)):s,c=EV[k,i];EV[k,i]=off+(np.arange(s,s+c+1)%m)
        # points in rows, every other row shifted: even triangles
        lo,hi=bd.min(0),bd.max(0);dy=H*np.sqrt(3)/2;r=np.arange(lo[1]+dy*.6,hi[1],dy);g_=np.concatenate([np.c_[np.arange(lo[0]-H+(j%2)*H/2,hi[0]+H,H),np.full(len(np.arange(lo[0]-H+(j%2)*H/2,hi[0]+H,H)),y)] for j,y in enumerate(r)])
        g_=g_[inside(bd,g_)];g_=g_[cKDTree(np.concatenate([bd,(bd+np.roll(bd,-1,0))/2])).query(g_)[0]>H*.62];V=np.r_[bd,g_]
        for it in range(12):
            t=Delaunay(V).simplices;t=t[inside(bd,V[t].mean(1))]
            e=np.unique(np.sort(np.r_[t[:,:2],t[:,1:],t[:,[0,2]]],1),axis=0);s=np.zeros_like(V);d=np.bincount(e.ravel(),minlength=len(V))[:,None];np.add.at(s,e[:,0],V[e[:,1]]);np.add.at(s,e[:,1],V[e[:,0]]);V[m:]=(.5*V+.5*s/np.maximum(d,1))[m:]
        t=Delaunay(V).simplices;t=t[inside(bd,V[t].mean(1))];ar=.5*np.cross(np.c_[V[t[:,1]]-V[t[:,0]],0*t[:,0]],np.c_[V[t[:,2]]-V[t[:,0]],0*t[:,0]])[:,2];t[ar<0]=t[ar<0][:,::-1];t=t[np.abs(ar)>1e-4]
        X2.append(V);T.append(t+off);PN+=[pi]*len(V);off+=len(V);L=np.linalg.norm(V[t[:,0]]-V[t[:,1]],axis=1);print(g,k,'pts',len(V),'tri',len(t),'edge mm',(np.quantile(L,[0,.05,.5,.95,1])*10).round(1),'area ok %.3f'%(np.abs(ar).sum()/abs(.5*np.sum(bd[:,0]*np.roll(bd[:,1],-1)-np.roll(bd[:,0],-1)*bd[:,1]))))
    S=[];sid=[]
    from scipy.spatial.transform import Rotation as R_
    def pos(k,i):
        p=q['panels'][k];w=EV[k,i];return R_.from_euler('xyz',p['rotation'],degrees=True).apply(np.c_[np.concatenate(X2)[w],0*w])+p['translation']
    for z,(a,b) in enumerate(st):
        u,v=EV[a],EV[b];pa,pb=pos(*a),pos(*b)
        # panels run round the body, so partner edges run in opposite directions; the placement in space decides
        if np.linalg.norm(pa-pb,axis=1).sum()>np.linalg.norm(pa-pb[::-1],axis=1).sum():v=v[::-1]
        S.append(np.c_[u,v]);sid+=[z]*len(u)
    OUT.update({g+'_X':np.concatenate(X2)/100,g+'_T':np.concatenate(T),g+'_P':np.array(PN),g+'_S':np.concatenate(S),g+'_sid':np.array(sid),g+'_names':np.array(names),g+'_tr':np.array([q['panels'][k]['translation'] for k in names])/100,g+'_rot':np.array([q['panels'][k]['rotation'] for k in names])});print(g,'total',off,sum(map(len,T)),'stitch pairs',len(sid))
np.savez(sys.argv[2],**OUT)
