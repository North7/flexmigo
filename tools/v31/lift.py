# her chest is deeper than his and her arms are shorter: how far the bar (and her hands) must stand off along the chest's outward direction so that it lies ON her, the breast pressed to half its height.
# python v31/lift.py <old fem.bin> <walker>  -> prints per movement, writes "lift" into fem.json (mm per 2nd frame)
import json;from fsq import *
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mx
def shape(e,h):   # spread over the whole way down: the bar stops higher, it does not stop early and wait
    if e.max()<.0015:return e*0
    f=(h.max()-h)/(h.max()-h[e.argmax()]);f=np.clip(f,0,1.05)
    for p in(3,2.5,2,1.6,1.3,1):
        g=e.max()*f**p
        if (g>=e-.003).all():break
    return gf(g,1.,mode='wrap')
sys_=__import__('sys');src=sys_.argv[1];X0=np.frombuffer(open(src,'rb').read(),'<i2').reshape(-1,3)[fo[0]:fo[1]]*1e-4;XC=XF-.86*(XF-X0)
arm=(w_*np.isin(J,[ix(n+s) for s in'LR' for n in('hum','ulna','rad','hand')])).sum(1);TR0=(arm<.3)&(XM[:,1]>.5)&(XM[:,1]<1.6);out={}
from scipy.spatial.transform import Rotation
for m in 'bench cgbench incline ohp bentrow row pulldown uprow bbcurl pushdown sapulldown deadlift sumo rdl thrust frontsquat pallof'.split():
    d=json.load(open(WK+m+'.json'));F=np.array(d['frames']);bar=np.array(d['bar']);nf=len(bar);e=[];hh=[];TR=TR0&(np.abs(XM[:,0])<(.10 if m=='row' else .3))
    for k in range(0,nf,4):
        R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy()
        while len(R)<25:R=np.r_[R,R[1:2]];i=len(P);P=np.r_[P,(P[1]+R[1]@(C0[i]-C0[1]))[None]]
        H=her(R,P);db=np.zeros(3)
        if m in('deadlift','sumo','rdl','bentrow','frontsquat','uprow','bbcurl','pushdown','sapulldown','ohp','pallof'):   # stands on the feet
            H=H+(P[6]-H[6]+P[15]-H[15])/2;
        for h,g in((11,V3(.26,.812,.0805)),(20,V3(-.26,.812,.0805))):db+=.5*(R[h]@((g-C0[h])*(SF[h]-1))+H[h]-P[h])
        b=bar[k]+db[1:];n=R[1][:,2];n=n[1:]/np.linalg.norm(n[1:]);a=np.array([-n[1],n[0]]);hh.append((b-H[1][1:])@n);q=skinp(R,H,XC,C1,TR)[:,1:]-b;t=q@a;h=q@n;s=(np.abs(t)<.0195)&(np.abs(h)<.12);e.append(max(0,float((h[s]+np.sqrt(np.maximum(.0195**2-t[s]**2,0))).max())) if s.any() else 0)
    e=np.array(e);e=np.where(e>.09,0,e);s_=shape(e,np.array(hh));print(m,'needs mm',(e*1e3).round().astype(int)[::3].tolist(),'most %.0f'%(s_.max()*1e3))
    if e.max()>.0015:out[m]=np.interp(np.arange(0,nf,2),np.r_[np.arange(0,nf,4),nf],np.r_[s_,s_[0]]).__mul__(1e3).round().astype(int).tolist()
for m in('bsquat','goodmorning'):out[m]=[-15];out[m+'Up']=-1   # bar on the back: backward and up onto her shirt (v32/backgap.py). folded arms are in fem.json arms (v32/hugher.py)
if 'write' in sys_.argv:
    p=WK+'fem.json';j=json.load(open(p));j['lift']=out;json.dump(j,open(p,'w'),separators=(',',':'));print('written',list(out))
