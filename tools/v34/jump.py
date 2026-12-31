# how much keep() moves a point just above and just below the height where it changes joint (1.262)
import sys,numpy as np;sys.path[:0]=['v11','v13'];from kp import posed
from lib import rd,RD,skinL
b=open(RD+'skin.bin','rb').read();L=skinL();P=rd(b,L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J=rd(b,L,'j').astype(int);W=rd(b,L,'w')/255.;W/=W.sum(1,keepdims=True);s=P[:,0]>0
hw=(W*(J==8)).sum(1);arm=(W*np.isin(J,[8,9,10])).sum(1)>.3
for m in('ohp','chair','latraise','bench'):
    try:M=np.load('v19/sim/%s.xs.npz'%m)['M']
    except Exception:continue
    M=M[len(M)//2];d=np.linalg.norm(posed(M,P,J,W,True)-posed(M,P,J,W,False),axis=1)*1e3;print(m)
    for lo in np.arange(1.22,1.33,.01):
        u=s&arm&(P[:,1]>=lo)&(P[:,1]<lo+.01);print('  %.2f n %d upper-arm share min %.2f keep moves mm mean %.1f max %.1f'%(lo,u.sum(),hw[u].min(),d[u].mean(),d[u].max()))
