import sys;sys.path.insert(0,'v18');from try_ import *
P=partial(gen,E1=.001,ew=(0,.015),p=2.)
for m,t in(('dip',.45),('ohext',.05),('facepull',.45),('pushup',.45)):
    o,i,q,n,fl=bad(mats(K,frames(m),t),P,ret=True);r=seen(o,q,'arm',1);y=V[F].mean(1);z_=(y[:,0]>.15)&(y[:,1]>1.04)&(y[:,1]<1.21);pts=q[np.unique(F[z_])];Fk=np.where(np.linalg.norm(q[F].mean(1)-pts.mean(0),axis=1)<.75)[0];ct=np.zeros(len(F))
    for A_,d,Z,b,O in r[2]:np.add.at(ct,Fk[O[b]],1)
    k=np.argsort(-ct)[:7];M=mats(K,frames(m),t);u=M[8][:,:3].T@M[9][:,1];f=np.array([-u[0],0,-u[2]])/np.hypot(u[0],u[2]);print(m,'f',f.round(2));[print('   px',int(ct[j]),'rest',(y[j]-C[9]).round(4),'r0 %.4f h %.4f lat %.4f'%((y[j]-C[9])@f,y[j][1]-C[9][1],(y[j]-C[9])@np.cross(f,[0,1,0]))) for j in k]
