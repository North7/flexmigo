# arms folded across the chest, for the crunch, the sit-up and the back extension: the right forearm and hand lie ON the chest, the left ones on top of them. solved against his skin, chest upright.
import sys;sys.path[:0]=['v32','v31'];from touch import *;import std2;from std2 import B,frame,un,V3,C
from scipy.interpolate import LinearNDInterpolator;from scipy.optimize import minimize
FM=(W([0,1,21,22,23,24])+W([8,17])>.5)&(np.abs(XM[:,0])<.24)&(XM[:,1]>.98)&(XM[:,1]<1.47)&(XM[:,2]>-.06)&((W([8,17])<.5)|(XM[:,1]>1.30))
AR={'L':(W([11])>.6,W([9,10])>.7),'R':(W([20])>.6,W([18,19])>.7)}
def base():
    b=B();b.body(V3(*C['pelvis']),np.eye(3),np.eye(3),np.eye(3));return b
def put(b,S,p,T=np.eye(3),w=lambda p:p):
    g=1 if S=='L' else -1;x,y,z,px,py,pz,yaw,pit,prot,rol=p
    d=un(V3(-g*np.cos(rad(yaw)),np.sin(rad(yaw)),-np.sin(rad(pit))));n=V3(-g*np.sin(rad(rol)),0,-np.cos(rad(rol)))
    b.one(S,w(V3(g*x,y,z)),T@V3(g*px,py,pz),hand=T@frame(d,n),palm=True,prot=prot,elev=0)
def surf(q,m,extra=None):
    P=q[m] if extra is None else np.r_[q[m],extra];ix_=np.round(P[:,:2]/.006).astype(int);o=np.lexsort((-P[:,2],ix_[:,1],ix_[:,0]));P=P[o];ix_=ix_[o];k=np.r_[True,(np.diff(ix_,axis=0)!=0).any(1)];return LinearNDInterpolator(P[k][:,:2],P[k][:,2])
def under(q,m,f,c=.007):   # lowest skin of the limb in each cell above what is below it
    P=q[m];i=np.round(P[:,:2]/.010).astype(int);o=np.lexsort((P[:,2],i[:,1],i[:,0]));P=P[o];i=i[o];k=np.r_[True,(np.diff(i,axis=0)!=0).any(1)];P=P[k];h=P[:,2]-f(P[:,:2]);return h[np.isfinite(h)]
P0={'R':[-.045,1.265,.150, 1,-1.6,.25, 38,10,10,8],'L':[-.040,1.300,.175, 1,-1.6,.35, 34,10,10,8]}
def cost(p,S,low,b,rep=False):
    put(b,S,p);R,P=bones(b.f);m=FM|AR[S][0]|AR[S][1];q=np.full_like(XM,np.nan);q[m]=skinp(R,P,XM,C0,m);tr=surf(q,FM,low);h=under(q,AR[S][0],tr);f=under(q,AR[S][1],tr)
    g=lambda v,t:float((np.where(v<t,6*(t-v),np.minimum(v-t,.05))**2).mean()) if len(v) else 1e-2
    c=3*g(h,.004)+g(f,.005)+40*float((np.clip(.002-np.r_[h,f],0,1)**2).mean());L=b.log[S];c+=1e-6*(max(0,abs(L.get('wflex',0))-25)**2+max(0,abs(L.get('wdev',0))-15)**2+max(0,abs(L.get('wtw',0))-10)**2)
    c+=.02*(max(0,-.030-p[0]*-1-.0)**2)+.05*((p[1]-P0[S][1])**2)+.05*(max(0,p[0]+.02)**2)
    E=P[ix('ulna'+S)];c+=.6*(max(0,E[1]-1.165)**2+max(0,E[2]-.20)**2+max(0,abs(E[0])-.20)**2)+2e-6*max(0,L.get('elev',0)-32)**2+4e-6*(max(0,abs(L.get('wflex',0))-15)**2+max(0,abs(L.get('wdev',0))-12)**2)
    if rep:print(S,'hand under-side mm: least %.0f mid %.0f | forearm least %.0f mid %.0f most %.0f'%(h.min()*1e3,np.median(h)*1e3,f.min()*1e3,np.median(f)*1e3,f.max()*1e3),{k:round(float(v),1) for k,v in L.items() if np.isscalar(v)},'elbow',(P[ix('ulna'+S)]).round(3));return q[AR[S][0]|AR[S][1]]
    return c
# over a loose shirt: the cloth bridges the hollows (between chest and shoulder, over the sleeve), so the hand lies on the closed surface of trunk + the other upper arm, a shirt's thickness higher
from scipy.ndimage import grey_closing,map_coordinates
UA={'L':(W([8])>.5)&(XM[:,1]>1.12),'R':(W([17])>.5)&(XM[:,1]>1.12)};CL=13;OFF=.011
yy_,xx_=np.mgrid[-(CL//2):CL//2+1,-(CL//2):CL//2+1];DISC=(yy_**2+xx_**2<=(CL/2)**2)
def surf(q,m,extra=None):
    h=.006;G=np.full((110,110),-9.);P=q[m]
    def ras(P,G):
        i=np.round((P[:,0]+.33)/h).astype(int);j=np.round((P[:,1]-.92)/h).astype(int);k=(i>=0)&(j>=0)&(i<110)&(j<110);np.maximum.at(G,(i[k],j[k]),P[k,2]);return G
    G=grey_closing(ras(P,G),footprint=DISC)+OFF
    if extra is not None:G=np.maximum(G,grey_closing(ras(extra,np.full((110,110),-9.)),size=3)+.004)
    G[G<-1]=np.nan
    return lambda p:map_coordinates(G,[(p[:,0]+.33)/h,(p[:,1]-.92)/h],order=1,cval=np.nan)
def cost2(p,S,low,b,rep=False):
    global FM;o='R' if S=='L' else 'L';F0=FM;FM=F0|UA[o]
    try:return cost(p,S,low,b,rep)
    finally:FM=F0
if __name__=='__main__':
    out={};low=None
    J0=json.load(open('v32/hug_skin.json'));P0['R']=J0['R'];P0['L']=J0['L'];P0['R'][2]+=.02;P0['L'][2]+=.02
    for S in'RL':
        b=base();x0=np.array(P0[S],float);st=np.array([.02,.02,.02,.5,.5,.5,12,10,15,10]);best=None
        for t in range(3):
            sim=np.vstack([x0]+[x0+st*np.eye(10)[i] for i in range(10)]);r=minimize(cost2,x0,(S,low,b),method='Nelder-Mead',options=dict(initial_simplex=sim,maxiter=260,xatol=1e-4,fatol=1e-9));x0=r.x;st=st*.6
        print(S,'cost',r.fun,x0.round(3).tolist(),flush=True);low=cost2(x0,S,low,b,True);out[S]=x0.round(4).tolist()
    json.dump(out,open('v32/hug_shirt.json','w'));print(out)
