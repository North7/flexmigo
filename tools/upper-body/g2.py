import sys;sys.path.insert(0,'v11');from g import *
def grip2(p,g=1,A=(1.6,1.75,1.75,1.8),B=(.0,.05,.10,.10),C=(.0,.15,.2,.1),TA=.35,TB=.9):
    p=p.copy();X=np.abs(p[:,0]);m=(X>.2)&(p[:,1]<.885)&(p[:,1]>.72);th=m&(X>.285)&(p[:,1]>.792)&(p[:,2]>.072-.35*(p[:,1]-.8));o=p.copy()
    f=m&~th;q=p[f];x=X[f];d=lambda c,e,n:(q[:,1]-c)*n[0]+(q[:,2]-e)*n[1]
    a=(f4(x,(.811,.805,.8,.799)),f4(x,(.06,.058,.056,.056)));b=(f4(x,(.7915,.778,.77,.7713)),f4(x,(.087,.0895,.091,.0827)));c=(f4(x,(.794,.781,.769,.769)),f4(x,(.106,.115,.118,.1055)))
    w1=ss(-.007,.007,d(*a,(-.65,.76)));w2=ss(-.006,.006,d(*b,(-.34,.94)));w3=ss(-.005,.005,d(*c,(.34,.94)))
    r=fl(q,*c,g*w3*f4(x,C));r=fl(r,*b,g*w2*f4(x,A));r=fl(r,*a,g*w1*f4(x,B));o[f]=r
    q=p[th];a=(.848,.072);b=(.831,.104);w1=ss(-.006,.008,(q[:,1]-a[0])*-.85+(q[:,2]-a[1])*.52);w2=ss(-.007,.007,(q[:,1]-b[0])*-.55+(q[:,2]-b[1])*.83);r=fl(q,*b,-g*w2*TB);r=fl(r,*a,g*w1*TA);o[th]=r
    return o
def draw(Ps,name,bars,xs=(.215,.235,.252,.27,.29)):
    S=330;im=np.full((S*len(Ps),S*(len(xs)+2),3),25,'u1')
    for r,(P,(by,bz)) in enumerate(zip(Ps,bars)):
        T=P[F]
        for k,x0 in enumerate(xs):
            s=T[:,:,0]-x0;m=(s.min(1)<0)&(s.max(1)>0)&(T[:,:,1].max(1)<.90)&(T[:,:,1].min(1)>.72)
            for t,a in zip(T[m],s[m]):
                q=[t[i]+(t[(i+1)%3]-t[i])*(a[i]/(a[i]-a[(i+1)%3])) for i in range(3) if a[i]*a[(i+1)%3]<0]
                if len(q)==2:
                    for u in np.linspace(0,1,20):
                        z=q[0]+(q[1]-q[0])*u;X=int(z[2]/.16*S);Y=int((.90-z[1])/.16*S)
                        if 0<=X<S and 0<=Y<S:im[r*S+Y,k*S+X]=(230,190,160)
            for t in np.linspace(0,6.28,250):
                X=int((bz+.014*np.cos(t))/.16*S);Y=int((.90-by-.014*np.sin(t))/.16*S);im[r*S+Y,k*S+X]=(120,200,255)
        # shaded views: front of the palm (+z) and oblique, with the bar
        t=np.linspace(0,2*np.pi,60);u=np.linspace(.16,.36,200);bar=np.array([(uu,by+.014*np.sin(tt),bz+.014*np.cos(tt)) for uu in u for tt in t])
        m=(T[:,:,0].min(1)>.17)&(T[:,:,1].max(1)<.93);TT=T[m];w=np.array([(i/8,j/8,1-(i+j)/8) for i in range(9) for j in range(9-i)]);pt=np.einsum('sk,tkj->tsj',w,TT).reshape(-1,3);nn=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12;nn=np.repeat(nn,len(w),0);bn=np.array([(0,np.sin(tt),np.cos(tt)) for uu in u for tt in t])
        for k,(az,el) in enumerate(((.0,0.),(1.0,-.5))):
            Ry=np.array([[np.cos(az),0,-np.sin(az)],[0,1,0],[np.sin(az),0,np.cos(az)]]);Rx=np.array([[1,0,0],[0,np.cos(el),-np.sin(el)],[0,np.sin(el),np.cos(el)]]);R=Rx@Ry;c=np.array([.26,.82,.08]);A=np.r_[(pt-c)@R.T,(bar-c)@R.T];N=np.r_[nn@R.T,bn@R.T];col=np.r_[np.tile((.85,.62,.5),(len(pt),1)),np.tile((.55,.7,.85),(len(bar),1))];sh=.25+.75*np.clip(np.abs(N@[.3,.4,.86]),0,1);o=np.argsort(A[:,2]);X=(S/2+A[o,0]/.2*S).astype(int);Y=(S/2-A[o,1]/.2*S).astype(int);g_=(X>=0)&(X<S)&(Y>=0)&(Y<S);I=np.full((S,S,3),25,'u1');I[Y[g_],X[g_]]=((col*sh[:,None])[o][g_]*255);im[r*S:r*S+S,(len(xs)+k)*S:(len(xs)+k+1)*S]=I
    h,w_=im.shape[:2];raw=b''.join(b'\0'+im[y].tobytes() for y in range(h));ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(name,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w_,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
if __name__=='__main__':
    bar=(.800,.0945)
    draw([grip2(V),grip2(V,A=(1.75,1.9,1.9,1.95),B=(.1,.15,.2,.2),C=(.3,.5,.5,.5),TA=.1,TB=1.2),grip2(V,A=(1.5,1.6,1.6,1.7),B=(.15,.25,.3,.3),C=(.6,.7,.7,.7),TA=-.3,TB=.6)],'v11/sim/g2.png',[bar]*3)
