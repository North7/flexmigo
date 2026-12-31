# chair, warrior1: the upper arm starts turned 126 deg inward (people reach 70-90) and unwinds 215 deg on the way up. Turn upper arm + ulna about the arm's own line onto a natural path; forearm (radius) and hand stay where they are.
# python v31/untwist.py <move> [write]
import sys,json;import numpy as np;from scipy.spatial.transform import Rotation as Ro
from twist import WK,C0,tw
m=sys.argv[1];d=json.load(open(WK+m+'.json'));F=np.array(d['frames'],float);nf=F.shape[1]
def pron(F,s):
    u,r=(9,10) if s==0 else (18,19);q=(Ro.from_quat(F[u,:,:4]).inv()*Ro.from_quat(F[r,:,:4])).as_quat();q*=np.where(q[:,3:]<0,-1,1);v=C0[(11 if s==0 else 20)]-C0[u];v/=np.linalg.norm(v);t=np.degrees(2*np.arctan2(q[:,:3]@v,q[:,3]));return ((t+180)%360-180)*(1 if s==0 else -1)
def show(F,n):
    k=np.arange(0,nf,nf//12)
    for s in(0,1):
        t,e=tw(F,s);S,E,W=(F[i,:,4:] for i in((8,9,11) if s==0 else (17,18,20)));a=E-S;b=W-E;fl=np.degrees(np.arccos(np.clip((a*b).sum(1)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1),-1,1)))
        print(n,'LR'[s],'elev',e[k].round().astype(int).tolist(),'\n     twist',t[k].round().astype(int).tolist(),'\n     pron ',pron(F,s)[k].round().astype(int).tolist(),'\n     elbow',fl[k].round().astype(int).tolist())
if __name__=='__main__':
    show(F,m)
    if 'write' in sys.argv:
        Wk=np.array(json.load(open(WK+'walk.json'))['frames'],float);tL,eL=tw(Wk,0);G=F.copy()
        for s in(0,1):
            h,u,r,a=(8,9,10,11) if s==0 else (17,18,19,20);sg=1 if s==0 else -1
            t,e=tw(F,s);tk,ek=tw(Wk,s);k0=int(np.argmin(ek));loc=lambda X,p,c:Ro.from_quat(X[p,:,:4]).inv()*Ro.from_quat(X[c,:,:4])
            x=np.clip((e-e.min()-3)/(150-e.min()),0,1);w=x*x*(3-2*x)
            ax=(C0[u]-C0[h]);ax/=np.linalg.norm(ax);want=8+(t[e.argmax()]-8)*w;dt=(want-t+180)%360-180
            H=Ro.from_quat(F[h,:,:4])*Ro.from_rotvec(np.radians(dt*sg)[:,None]*ax)
            def bl(p,c):
                A=loc(Wk,p,c)[k0];B=loc(F,p,c)[int(e.argmax())];rv=(A.inv()*B).as_rotvec();return A*Ro.from_rotvec(w[:,None]*rv)
            U=H*loc(F,h,u);R=U*bl(u,r);A=R*bl(r,a);S=F[h,:,4:];pu=S+H.apply(C0[u]-C0[h]);pr=pu+U.apply(C0[r]-C0[u]);pa=pr+R.apply(C0[a]-C0[r])
            for b,q,pp in((h,H,S),(u,U,pu),(r,R,pr),(a,A,pa)):
                Q=q.as_quat();
                for i in range(nf):
                    if i and Q[i]@Q[i-1]<0:Q[i]*=-1
                G[b,:,:4]=Q;G[b,:,4:]=pp
        show(G,'new');print('hand moved at most %.0f mm, at the top %.1f mm'%(np.linalg.norm(G[11,:,4:]-F[11,:,4:],axis=1).max()*1e3,np.linalg.norm(G[11,e.argmax(),4:]-F[11,e.argmax(),4:])*1e3))
        print('fastest twist per frame deg %.1f (was %.1f)'%(np.abs(np.diff(tw(G,0)[0])).max(),np.abs((np.diff(tw(F,0)[0])+180)%360-180).max()))
        d={'frames':[[[round(float(v),5) for v in f] for f in b] for b in G]};json.dump(d,open('mov/%s.json'%m,'w'),separators=(',',':'))
