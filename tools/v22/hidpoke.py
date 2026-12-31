# skin that stands in front of the shirt in some frames (front of the shoulders with the arms held back): not drawn, the cloth is right there underneath.
# Measured directly: nearest cloth point within 4 cm, cloth lying under the skin along the skin's own normal. python v22/hidpoke.py <move>   after dec.py ; then put.py
import sys,json,numpy as np;m=sys.argv[1];sys.argv=sys.argv[:1];sys.path[:0]=['v19']
import poke
from scipy.spatial import cKDTree
SV,SJ,SW,SF,saw=poke.SV,poke.SJ,poke.SW,poke.SF,poke.saw;a=np.load('v19/sim/%s.xs.npz'%m);X=a['X'].astype(float);Ms=a['M'];n0=poke.n0
zone=np.where((SV[:,1]>1.16)&(SV[:,1]<1.50)&(np.abs(SV[:,0])>.07)&(np.abs(SV[:,0])<.26))[0];cnt=np.zeros(len(SV),int);dp=np.zeros(len(SV))
for k in range(len(X)):
    y=poke.posed(Ms[k],SV,SJ,SW);sn=poke.nrm(y,SF,len(y));x=X[k][n0:];d,j=cKDTree(x).query(y[zone],k=1,distance_upper_bound=.04);ok=np.isfinite(d);j=np.minimum(j,len(x)-1);g=((y[zone]-x[j])*sn[zone]).sum(1);p=ok&(g>.0012);cnt[zone[p]]+=1;dp[zone[p]]=np.maximum(dp[zone[p]],g[p])
sel=cnt>0
for _ in range(2):
    f=sel[SF].any(1);sel=sel.copy();sel[SF[f].ravel()]=True
sel&=(SV[:,1]>1.14)&(SV[:,1]<1.52)&(saw<.999)|(cnt>0)
s=json.load(open('v19/mov/%s.cloth.json'%m));b=bytearray(open('v19/mov/%s.bin'%m,'rb').read());a_,l_=s['hid'];h=np.unpackbits(np.frombuffer(bytes(b[a_:a_+l_]),'u1')).astype(bool);was=int(h[:len(SV)][sel].sum());h[:len(SV)][sel]=True;b[a_:a_+l_]=np.packbits(h).tobytes();open('v19/mov/%s.bin'%m,'wb').write(b)
print(m,'skin in front of the shirt',int((cnt>0).sum()),'deepest mm %.0f'%(dp.max()*1e3),'hidden',int(sel.sum()),'already',was)
