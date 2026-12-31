# where the bar comes to rest on the body: lowest place it can lie without entering skin
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
b=np.load('v11/body.npz');BV,BJ,BW=b['V'],b['J'].astype(int),b['W'];K=json.load(open(RD+'walk.json'));C=np.array(K['c0'])
dom=BJ[np.arange(len(BJ)),BW.argmax(1)];TR=np.isin(dom,[0,1,3,4,5,12,13,14,21,22,23,24])&(np.abs(BV[:,0])<.26)
def cloud(M,xm):
    X=kp.lbs(M,BV[TR],BJ[TR],BW[TR]);return X[np.abs(X[:,0])<xm]
def top(X,z,r):   # height of the bar centre when it lies on top at z
    d=r*r-(X[:,2]-z)**2;k=d>0;return (X[k,1]+np.sqrt(d[k])).max()
if __name__=='__main__':
    F=json.load(open(RD+'thrust.json'));B=np.array(F['bar']);h=lambda M,i:M[i][:,:3]@C[i]+M[i][:,3]
    for i in(0,15,20,25,30,40,55):
        M=mats(K,F['frames'],i/120);X=cloud(M,.20);z0=h(M,3)[2];zs=np.arange(-.08,.17,.02);print(i,'hip y %.3f z %.3f now dy %.3f dz %.3f |'%(h(M,3)[1],z0,B[i,0]-h(M,3)[1],B[i,1]-z0),' '.join('%+.2f:%.3f'%(q,top(X,z0+q,.05)-h(M,3)[1]) for q in zs))
    F=json.load(open(RD+'rdl.json'));print({k:type(v).__name__ for k,v in F.items()});B=np.array(F['bar'])
    for i in range(0,120,8):
        M=mats(K,F['frames'],i/120);X=cloud(M,.24);d=np.hypot(X[:,1]-B[i,0],X[:,2]-B[i,1]);print(i,'bar',B[i],'gap to skin %.1f mm'%((d.min()-.014)*1e3),'inside' if (lambda q:len(q) and q[:,2].max()>B[i,1])(X[np.abs(X[:,1]-B[i,0])<.012]) else '')
