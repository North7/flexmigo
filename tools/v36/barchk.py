# barchk.py <tag> : shirt, skin and hand against the bar, on what is shown (after the fine skin and the lift)
import sys,numpy as np;P='../ppf';O=P+'/dl/root/out/';g=sys.argv[1];K=np.load(O+'bsquat_drive.npz')['fr'];R=np.fromfile('v19/sim/bsquat.rod','<f4').reshape(-1,2);S=np.load(O+g+'_skin.npy').astype(float);C=np.load(O+g+'L_shirt.npy').astype(float);H=np.load(O+g+'_shorts.npy').astype(float)
d=lambda p,f,l,h:(lambda q:np.hypot(q[:,1]-R[f,0],q[:,2]-R[f,1])*1e3-14)(p[(abs(p[:,0])<h)&(abs(p[:,0])>=l)])
for j in range(8,len(S)):
    f=K[min(2*j-1,len(K)-1)];c,b,h=d(C[j],f,0,.3),d(S[j],f,0,.3),d(S[j],f,.3,.55);print('frame',f,'shirt in bar %d (%.1f mm) skin in bar %d (%.1f) hand in bar %d (%.1f), hand touching %d'%((c<0).sum(),c.min(),(b<0).sum(),b.min(),(h<0).sum(),h.min(),(h<1.5).sum()))
