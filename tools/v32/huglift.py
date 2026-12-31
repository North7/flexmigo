# how far her folded arms must come off the chest so they lie on it (her bust in its bra shape, a little pressed).  python v32/huglift.py [write]
import sys;sys.path[:0]=['v32','v31'];from hug import *
p=WK+'fem.json';jj=json.load(open(p));fb=np.fromfile(WK+'fem.bin','<i2').reshape(-1,3);nb=jj['bust']
XB=XF.copy();raw=np.fromfile(WK+'fem.bin','<i2');k=raw[-5*nb:].reshape(-1,5) if raw.size%3 or True else None;i=k[:,0].astype(int)*32768+k[:,1];i=i-fo[0] if i.max()>=len(XF) else i;XB[i]+=k[:,2:]*1e-4;print('bust points',nb,'largest mm',np.abs(k[:,2:]).max()*.1)
for m in('crunch','situp','backext'):
    F=np.array(json.load(open(WK+m+'.json'))['frames']);res={}
    for e in range(0,64,6):
        for up in(0,.6,1.5):
            R,P=full(F,60 if m!='backext' else 0);H=her(R,P);R2,H2=lift(R,H,e*1e-3,up);q=skinp(R2,H2,XB,C1,al);q=(q-H2[1])@R2[1]+C1[1]
            tr=surf(q,FM);h,f=under(q,AR['R'][0],tr)*1e3,under(q,AR['R'][1],tr)*1e3;t2=surf(q,FM,q[AR['R'][0]|AR['R'][1]]);hl,fl=under(q,AR['L'][0],t2)*1e3,under(q,AR['L'][1],t2)*1e3
            res[e,up]=[np.percentile(v,3) for v in(h,f,hl,fl)]+[np.median(v) for v in(h,f,hl,fl)]
    for kk,v in sorted(res.items(),key=lambda t:t[0]):
        print(m,kk,'3%% of points (R hand, R forearm, L hand, L forearm): %s | middle %s'%(np.round(v[:4]).astype(int).tolist(),np.round(v[4:]).astype(int).tolist())) if m!='situp' else None
