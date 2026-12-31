# static optimization + scoring against the measured curves, by the rules written down beforehand
import numpy as np,json,sys
from scipy.optimize import lsq_linear,minimize
S=sys.argv[1];w=json.load(open(S+'/walker/walk.json'));E={g['key']:g for g in w['groups'] if g.get('squat')};n=60;ph=np.arange(n)/n
MAP={'raj':dict(gas=['gasmed','gaslat'],sol=['soleus'],ta=['tibant'],rf=['recfem'],vl=['vaslat'],vm=['vasmed'],bf=['bflh'],st=['semiten'],gx=['glmax1','glmax2','glmax3'],gm=['glmed1','glmed2','glmed3']),
 'g2392':dict(gas=['med_gas','lat_gas'],sol=['soleus'],ta=['tib_ant'],rf=['rect_fem'],vl=['vas_lat'],vm=['vas_med'],bf=['bifemlh'],st=['semiten'],gx=['glut_max1','glut_max2','glut_max3'],gm=['glut_med1','glut_med2','glut_med3'])}
def solve(D,p=2,passive=True,side=0.):
    tau=D['tau'].copy();h=np.linspace(0,1,n);A_=[];rs=[]
    if side:                                  # each foot also pushes the floor outwards by this share of body weight
        hh=.86-.42*(.5-.5*np.cos(2*np.pi*h));tau[:,1]-=side*735*hh
    x=None
    for k in range(n):
        A=D['arm'][k]*D['cap'][k];b=tau[k]-(D['arm'][k]@D['pas'][k] if passive else 0);m=A.shape[1];nd=len(b)
        big=np.c_[A,np.eye(nd)*100];W=300.
        r=lsq_linear(np.r_[np.c_[np.eye(m),np.zeros((m,nd))],np.c_[np.zeros((nd,m)),np.eye(nd)*30],W*big/50],np.r_[np.zeros(m+nd),W*b/50],bounds=(np.r_[np.zeros(m),-np.full(nd,9.)],np.r_[np.ones(m),np.full(nd,9.)]),max_iter=200);a=r.x
        if p==3:
            c={'type':'eq','fun':lambda z:(big@z-b)/50,'jac':lambda z:big/50}
            q=minimize(lambda z:(z[:m]**3).sum()+1e3*(z[m:]**2).sum(),a,jac=lambda z:np.r_[3*z[:m]**2,2e3*z[m:]],constraints=c,bounds=[(0,1)]*m+[(-9,9)]*nd,method='SLSQP',options=dict(maxiter=150));a=q.x
        A_.append(a[:m]);rs.append(a[m:]*100)
    return np.array(A_),np.abs(np.array(rs)).max(0)
lev=lambda v:0 if v<15 else 1 if v<=40 else 2
def curves(D,A,name):
    mu=[str(x)[:-2] for x in D['mus']];F=D['fmax'];o={}
    for g,l in MAP[name].items():
        i=[mu.index(x) for x in l];o[g]=(A[:,i]*F[i]).sum(1)/F[i].sum()
    return o
def score(o,show=True):
    er=[];ok=0;R={}
    for g in E:
        c=np.array(E[g]['squat']['c']);a=o[g];pk=a.max();r=np.corrcoef(a,c)[0,1] if a.std()>1e-6 else 0
        d=abs(a.argmax()-c.argmax())/n;d=min(d,1-d);e=abs(a/max(pk,1e-6)-c).mean();er.append(e);m=E[g]['squat'].get('m');L=None if m is None else lev(m)==lev(pk*100)
        R[g]=(r,d,pk*100,m,L,e)
        if show:print('%-3s r %5.2f%s  peak off %3.0f%%%s  peak act %5.1f%% meas %s%s  err %.2f'%(g,r,'*' if r>=.8 else ' ',d*100,'*' if d<=.1 else ' ',pk*100,m,'*' if L else ' ',e),'| at',round(a.argmax()/n,2),round(c.argmax()/n,2))
    return R,np.mean(er)
if __name__=='__main__':
    k=np.load('raj_kin.npz');q=k['X'][:,list(k['names']).index('knee_angle_r')];dep=(q-q.min())/np.ptp(q);dep=dep/dep.max()
    print('depth-only error %.3f'%score({g:dep for g in E},False)[1]);sv={'depth':dep}
    for name in('raj','g2392'):
        D=np.load(name+'_dyn.npz');A,rs=solve(D);o=curves(D,A,name);print('=====',name,'help torque Nm',rs.round(1),'max act',A.max().round(2));R,e=score(o);print('mean error %.3f'%e)
        for g in o:sv[name+'_'+g]=o[g]
        for lab,kw in(('cubic',dict(p=3)),('no passive',dict(passive=False)),('push out 5%',dict(side=.05)),('push in 5%',dict(side=-.05))):
            A2,_=solve(D,**kw);R2,e2=score(curves(D,A2,name),False);print('  %-12s err %.3f  r:'%(lab,e2),{g:round(float(v[0]),2) for g,v in R2.items()},'pk',{g:round(float(v[2])) for g,v in R2.items()})
    np.savez('result.npz',**sv)
