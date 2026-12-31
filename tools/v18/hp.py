# the page's elbow / knee bend in numpy, to count triangles that end up inside out. python v18/hp.py [params]
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
K=json.load(open(RD+'walk.json'));C=np.array(K['c0']);_b=open(RD+'skin.bin','rb').read();_L={"count":66125,"p":[0,290849,8],"n":[290852,210572,4],"j":[501424,43712,4],"w":[545136,92619,4]};V=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J=rd(_b,_L,'j').astype(int);W=rd(_b,_L,'w')/255.;W=W/W.sum(1,keepdims=True);F=np.asarray(mo.decode_index_buffer(396234,4,_b[637756:637756+346486])).reshape(-1).view('<u4').reshape(-1,3).astype(int);N_=rd(_b,_L,'n').copy().view('i1')[:,:3]/127.
def vn(P):
    c=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);n=np.zeros_like(P);[np.add.at(n,F[:,k],c) for k in range(3)];return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
N0=N_/np.linalg.norm(N_,axis=1,keepdims=True);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
FA=C[11]-C[9];FA/=np.linalg.norm(FA)
def rot(ax,t):   # n x 3 x 3
    t=np.atleast_1d(t);s,k=np.sin(t),np.cos(t);q=1-k;x,y,z_=ax;K_=np.array([[0,-z_,y],[z_,0,-x],[-y,x,0]]);return np.eye(3)[None]+s[:,None,None]*K_+q[:,None,None]*(K_@K_)
def tw(M,i):
    a,b=(18,19) if i else (9,10);q=R_.from_matrix(M[a][:,:3].T@M[b][:,:3]).as_quat();f=FA*([-1,1,1] if i else 1);a_=2*np.arctan2(f@q[:3],q[3]);g=-1 if i else 1;a_*=g
    while a_<-1.6:a_+=2*np.pi
    while a_>4.68:a_-=2*np.pi
    return a_*g
from scipy.spatial.transform import Rotation as R_
def T44(M):return M[:,:3],M[:,3]
def skin(M,TW):
    q=np.einsum('vk,vkij->vij',W,M[J])
    for s in(0,1):
        k=9+9*s;a=(W*(J==k)).sum(1);b=(W*(J==k+1)).sum(1);m=((V[:,0]>0)==(s==0))&(a>=.004)&(b>=.004);i=np.where(m)[0];a,b=a[i],b[i];e=b/(a+b);t=TW[s];c=C[9]*([-1,1,1] if s else 1);x=FA*([-1,1,1] if s else 1)
        def wt(M_,ang):
            R=rot(x,ang);o=np.zeros((len(i),3,4));o[:,:,:3]=np.einsum('ij,vjk->vik',M_[:,:3],R);o[:,:,3]=np.einsum('ij,vj->vi',M_[:,:3],c-np.einsum('vij,j->vi',R,c))+M_[:,3];return o
        q[i]+=-M[k][None]*a[:,None,None]-M[k+1][None]*b[:,None,None]+(a+b)[:,None,None]*((1-e)[:,None,None]*wt(M[k],e*t)+e[:,None,None]*wt(M[k+1],(e-1)*t))
    return q
def keep(M,q,B):
    q=q.copy()
    for s in(0,9):
        for up in(1,0):
            u=((J>=9+s)&(J<=11+s))|((J==8+s)&bool(up));w=(W*u).sum(1);m=(V[:,1]>.98)&((V[:,0]>0)==(s==0))&((V[:,1]>1.262)==bool(up))&(w>=.004)&(w<=.996);k=np.where(m)[0];b=(8 if up else 9)+s;c=M[b][:,:3]@C[b]+M[b][:,3];d=np.zeros(len(k))
            for r in range(4):
                m_=M[J[k,r]];d+=W[k,r]*np.linalg.norm(np.einsum('vij,vj->vi',m_[:,:,:3],V[k])+m_[:,:,3]-c,axis=1)
            v=q[k]-c;h=1-ss(.02,.40,(W[k]*(J[k]<2)).sum(1));q[k]=c+v*(1+(np.clip(d/np.maximum(np.linalg.norm(v,axis=1),1e-4),1,1.9)-1)*h)[:,None]
    return q
