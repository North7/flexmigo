# skin that ought to be under the shirt and is seen all the same: pictures from 10 sides at 6 moments, counted in square centimetres. python v34/leak.py move...
import sys,numpy as np,json;mvs=sys.argv[1:];sys.argv=['x'];exec(open('v31/seen.py').read().split("if __name__")[0])
N=260;FOV=np.radians(30);D=1.5;UND=np.zeros(len(SV),bool);UND[cand]=RR[cand]>.03;UND&=(SV[:,1]>1.08)
def ras(V,F,id0,Z,I,to,u,v,d):
    zz=D-(V-to)@d;ff=N/2/np.tan(FOV/2)/np.maximum(zz,.05);qx=(V-to)@u*ff+N/2;qy=N/2-(V-to)@v*ff;iz=1/np.maximum(zz,.05)
    P=np.stack([qx[F],qy[F],iz[F]],2);A=(P[:,1,0]-P[:,0,0])*(P[:,2,1]-P[:,0,1])-(P[:,2,0]-P[:,0,0])*(P[:,1,1]-P[:,0,1]);k=np.where((np.abs(A)>1e-6)&(P[:,:,0].max(1)>0)&(P[:,:,0].min(1)<N)&(P[:,:,1].max(1)>0)&(P[:,:,1].min(1)<N))[0]
    P=P[k];A=A[k];x0=np.floor(P[:,:,0].min(1)).astype(int);y0=np.floor(P[:,:,1].min(1)).astype(int);w=np.ceil(P[:,:,0].max(1)).astype(int)-x0+1;h=np.ceil(P[:,:,1].max(1)).astype(int)-y0+1;m=np.maximum(w,h)
    for lo,hi in((0,3),(3,6),(6,12),(12,40)):
        s=np.where((m>lo)&(m<=hi))[0]
        if not len(s):continue
        gy,gx=np.mgrid[0:hi,0:hi];X=(x0[s,None]+gx.ravel());Y=(y0[s,None]+gy.ravel());p=P[s];a=A[s,None]
        b1=((X-p[:,0,0,None])*(p[:,2,1]-p[:,0,1])[:,None]-(Y-p[:,0,1,None])*(p[:,2,0]-p[:,0,0])[:,None])/a;b2=((Y-p[:,0,1,None])*(p[:,1,0]-p[:,0,0])[:,None]-(X-p[:,0,0,None])*(p[:,1,1]-p[:,0,1])[:,None])/a
        o=(b1>=-.01)&(b2>=-.01)&(b1+b2<=1.01)&(X>=0)&(X<N)&(Y>=0)&(Y<N);z=p[:,0,2,None]*(1-b1-b2)+p[:,1,2,None]*b1+p[:,2,2,None]*b2;r,c=np.where(o);yy=Y[r,c];xx=X[r,c];zz_=z[r,c];q=np.argsort(zz_);yy,xx,zz_,t=yy[q],xx[q],zz_[q],k[s[r[q]]]
        g=zz_>Z[yy,xx];yy,xx,zz_,t=yy[g],xx[g],zz_[g],t[g];Z[yy,xx]=zz_;I[yy,xx]=t+id0
for mv in mvs:
    try:
        a=np.load('v19/sim/%s.xs.npz'%mv);X,Ms=a['X'],a['M'];S=json.load(open('v19/page/%s.json'%mv))['cloth'];b=open('v19/page/%s.bin'%mv,'rb').read();o,l=S['hid'];hid=np.unpackbits(np.frombuffer(b[o:o+l],'u1'))[:len(SV)].astype(bool)
    except Exception as e:print(mv,'?',repr(e)[:80],flush=True);continue
    fs=SF[~hid[SF].all(1)];R=[]
    for t in(0,.15,.3,.5,.7,.85):
        k=int(t*len(X));x=X[k].astype(float);M=Ms[k];y=posed(M,SV,SJ,SW);D_,I_=cKDTree(x[n0:]).query(y);un=(D_<.045)&(rim[n0:][I_]>.035)&(SV[:,1]>1.02)&~((np.abs(SV[:,0])<.095)&(SV[:,1]>1.44))&(GRc[n0:][I_,1]>1.05);un&=np.linalg.norm(SV-GRc[n0:][I_],axis=1)<.07;uf=un[fs].all(1);r=M[1][:,:3];to=r@np.array([0,1.28,0.])+M[1][:,3];up=r@[0,1,0]
        for az,el in[(z_*np.pi/3,.15) for z_ in range(6)]+[(.5,.9),(2.6,.9),(-.5,.9),(3.6,.9)]:
            d=r@np.array([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)]);u=np.cross(up,d);u/=np.linalg.norm(u);v=np.cross(d,u);Z=np.zeros((N,N));I=-np.ones((N,N),int)
            ras(x,T,0,Z,I,to,u,v,d);ras(y,fs,10**6,Z,I,to,u,v,d);g=I>=10**6;h=np.zeros((N,N),bool);h[g]=uf[I[g]-10**6];n_=int(h.sum())
            if n_:c=SV[fs[I[h]-10**6][:,0]].mean(0).round(2);R.append((round(n_*(D*2*np.tan(FOV/2)/N*100)**2,1),t,round(az,1),el,tuple(c.tolist())))
    R.sort(reverse=True);print('%-11s worst %5.1f cm2, sum %6.1f |'%(mv,R[0][0] if R else 0,sum(q_[0] for q_ in R)),' ; '.join('%.1f t%.2f az%.1f el%.1f at %s'%q_ for q_ in R[:3]),flush=True)
