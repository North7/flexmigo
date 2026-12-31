# warrior2: the feet are already apart, so arms hanging straight down go into the thighs. They start opened to 50 deg and rise from there; the whole arm turns about the shoulder, nothing else changes
import json,sys;import numpy as np;from scipy.spatial.transform import Rotation as Ro;from twist import WK,C0,tw
d=json.load(open(WK+'warrior2.json'));F=np.array(d['frames'],float);G=F.copy();nf=F.shape[1];LO=50.
for s in(0,1):
    h=8 if s==0 else 17;t,e=tw(F,s);k=int(e.argmax());T=Ro.from_quat(F[1,:,:4]);S=F[h,:,4:];v=F[h+1,:,4:]-S;v/=np.linalg.norm(v,axis=1)[:,None];top=T.inv().apply(v)[k];dn=np.array([0,-1.,0]);perp=top-dn*(top@dn);perp/=np.linalg.norm(perp)
    E=np.radians(LO+(e.max()-LO)*np.clip((e-e.min())/(e.max()-e.min()),0,1));loc=dn*np.cos(E)[:,None]+perp*np.sin(E)[:,None];n=T.apply(loc);ax=np.cross(v,n);sn=np.linalg.norm(ax,axis=1);an=np.arctan2(sn,(v*n).sum(1));R=Ro.from_rotvec(ax/np.maximum(sn,1e-9)[:,None]*an[:,None])
    for b in range(h,h+4):
        q=(R*Ro.from_quat(F[b,:,:4])).as_quat();sg=np.sign((q*F[b,:,:4]).sum(1));G[b,:,:4]=q*sg[:,None];G[b,:,4:]=S+R.apply(F[b,:,4:]-S)
    for b in range(h,h+4):
        for i in range(1,nf):
            if G[b,i,:4]@G[b,i-1,:4]<0:G[b,i,:4]*=-1
    t2,e2=tw(G,s);kk=np.arange(0,nf,10);print('LR'[s],'elev',e2[kk].round().astype(int).tolist(),'twist',t2[kk].round().astype(int).tolist(),'top moved mm %.1f'%(np.linalg.norm(G[h+3,k,4:]-F[h+3,k,4:])*1e3))
json.dump({'frames':[[[round(float(v),5) for v in f] for f in b] for b in G]},open('mov/warrior2.json','w'),separators=(',',':'))
