# bar.py <P> <move> <rod file> <radius> <half length> : the bar at every key of the drive
import sys,numpy as np;P,m,rf,r,L=sys.argv[1:6];r=float(r);L=float(L);O=P+'/dl/root/out/';z=np.load(O+m+'_drive.npz');fr=z['fr'];R=np.fromfile(rf,'<f4').reshape(-1,2).astype(float)
n=20;a=np.arange(n)*2*np.pi/n;VV,FF=[],[];o=float(sys.argv[6]) if len(sys.argv)>6 else 0   # sixth: where the bar goes on outside the hands (legs outside the hands, as in the sumo deadlift), to .45
for x0,x1 in [(-L,L)]+([(o,.45),(-.45,-o)] if o else []):
    xs=np.linspace(x0,x1,int((x1-x0)/.008)+1);V=np.array([[x,r*np.cos(t),r*np.sin(t)] for x in xs for t in a]+[[x0,0,0],[x1,0,0]]);F=[]
    for i in range(len(xs)-1):
        for k in range(n):p,q,u,w=i*n+k,i*n+(k+1)%n,(i+1)*n+k,(i+1)*n+(k+1)%n;F+=[[p,q,u],[q,w,u]]
    e=len(xs)*n;l=(len(xs)-1)*n
    for k in range(n):F+=[[e,(k+1)%n,k],[e+1,l+k,l+(k+1)%n]]
    F=np.array(F);v=V[F];vol=np.einsum('ij,ij->i',v[:,0]-[x0,0,0],np.cross(v[:,1]-[x0,0,0],v[:,2]-[x0,0,0])).sum();F=F if vol>0 else F[:,::-1];FF.append(F+sum(map(len,VV)));VV.append(V)
V,F=np.concatenate(VV),np.concatenate(FF)
Y=np.array([V+[0,R[f,0],R[f,1]] for f in fr]);np.savez(O+m+'_bar.npz',Y=Y,F=F);print('bar',V.shape,F.shape)
ip,D=z['ip'],z['Y'];sf=np.zeros(len(z['X']),bool);sf[np.unique(z['S'])]=1;k=sf[ip]
for i in range(len(fr)):
    y=D[i][k];y=y[(abs(y[:,0])<L+.02)|((abs(y[:,0])>o-.02) if o else False)];d=np.hypot(y[:,1]-R[fr[i],0],y[:,2]-R[fr[i],1]);j=d.argmin()
    if d[j]<r+.012:print('key',i,fr[i],'a fixed skin point only %.1f mm from the bar surface'%((d[j]-r)*1e3),y[j].round(3))
