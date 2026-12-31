# hip and thigh skin that comes through the shorts in some frames (the tree: the lifted thigh, turned out and folded, bulges through its own shorts at the hip): not drawn, the cloth is right there underneath.
# Same test as v22/hidpoke.py, for the shorts instead of the shirt. python v26/hidpoke2.py <move> [lowest rest height .80] [how far out, m .003] [R or L: that leg only]   after hid.sh ; then put.py
import sys,json,numpy as np;m=sys.argv[1];AV=sys.argv[:];sys.argv=sys.argv[:1];sys.path[:0]=['v19']
import poke
from scipy.spatial import cKDTree
SV,SJ,SW,SF,saw=poke.SV,poke.SJ,poke.SW,poke.SF,poke.saw;a=np.load('v19/sim/%s.xs.npz'%m);X=a['X'].astype(float);Ms=a['M'];n0=poke.n0
Y0=float(AV[2]) if len(AV)>2 else .80;TH=float(AV[3]) if len(AV)>3 else .003;SD=AV[4] if len(AV)>4 else '';side=(SV[:,0]<-.02) if SD=='R' else (SV[:,0]>.02) if SD=='L' else np.ones(len(SV),bool);zone=np.where((SV[:,1]>Y0)&(SV[:,1]<1.02)&side)[0];cnt=np.zeros(len(SV),int);dp=np.zeros(len(SV))
for k in range(len(X)):
    y=poke.posed(Ms[k],SV,SJ,SW);sn=poke.nrm(y,SF,len(y));x=X[k][:n0];d,j=cKDTree(x).query(y[zone],k=1,distance_upper_bound=.03);ok=np.isfinite(d);j=np.minimum(j,len(x)-1);g=((y[zone]-x[j])*sn[zone]).sum(1);p=ok&(g>TH);cnt[zone[p]]+=1;dp[zone[p]]=np.maximum(dp[zone[p]],g[p])
sel=cnt>0
for _ in range(1):
    f=sel[SF].any(1);sel=sel.copy();sel[SF[f].ravel()]=True
sel&=(SV[:,1]>Y0-.01)&(SV[:,1]<1.04)&side
s=json.load(open('v19/mov/%s.cloth.json'%m));b=bytearray(open('v19/mov/%s.bin'%m,'rb').read());a_,l_=s['hid'];h=np.unpackbits(np.frombuffer(bytes(b[a_:a_+l_]),'u1')).astype(bool);was=int(h[:len(SV)][sel].sum());h[:len(SV)][sel]=True;b[a_:a_+l_]=np.packbits(h).tobytes();open('v19/mov/%s.bin'%m,'wb').write(b)
print(m,'skin through the shorts',int((cnt>0).sum()),'deepest mm %.0f'%(dp.max()*1e3),'hidden',int(sel.sum()),'already',was,'rest y of them %.2f..%.2f'%(SV[cnt>0,1].min(),SV[cnt>0,1].max()) if (cnt>0).any() else '')
