# front rack: the bar first (on the skin and shirt of the raised shoulders), then hands that hook it, then the elbow; every joint inside what a body can do. Chest upright, chest frame.
from fsq import *
import itertools,os
r0=un(C['ulnaL']-C['humL']);f0=un(C['handL']-C['ulnaL']);p0=np.cross(X,r0) if 'X' in globals() else np.cross(V3(1,0,0),r0)
HKS=[float(x) for x in os.environ.get('HK','0,.02,.035,.05').split(',')]
def hands():
    A=[]
    for rho in np.radians(np.arange(0,360,8)):
        for psi in np.radians(np.arange(-32,33,8)):
            n=V3(0,np.cos(rho),np.sin(rho));f=rx(np.pi/2)@n
            for g in(f,-f):A.append(Ro.from_rotvec(n*psi).as_matrix()@frame(g,n))
    return np.array(A)
HR=hands();rows=[]
def signed(a,b,ax):return np.degrees(np.arctan2(np.einsum('...i,...i',np.cross(a,b),ax),np.einsum('...i,...i',a,b)))
for lift in range(48,86,6):
    for prot,elev in itertools.product((10,18,26),(8,16,24)):
        a=rad(lift);d=V3(.03,-np.cos(a),np.sin(a));b=armpose(d,fold(d,V3(.2,-1,.6),135),prot,elev,lift);R,P=bones(b.f);S=b.f['humL'][1];ys=np.arange(1.42,1.505,.01)
        th=table(skinp(R,P,XM,C0,UP),ys);tf=table(skinp(R,her(R,P),XF,C1,UP),ys);best=None
        for i,y in enumerate(ys):
            z=max(th[i][0],tf[i][0])/1e3
            if z>.150:continue
            for hk in HKS:
                o=np.einsum('nij,j->ni',HR,GRIP+V3(0,-hk,-.006 if hk else 0))
                for gx in np.arange(.20,.31,.015):
                    Wr=V3(gx,y,z)-o;v=Wr-S;D=np.linalg.norm(v,axis=1);ok=(D<LA+LF-.01)&(D>.10);u=v/D[:,None];p_=(LA*LA-LF*LF+D*D)/(2*D);h=np.sqrt(np.maximum(LA*LA-p_*p_,1e-9))
                    a1=np.cross(u,V3(1,0,0));a1/=np.linalg.norm(a1,axis=1,keepdims=True)+1e-9;a2=np.cross(u,a1);A_=h*a1[:,1];B_=h*a2[:,1];C_=-LA*np.cos(a)-u[:,1]*p_;M_=np.hypot(A_,B_);ok&=np.abs(C_)<M_;ph=np.arctan2(B_,A_)
                    for sg in(1,-1):
                        t=ph+sg*np.arccos(np.clip(C_/M_,-1,1));E=u*p_[:,None]+h[:,None]*(np.cos(t)[:,None]*a1+np.sin(t)[:,None]*a2);dd=E/LA;fd=(v-E)/LF
                        ex=E[:,0]+S[0];tow=np.degrees(np.arctan2(dd[:,2],dd[:,0]))
                        elb=np.degrees(np.arccos(np.clip(np.einsum('ni,ni->n',dd,fd),-1,1)))
                        # turn: carry the resting flexion side along with the swing of the upper arm, then the angle left about the upper arm
                        cx=np.cross(r0,dd);co=dd@r0;q=p0+np.cross(cx,p0)+np.cross(cx,np.cross(cx,p0))/(1+co)[:,None]
                        fl=fd-np.einsum('ni,ni->n',fd,dd)[:,None]*dd;fl/=np.linalg.norm(fl,axis=1,keepdims=True)+1e-9
                        q0=f0-(f0@r0)*r0;q0=un(q0);qq=q0+np.cross(cx,q0)+np.cross(cx,np.cross(cx,q0))/(1+co)[:,None];turn=signed(qq,fl,dd)
                        vv=np.einsum('nji,nj->ni',HR,fd);c=np.cross(vv,f0);s=np.linalg.norm(c,axis=1);an=np.degrees(np.arctan2(s,vv@f0));w=c/(s[:,None]+1e-9)*an[:,None];bend,side=w[:,0],w[:,2]
                        cst=(np.maximum(0,elb-144)/3)**2+(np.maximum(0,bend-85)/5)**2+(np.maximum(0,-10-bend)/8)**2+(np.maximum(0,np.abs(side)-20)/4)**2+(np.maximum(0,-turn-75)/6)**2+(np.maximum(0,turn-40)/6)**2+(np.maximum(0,.16-ex)/.01)**2+(np.maximum(0,ex-.23)/.02)**2+((90-lift)/18)**2+(hk/.03)**2*.5+(np.maximum(0,Wr[:,0]-ex-.09)/.02)**2+(np.abs(side)/20)**2*.3
                        cst=np.where(ok&(E[:,2]>.05),cst,1e9);j=int(np.argmin(cst))
                        if best is None or cst[j]<best[0]:best=(cst[j],y,z,hk,gx,j,elb[j],bend[j],side[j],turn[j],tow[j],ex[j],(E+S)[j],Wr[j],HR[j])
        if best:rows.append((best[0],lift,prot,elev,best))
rows.sort(key=lambda r:r[0])
for c,lift,prot,elev,q in rows[:14]+[min((r for r in rows if r[1]==l),key=lambda r:r[0]) for l in sorted({r[1] for r in rows})]:print('%6.2f lift %d prot %d elev %d | bar y %.2f z %.3f | hook %.0f grip x %.2f | elbow %.0f wrist %.0f side %.0f turn %.0f toward %.0f | elbow at %s wrist at %s'%(c,lift,prot,elev,q[1],q[2],q[3]*1e3,q[4],q[6],q[7],q[8],q[9],q[10],np.round(q[12],2),np.round(q[13],2)))
import pickle;pickle.dump(rows,open('v31/fsr.pkl','wb'))
