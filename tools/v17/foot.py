import sys;sys.path[:0]=['v13'];from lib import *
K,buf,P,ID,J,W,N,T,cn=load();z=np.load('v11/body.npz');s=np.load('v17/shell.npz')
for n,V in(('bones+muscle',P),('skin',z['V']),('shell',s['V'])):
    q=V[(V[:,1]<.045)&(V[:,0]>0)];zz=q[:,2];h=q[zz<zz.min()+.05];b=q[(zz>zz.min()+.155)&(zz<zz.min()+.195)];hc=(h[:,0].min()+h[:,0].max())/2;bc=(b[:,0].min()+b[:,0].max())/2;hz=h[:,2].mean();bz=b[:,2].mean()
    print(n,'heel x %.3f ball x %.3f z %.3f..%.3f  toe-out deg %.1f  width ball %.3f'%(hc,bc,zz.min(),zz.max(),np.degrees(np.arctan2(bc-hc,bz-hz)),np.ptp(b[:,0])))
F=frames('walk')
for t in(.1,.2,.3):
    M=mats(K,F,t);print(t,np.degrees(np.arctan2(M[5][0,2],M[5][2,2])),(M[5][:,:3]@np.array([.09,.0,.02])+M[5][:,3]).round(3))
