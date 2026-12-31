# how deep the hip-thrust bar sits in muscles and skin, per frame
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
K,buf,P,ID,J,W,N,T,cn=load();j=json.load(open(RD+'thrust.json'));F=j['frames'];B=np.array(j['bar']);b=np.load('v11/body.npz');print({k:b[k].shape for k in b})
for i in range(0,120,10):
    M=mats(K,F,i/120);X=kp.posed(M,P,J,W,False);r=[]
    for V in(X,kp.posed(M,b['V'],b['J'].astype(int),b['W'],False)):
        m=(np.abs(V[:,0])<.19);q=V[m];d=np.hypot(q[:,1]-B[i,0],q[:,2]-B[i,1]);r+=[d.min(),(d<.046).sum()]
    hp=M[0][:,:3]@np.array(K['c0'])[0]+M[0][:,3];hl=M[3][:,:3]@np.array(K['c0'])[3]+M[3][:,3];kn=M[5][:,:3]@np.array(K['c0'])[5]+M[5][:,3];hd=M[11][:,:3]@np.array(K['c0'])[11]+M[11][:,3];th=M[1][:,:3]@np.array(K['c0'])[1]+M[1][:,3]
    print(i,'bar',B[i].round(3),'hip',hl[1:].round(3),'knee',kn[1:].round(3),'chest',th[1:].round(3),'hand',hd.round(3),'min dist muscle %.3f n%d skin %.3f n%d'%tuple(r))