def hinge(M,TW,q,n,part,P):
    # part: 'arm'/'leg', both sides
    q=q.copy();n=n.copy();info={}
    for s in(0,1):
        arm=part=='arm';A,L=M[(8 if arm else 3)+9*s],M[(9 if arm else 5)+9*s];c=(C[9] if arm else C[5])*([-1,1,1] if s else 1)
        am=(np.isin(J,[8,9,10,11,17,18,19,20])*W).sum(1)>.5
        i=np.where(((V[:,0]>0)==(s==0))&((am&(V[:,1]>.955)&(V[:,1]<1.29)) if arm else (~am&(V[:,1]>.262)&(V[:,1]<.675))))[0]
        u=A[:,:3].T@L[:,1];t=np.arccos(np.clip(u[1],-1,1));l=np.hypot(u[0],u[2]);info[s]=(t,TW[s])
        if t<.12:continue
        f=np.array([-u[0],0,-u[2]])/l;p=V[i];d=p-c;ax=A[:,:3]@f+L[:,:3]@f;ax/=np.linalg.norm(ax);r0=d@f;h=d[:,1];H=np.abs(h)
        w,o,Mx=P(arm,s,t,r0,h,H,d,f,c,i,A,L,TW)
        pos=np.einsum('vij,vj->vi',Mx[:,:,:3],o)+Mx[:,:,3];q[i]=q[i]*(1-w)[:,None]+pos*w[:,None]
        nn=np.einsum('vij,vj->vi',Mx[:,:,:3],N0[i]);nn=n[i]*(1-w)[:,None]+nn*w[:,None];n[i]=nn/np.linalg.norm(nn,axis=1,keepdims=True)
        if arm:
            dd=np.c_[np.abs(p[:,0]),p[:,1:]]-[.2055,1.128,-.040];k=1/np.cos(min(t,2.1)*.5)-1;q[i]-=ax*(min(k*.024,.0125)*(np.exp(-(dd*dd)@[3300.,2600.,1900.])+.35*np.exp(-(dd*dd)@[900.,1500.,900.])))[:,None]
    return q,n,info
def cur(arm,s,t,r0,h,H,d,f,c,i,A,L,TW,W0=(-.004,.040),E0=.024,E1=None,tcap=None,wb=0):
    T=np.tan(min(t,2.5)*.5);far=1-(ss(.075,.165,H) if arm else ss(.095,.205,H));w=ss(W0[0],W0[1],r0)*ss(.12,.60,t)*far
    x=np.maximum(r0,0)*min(T,1.2 if arm else .95);g=np.cbrt(H**3+x**3);k=ss(.5,1.7,t);g=H+(g-H)*far
    r=r0+(.0022 if arm else .0030)*k*np.exp(-((g-x-.012)/.012)**2);lim=g/max(T,1e-3);r2=-np.log(np.exp(-r*260)+np.exp(-lim*260))/260;m=(T>=1)*ss(1,1.25,T);r=r+(r2-r)*m
    o=c+(d-np.outer(r0,f)-np.c_[0*h,h,0*h])+np.outer(r,f)+np.c_[0*h,np.where(h<0,-g,g),0*h]
    Lm=np.repeat(L[None],len(h),0)
    if arm:
        q=(W[i]*(J[i]==9+9*s)).sum(1);e=(W[i]*(J[i]==10+9*s)).sum(1);a=np.where(q+e>.004,e/np.maximum(q+e,.3)*TW[s],0);x_=FA*([-1,1,1] if s else 1);R=rot(x_,a);Lm[:,:,:3]=np.einsum('ij,vjk->vik',L[:,:3],R);Lm[:,:,3]=np.einsum('ij,vj->vi',L[:,:3],c-np.einsum('vij,j->vi',R,c))+L[:,3]
    e=E0+((E1 if E1 else(.0060 if arm else .0105))-E0)*ss(.0,.036,r0);k=ss(-1,1,h/e)[:,None,None];return w,o,Lm+(A[None]-Lm)*k
def bad(M,P=cur,part='arm',ret=False):
    TW=[tw(M,0),tw(M,1)];B=skin(M,TW);q=np.einsum('vij,vj->vi',B[:,:,:3],V)+B[:,:,3];q=keep(M,q,B);n=np.einsum('vij,vj->vi',B[:,:,:3],N0);n/=np.linalg.norm(n,axis=1,keepdims=True);q0,n0_=q,n;q,n,info=hinge(M,TW,q,n,part,P)
    y=V[F].mean(1);z_=(np.abs(y[:,0])>.15)&(y[:,1]>1.02)&(y[:,1]<1.23) if part=='arm' else (y[:,1]>.36)&(y[:,1]<.60)
    c=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]);A0=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);e=n[F].mean(1);flip=z_&((c*e).sum(1)<0);ar=np.linalg.norm(c,axis=1)/2
    out=(int(flip.sum()),ar[flip].sum()*1e6);return (out,info,q,n,flip) if ret else (out,info)
if __name__=='__main__':
    for m,t in(('thrust',0),('dip',.45),('ohext',.05),('row',.5),('facepull',.45),('pushup',.45),('curl',.3),('bench',.4),('ohp',0),('chinup',.5)):
        o,i,q,n,fl=bad(mats(K,frames(m),t),ret=True);y=V[F[fl]].mean(1);print('%-9s'%m,o[0],'%.0f mm2'%o[1],'bend %.0f tw %.0f | bend %.0f tw %.0f'%(*np.degrees(i[0]),*np.degrees(i[1])),np.r_[np.abs(y).min(0),np.abs(y).max(0)].round(3) if fl.any() else '')
