import json,numpy as np
_K=json.load(open('v11/web/walk.json'));C=np.array(_K['c0'])
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lbs(M,V,J,W):
    B=np.einsum('vk,vkij->vij',W,M[J]);return np.einsum('vij,vj->vi',B[:,:,:3],V)+B[:,:,3]
import os
def _keep(M,V,J,W,on=os.environ.get('KEEP','1')=='1'):   # same as skinM + keep() in the page
    q=lbs(M,V,J,W)
    if not on:return q
    for s in(0,9):
        for up in(1,0):
            m=(V[:,1]>.98)&((V[:,0]>0)==(s==0))&((V[:,1]>1.262)==bool(up));u=((J>=9+s)&(J<=11+s))|((J==8+s)&bool(up));w=(W*u).sum(1);k=np.where(m&(w>=.004)&(w<=.996))[0]
            if not len(k):continue
            b=(8 if up else 9)+s;c=M[b][:,:3]@C[b]+M[b][:,3];d=np.zeros(len(k))
            for r in range(4):
                m_=M[J[k,r]];p=np.einsum('vij,vj->vi',m_[:,:,:3],V[k])+m_[:,:,3];d+=W[k,r]*np.linalg.norm(p-c,axis=1)
            v=q[k]-c;h=1-sst(.02,.40,(W[k]*(J[k]<2)).sum(1));q[k]=c+v*(1+(np.clip(d/np.maximum(np.linalg.norm(v,axis=1),1e-4),1,1.9)-1)*h)[:,None]
    return q
# the page's hinge() for the upper arm: a bent elbow squeezes the biceps out in front. Until 2026-12-31 only the page knew about it, so the flesh came through the front of the sleeve (good morning, elbows folded)
def hinge(M,V,J,W,q):
    for s in(0,9):
        A,L=M[8+s],M[9+s];c=C[9+s];u=A[:,:3].T@L[:,1];t=float(np.arccos(np.clip(u[1],-1,1)));l=float(np.hypot(u[0],u[2]))
        if t<.12 or l<1e-3:continue
        k_=np.where(((V[:,0]>0)==(s==0))&(V[:,1]>c[1])&(V[:,1]<1.29)&((W*((J>=8+s)&(J<=11+s))).sum(1)>.5))[0]
        if not len(k_):continue
        f=np.array([-u[0],0,-u[2]])/l;d=V[k_]-c;ax=A[:,:3]@f+L[:,:3]@f;ax/=np.linalg.norm(ax);r0=d@f;h=d[:,1];H=np.abs(h);T=np.tan(min(t,2.5)*.5);far=1-sst(.075,.165,H);w=sst(0.,.055,r0)*sst(.12,.60,t)*far
        x=np.maximum(r0,0)*min(T,1.2);g=np.hypot(H,x);k=sst(.5,1.7,t);g=H*(1-far)+g*far;r=r0+.0022*k*np.exp(-((g-x-.012)/.012)**2);lim=g/max(T,1e-3)+.0010;st=float(T>=1)*sst(1.,1.25,T);r=r*(1-st)+(np.minimum(r,lim)-np.log1p(np.exp(-np.abs(r-lim)*420))/420)*st
        o=c+(d-f*r0[:,None]-np.c_[0*h,h,0*h])+f*r[:,None]+np.c_[0*h,np.where(h<0,-g,g),0*h];e=.024+(.0003-.024)*sst(0.,.015,r0);m=sst(-e,e,h)[:,None];y=(o@A[:,:3].T+A[:,3])*m+(o@L[:,:3].T+L[:,3])*(1-m);q[k_]=q[k_]*(1-w)[:,None]+y*w[:,None]
        z=np.c_[np.abs(V[k_,0]),V[k_,1:]]-np.array([.2055,1.128,-.040]);k2=1/np.cos(min(t,2.1)*.5)-1;z=z*z;q[k_]-=ax*(min(k2*.024,.0125)*(np.exp(-z@np.array([3300.,2600.,1900.]))+.35*np.exp(-z@np.array([900.,1500.,900.]))))[:,None]
    return q
def posed(M,V,J,W,on=os.environ.get('KEEP','1')=='1'):return hinge(M,V,J,W,_keep(M,V,J,W,on)) if os.environ.get('HINGE','1')=='1' else _keep(M,V,J,W,on)
