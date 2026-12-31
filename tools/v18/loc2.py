import sys;sys.path.insert(0,'v18');import vis;from slit import *
P=g(KK=600,push=.0015);n_=70
vis.G.clear()
for i in range(n_):
    y=1-2*(i+.5)/n_;r=np.sqrt(1-y*y);a=i*2.39996;vis.G.append((r*np.cos(a),y,r*np.sin(a)))
def go(a):
    m,t=a;M=mats(K,frames(m),t);o,i,q,n,fl=bad(M,P,ret=True);r=seen(o,q,'arm',1,mm=.6);y=V[F].mean(1);z_=(y[:,0]>.15)&(y[:,1]>1.04)&(y[:,1]<1.21);pts=q[np.unique(F[z_])];Fk=np.where(np.linalg.norm(q[F].mean(1)-pts.mean(0),axis=1)<.75)[0];ct=np.zeros(len(F))
    for A_,d,Z,b,O in r[2]:np.add.at(ct,Fk[O[b]],1)
    k=np.argsort(-ct)[:6];u=M[8][:,:3].T@M[9][:,1];f=np.array([-u[0],0,-u[2]])/np.hypot(u[0],u[2]);d=y-C[9]
    return m,r[0],r[1],f.round(2),[(int(ct[j]),j,'r0 %.4f h %.4f lat %.4f'%(d[j]@f,d[j][1],d[j]@np.cross(f,[0,1,0]))) for j in k]
if __name__=='__main__':
    with ProcessPoolExecutor(5) as ex:
        for x in ex.map(go,[('thrust',0),('facepull',.45),('row',.5),('ohext',.05),('bench',.4)]):print(*x,sep='\n   ')
