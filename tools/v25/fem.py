# the woman's body as the page takes it: python v25/fem.py <walker> <name of a v24 body, e.g. fem2>   (after v24/body2.py)   -> walker/fem.bin, fem.json
# She is first made as tall as the man (so benches, bars, handles and camera stay where they are), then described against him:
#   every bone gets one scale (hers over his, fitted on the skin that hangs on that bone) and its joint centre; what is left over (chest, hips, waist) is a small shift per point, which the page works out itself from fem.bin.
import sys,json,numpy as np;sys.path[:0]=['.','v13','v11']
from lib import rd,RD
RDW=sys.argv[1].rstrip('/')+'/';NAME=sys.argv[2]
K=json.load(open(RD+'walk.json'));BN=K['bones'];C0=np.array(K['c0']).reshape(-1,3)
_b=open(RD+'skin.bin','rb').read();_L={"count":66125,"p":[0,290849,8],"j":[501424,43712,4],"w":[545136,92619,4]}
V=rd(_b,_L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J=rd(_b,_L,'j').astype(int);Wt=rd(_b,_L,'w')/255.;Wt/=Wt.sum(1,keepdims=True)
meta=json.load(open(RD+'_var_%s.json'%NAME));raw=np.frombuffer(open(RD+'_var_%s.bin'%NAME,'rb').read(),'<i2').reshape(-1,3)*1e-4
up=float(V[:,1].max()/raw[:meta['n'][0],1].max());F=raw*up;C1=np.array(meta['c1'])*up;Vf=F[:len(V)]
print('his skin reaches %.3f m, hers %.3f m: she is drawn %.4f times larger'%(V[:,1].max(),raw[:meta['n'][0],1].max(),up))
NB=len(BN);Wb=np.zeros((len(V),NB));np.add.at(Wb,(np.repeat(np.arange(len(V)),4),J.ravel()),Wt.ravel())
s=np.ones(NB);ok=np.zeros(NB,bool)
for b in range(NB):
    m=Wb[:,b]>.5
    if m.sum()<200:continue
    a=V[m]-C0[b];f=Vf[m]-C1[b];w=Wb[m,b];s[b]=(w*(a*f).sum(1)).sum()/(w*(a*a).sum(1)).sum();ok[b]=True
PAR=dict(patL='thighL',patR='thighR',clavL='thorax',clavR='thorax',scapL='thorax',scapR='thorax',toeL='footL',toeR='footR',radL='ulnaL',radR='ulnaR')
for b,n in enumerate(BN):
    if not ok[b]:s[b]=s[BN.index(PAR[n])] if n in PAR else 1.
for a,b in(('thighL','thighR'),('shankL','shankR'),('footL','footR'),('toeL','toeR'),('humL','humR'),('ulnaL','ulnaR'),('radL','radR'),('handL','handR'),('patL','patR'),('clavL','clavR'),('scapL','scapR')):
    i,j=BN.index(a),BN.index(b);s[i]=s[j]=(s[i]+s[j])/2
# A bone's scale only matters where skin hangs on two bones at once, and for what is built on his resting shape (finger joints, kneecap): there the two bones' pictures of a point must agree at the joint between them.
# So a bone that carries a next joint takes the ratio of that bone's length, hers over his; the hand, head and toes, which carry none, keep the scale fitted on their skin. Everything else about her shape is in the shift per point.
sfit=s.copy();TREE=dict(thorax='pelvis',head='thorax',thighL='pelvis',shankL='thighL',footL='shankL',toeL='footL',clavL='thorax',scapL='clavL',humL='scapL',ulnaL='humL',radL='ulnaL',handL='radL')
TREE.update({k[:-1]+'R':(v[:-1]+'R' if v[-1]=='L' else v) for k,v in TREE.items() if k[-1]=='L'})
for b,n in enumerate(BN):
    ch=[BN.index(c) for c,q in TREE.items() if q==n and np.linalg.norm(C0[BN.index(c)]-C0[b])>.02]
    if ch:s[b]=np.mean([np.linalg.norm(C1[c]-C1[b])/np.linalg.norm(C0[c]-C0[b]) for c in ch])
for S in'LR':
    s[BN.index('pat'+S)]=s[BN.index('thigh'+S)];s[BN.index('toe'+S)]=s[BN.index('foot'+S)]
    i,j=BN.index('ulna'+S),BN.index('rad'+S);s[i]=s[j]=np.linalg.norm(C1[BN.index('hand'+S)]-C1[i])/np.linalg.norm(C0[BN.index('hand'+S)]-C0[i])
for b,n in enumerate(BN):
    par=TREE.get(n)
    if par:q=BN.index(par);print('   joint %-7s: her %s bone would put it %4.1f mm from where it is'%(n,par,np.linalg.norm(C1[q]+s[q]*(C0[b]-C0[q])-C1[b])*1e3))
print('scale fitted on the skin, for comparison:',{n:round(float(x),3) for n,x in zip(BN,sfit)})
sb=Wb@s;tb=Wb@(C1-s[:,None]*C0);r=(Vf-tb)/sb[:,None]-V;d=np.linalg.norm(r,axis=1)*1e3
print('scale per bone:',{n:round(float(x),3) for n,x in zip(BN,s)})
print('left over per skin point, mm: mean %.1f, 90%% under %.1f, 99%% under %.1f, most %.1f'%(d.mean(),np.quantile(d,.9),np.quantile(d,.99),d.max()))
dom=Wb.argmax(1)
# Seams in her shape: the body was re-spaced piece by piece (v24/body1.py), and where two pieces meet the shift per point can change by a centimetre between neighbours (found above the knee: on tight leggings it showed as a step).
# Where the shift is that rough it is replaced by its average over the skin around it (by distance, 12 mm), on the same side of the body; hands and feet are left alone.
import os
if os.environ.get('SEAM'):   # tried against a step above the knee that turned out to be the page's doing (see app25.py); it moved skin off the muscles under it, so it stays off
    from scipy.spatial import cKDTree
    side=np.sign(V[:,0])*(abs(V[:,0])>.012);key=V+np.c_[side*3.,np.zeros(len(V)),np.zeros(len(V))];tr=cKDTree(key);nb=tr.query_ball_point(key,.03)
    rough=np.zeros(len(V));rs=r.copy();SG=.012
    for i,L in enumerate(nb):
        L=np.array(L);L=L[(Wb[L]*Wb[i]).sum(1)>.5];dd=np.linalg.norm(V[L]-V[i],axis=1);m=dd>1e-6;nb[i]=L   # only skin that hangs on the same bones: not the other side of a fold
        if m.any():rough[i]=(np.linalg.norm(r[L[m]]-r[i],axis=1)/np.maximum(dd[m],.006)).max()
        w=np.exp(-dd*dd/(2*SG*SG))
        if len(L):rs[i]=(w[:,None]*r[L]).sum(0)/w.sum()
    soft=np.array([rough[L].max() if len(L) else 0. for L in nb]);k=np.clip((soft-.45)/.25,0,1);k=k*k*(3-2*k)
    leg=np.isin(dom,[BN.index(n) for n in BN if n[:-1] in('thigh','pat','shank')]);k[~leg]=0
    print('seams: the shift changes by more than 45%% of the distance at %d skin points; by bone:'%(rough>.45).sum(),{BN[b]:int((rough[dom==b]>.45).sum()) for b in range(NB) if (rough[dom==b]>.45).sum()>20})
    r2=r+k[:,None]*(rs-r);Vf2=(V+r2)*sb[:,None]+tb;mv=np.linalg.norm(Vf2-Vf,axis=1);print('   smoothed on the legs only: %d points, moved by mean %.1f mm, most %.1f mm; heights (his resting body) %.2f to %.2f m'%((k>0).sum(),mv[k>0].mean()*1e3,mv.max()*1e3,V[k>0,1].min(),V[k>0,1].max()))
    F=F.copy();F[:len(V)]=Vf2
print('  by bone (mean / most):',{BN[b]:'%.0f/%.0f'%(d[dom==b].mean(),d[dom==b].max()) for b in range(NB) if (dom==b).sum()>50})
open(RDW+'fem.bin','wb').write(np.round(F*1e4).astype('<i2').tobytes())
json.dump(dict(n=meta['n'],c1=np.round(C1,5).tolist(),s=np.round(s,4).tolist(),up=round(up,5)),open(RDW+'fem.json','w'),separators=(',',':'));print('wrote fem.bin',len(F)*6,'bytes')
