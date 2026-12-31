# where skin comes out through the clothes: as solved, and as packed for the page. peek.py <check npz> ; positive mm = skin outside the cloth
import sys,numpy as np;from scipy.spatial import cKDTree
def vn(X,T):
    c=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);v=np.zeros_like(X);[np.add.at(v,T[:,q],c) for q in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-15)
def peek(sk,ix,cl,T,far=.012):   # -> skin points outside, how far (m), the triangle, its weights
    sk,cl=sk.astype(float),cl.astype(float);ns=vn(sk,ix);A,B,C=(cl[T[:,q]] for q in range(3));cen=(A+B+C)/3;tn=np.cross(B-A,C-A);tn/=np.linalg.norm(tn,axis=1,keepdims=True)+1e-15;t=cKDTree(cen);d,j=t.query(sk,k=12,distance_upper_bound=.03)
    best=np.full(len(sk),9.);dep=np.zeros(len(sk));tri=-np.ones(len(sk),int);bw=np.zeros((len(sk),3))
    for q in range(12):
        k=np.where(j[:,q]<len(T))[0];h=j[k,q];x=sk[k]-A[h];n=tn[h];e=(x*n).sum(1);e1,e2=B[h]-A[h],C[h]-A[h];y=x-e[:,None]*n;a,b,c=(e1*e1).sum(1),(e1*e2).sum(1),(e2*e2).sum(1);p1,p2=(y*e1).sum(1),(y*e2).sum(1);D=a*c-b*b+1e-20;v=(c*p1-b*p2)/D;w=(a*p2-b*p1)/D
        g=(v>-.02)&(w>-.02)&(v+w<1.02)&((ns[k]*n).sum(1)>.2)&(abs(e)<best[k]);r=k[g];best[r]=abs(e[g]);dep[r]=e[g];tri[r]=h[g];bw[r]=np.c_[1-v-w,v,w][g]
    m=(tri>=0)&(dep>0)&(dep<far);return np.where(m)[0],dep[m],tri[m],bw[m]
if __name__=='__main__':
    z=np.load(sys.argv[1]);p=z['p']
    for a,b,nm in(('skin','cloth','solved'),('skinp','clothp','packed')):
        for i in range(len(z['ks'])):
            k,d,_,_=peek(z[a][i],z['ix'],z[b][i],z['T'])
            print(nm,'t %.2f'%z['tk'][i],'points out',len(k),'most mm %.1f'%(d.max()*1e3 if len(d) else 0),'where',p[k[np.argsort(-d)[:3]]].round(2).tolist())
