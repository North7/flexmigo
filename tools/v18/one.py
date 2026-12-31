import sys;sys.path.insert(0,'v18');import vis;from slit import *
P=g(KK=420,push=.001,E1=.0003,W00=0.);M=mats(K,frames('thrust'),0);o,i,q,n,fl=bad(M,P,ret=True);az,el=-.3,1.2
vis.G[:]=[(np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el))]
tot,w,r=seen(o,q,'arm',1,mm=.35);A_,d,Z,b,O=r[0];y=V[F].mean(1);z_=(y[:,0]>.15)&(y[:,1]>1.04)&(y[:,1]<1.21);pts=q[np.unique(F[z_])];Fk=np.where(np.linalg.norm(q[F].mean(1)-pts.mean(0),axis=1)<.75)[0]
print('backface mm2',b.sum()*.35**2)
u=M[8][:,:3].T@M[9][:,1];f=np.array([-u[0],0,-u[2]])/np.hypot(u[0],u[2]);ct=np.zeros(len(F));np.add.at(ct,Fk[O[b]],1)
for j in np.argsort(-ct)[:6]:print(int(ct[j]),'r0,h',[(round(float((V[v]-C[9])@f),4),round(float(V[v,1]-C[9][1]),4)) for v in F[j]],'arm',[(J[v].tolist(),W[v].round(2).tolist()) for v in F[j][:1]])

c=M[8][:,:3]@C[9]+M[8][:,3];B=basis(d);X=q@B.T;lo=X[np.unique(F[Fk])].min(0)-.004;s=((c@B.T-lo)[:2]/.00035).astype(int);a=130
sh=np.einsum('ij,j->i',n[F].mean(1),np.array(d)/np.linalg.norm(d));I=np.where(O>=0,np.clip(sh[Fk[np.maximum(O,0)]],0,1)*200+40,0);I[b]=255
# depth steps show slits
W_=I[max(s[1]-2*a,0):s[1]+2*a,max(s[0]-2*a,0):s[0]+2*a][::-1].astype('u1');open('$WORK/shots/o.pgm','wb').write(b'P5 %d %d 255\n'%W_.shape[::-1]+W_.tobytes())
