# every movement: does muscle or bone poke out of the shell, how far does the shell stand off. old shell / new shell
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
from concurrent.futures import ProcessPoolExecutor
K,buf,P,ID,J,W,N,T,cn=load();nm=[(x[0] if x else '') for x in K['names']]+['']*80
ok=np.where((P[:,1]<1.47))[0][::3]
def sh(f):
    z=np.load(f);w=z['W'].astype(float);w=w/w.sum(1,keepdims=True);return z['V'],z['J'].astype(int),w,z['F']
S=[sh('v11/body.npz'),sh('v17/shell.npz')]
def run(m):
    F=frames(m);r=[]
    for V,j,w,f in S:
        o=[];g=[]
        for t in(.0,.25,.5):
            M=mats(K,F,t);X=kp.posed(M,P[ok],J[ok],W[ok],MV.index(m)>=12);Y=kp.posed(M,V,j,w,MV.index(m)>=12);a=np.cross(Y[f[:,1]]-Y[f[:,0]],Y[f[:,2]]-Y[f[:,0]]);n=np.zeros_like(Y)
            for k in range(3):np.add.at(n,f[:,k],a)
            n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;d,i=cKDTree(Y).query(X,k=3);e=((X[:,None]-Y[i])*n[i]).sum(2).min(1);o.append(e);b=V[:,1]<1.45;g.append(cKDTree(X).query(Y[b][::4])[0])
        o=np.concatenate(o);g=np.concatenate(g);r+=[100*(o>.003).mean(),1e3*np.percentile(o,99.8),1e3*np.median(g),1e3*np.percentile(g,95)]
    return m,r
if __name__=='__main__':
    A=[]
    with ProcessPoolExecutor(7) as ex:
        for m,r in ex.map(run,MV):A.append(r);print('%-10s out>3mm %4.1f%%→%4.2f%%  p99.8 %5.1f→%5.1f mm  gap median %4.1f→%4.1f p95 %4.1f→%4.1f'%(m,r[0],r[4],r[1],r[5],r[2],r[6],r[3],r[7]),flush=True)
    print('MEAN',np.mean(A,0).round(2))
