import sys,numpy as np;mvs=sys.argv[1:];sys.argv=['x'];sys.path[:0]=['v13','v11']
from lib import rd,RD,skinL;from kp import posed
b=open(RD+'skin.bin','rb').read();L=skinL();P=rd(b,L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J=rd(b,L,'j').astype(int);W=rd(b,L,'w')/255.;W/=W.sum(1,keepdims=True)
z=np.load('v11/body.npz');SV,SJ,SW=z['V'],z['J'].astype(int),z['W'];n=len(SV)
from scipy.spatial import cKDTree
print('same order at rest mm',np.quantile(np.linalg.norm(P[:n]-SV,axis=1)*1e3,[.5,.99,1]).round(2))
d,i=cKDTree(SV).query(P);print('page points on body mm',np.quantile(d*1e3,[.5,.99,1]).round(1))
for m in mvs:
    a=np.load('v19/sim/%s.xs.npz'%m);M=a['M'][len(a['M'])//2];A=posed(M,P,J,W);B=posed(M,SV,SJ,SW);e=np.linalg.norm(A[:n]-B,axis=1)*1e3;w=np.argsort(-e)[:5];print(m,'posed diff mm 50/99/max',np.quantile(e,[.5,.99,1]).round(1),'>3mm',int((e>3).sum()),'worst at',SV[w[0]].round(2))
