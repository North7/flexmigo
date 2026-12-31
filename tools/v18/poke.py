# where do muscles poke out of the shell at deep bends. python v18/poke.py
import sys;sys.path[:0]=['v17','v13','v11'];import gap3 as g3;from gap3 import *
def loc(m):
    F=frames(m);V,j,w,f=S[1];r=[]
    for t in(0,.25,.5):
        M=mats(K,F,t);h=MV.index(m)>=12;X=kp.posed(M,P[ok],J[ok],W[ok],h);Y=kp.posed(M,V,j,w,h);a=np.cross(Y[f[:,1]]-Y[f[:,0]],Y[f[:,2]]-Y[f[:,0]]);n=np.zeros_like(Y)
        for k in range(3):np.add.at(n,f[:,k],a)
        n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;d,i=cKDTree(Y).query(X,k=3);e=((X[:,None]-Y[i])*n[i]).sum(2).min(1);b=e>.003;q=ok[b]
        for nmx in np.unique(ID[q]):
            s=ID[q]==nmx;r.append((int(s.sum()),t,nm[nmx][:26],P[q][s].mean(0).round(2).tolist(),round(1e3*np.median(e[b][s]),1),round(1e3*d[b][s].min(1).max(),1)))
    return m,sorted(r,reverse=True)[:7]
if __name__=='__main__':
    with ProcessPoolExecutor(5) as ex:
        for m,r in ex.map(loc,['bsquat','row','backext','ohext','legraise','rdl','crunch']):
            print(m);[print('   ',*x) for x in r]
