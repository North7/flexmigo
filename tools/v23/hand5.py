# the anatomical hand (bones, muscles, the see-through shell) as finger chains: joints from the finger bones themselves, each point tied to the chain it lies along.
# same shape of data as hand3.build, so the same solver closes it
import sys,json,numpy as np;sys.path[:0]=['v13','v11','v23']
from lib import rd,RD,mo
import hand3
K=json.load(open(RD+'walk.json'));NM=[n[0] if n else '' for n in K['names']];C0=np.array(K['c0']).reshape(-1,3);BI={b:i for i,b in enumerate(K['bones'])}
_bin=open(RD+'body.bin','rb').read()
LAY=[]
for L in K['layers']:
    p=rd(_bin,L,'p').copy().view('<i2').reshape(-1,4);LAY.append(dict(V=p[:,:3]*1e-4,k=p[:,3].astype(int),n=L['count']))
import re
_s=open(RD+'app.js').read();_m=re.search(r'const shellGeo=\(\)=>\{const L=(\{.*?\}),bin',_s);SL=json.loads(_m.group(1));_sb=open(RD+'shell.bin','rb').read()
SHV=rd(_sb,SL,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4
ALLV=np.concatenate([l['V'] for l in LAY]+[SHV]);ALLK=np.concatenate([l['k'] for l in LAY]+[np.full(len(SHV),-1)]);OFF=np.cumsum([0]+[l['n'] for l in LAY]+[len(SHV)])
FN=['thumb','index finger','middle finger','ring finger','little finger'];MC=['first','second','third','fourth','fifth']
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ends(P,ref):
    # the two ends of a long bone: mean of the points in the outer tenth along its longest direction; the end nearer ref first
    c=P.mean(0);u=np.linalg.svd(P-c,full_matrices=False)[2][0];t=(P-c)@u;a=P[t<np.quantile(t,.10)].mean(0);b=P[t>np.quantile(t,.90)].mean(0)
    return (a,b) if np.linalg.norm(a-ref)<np.linalg.norm(b-ref) else (b,a)
def build(side,report=False):
    S='left' if side==0 else 'right';SG=1-2*side;wrist=C0[BI['handL' if side==0 else 'handR']];sk=hand3.build(side);out=[]
    idn=lambda name:NM.index(name)
    for d in range(5):
        names=[f'{MC[d].capitalize()} metacarpal bone'.replace(MC[d].capitalize(),('Left' if side==0 else 'Right')+' '+MC[d]),f'Proximal phalanx of {S} {FN[d]}']+([f'Middle phalanx of {S} {FN[d]}'] if d else [])+[f'Distal phalanx of {S} {FN[d]}']
        ids=[idn(n) for n in names];E=[];ref=wrist
        for i in ids:E.append(ends(ALLV[ALLK==i],ref));ref=E[-1][1]
        if d==0:p=[E[0][0],(E[0][1]+E[1][0])/2,(E[1][1]+E[2][0])/2,E[2][1]];bones=[ids[0],ids[1],ids[2]]
        else:p=[(E[0][1]+E[1][0])/2,(E[1][1]+E[2][0])/2,(E[2][1]+E[3][0])/2,E[3][1]];bones=[ids[1],ids[2],ids[3]]
        low,high,rest=sk[d]['low'],sk[d]['high'],(0,0,0)
        if d:
            # how far each joint is bent in the resting model, so "straight" and the joint limits can be told for this hand
            def ang(u,v,ax):u=u-ax*(u@ax);v=v-ax*(v@ax);return float(np.degrees(np.arctan2(np.cross(u,v)@ax,u@v)))
            bx,cx=sk[d]['b'],sk[d]['c'];rest=(ang(E[0][1]-E[0][0],p[1]-p[0],bx),ang(p[1]-p[0],p[2]-p[1],cx),ang(p[2]-p[1],p[3]-p[2],cx))
            low=np.array([-20,-rest[0]-25,-rest[1]-3,-rest[2]-12]);high=np.array([20,92-rest[0],108-rest[1],80-rest[2]])
        out.append(dict(p=p,bones=bones,mc=ids[0],a=sk[d]['a'],b=sk[d]['b'],c=sk[d]['c'],low=low,high=high,rest=rest,f=d+1,palm=sk[d]['palm']))
    # every point of this hand: which chain, how far along
    hv=np.where((ALLV[:,0]*SG>.19)&(ALLV[:,1]<.93)&(ALLV[:,1]>.70))[0];P=ALLV[hv];k=ALLK[hv];n=len(hv)
    best=np.full(n,9.);dig=np.zeros(n,int);W=np.zeros((n,3))
    for d,D_ in enumerate(out):
        q=np.array(D_['p']);dist=np.full(n,9.);u=np.zeros(n);seg=np.zeros(n,int)
        for i in range(3):
            e=q[i+1]-q[i];L=np.linalg.norm(e);t=(P-q[i])@e/(L*L);tc=np.clip(t,-.6 if i==0 else 0,1.25 if i==2 else 1);dd=np.linalg.norm(P-q[i]-tc[:,None]*e,axis=1)
            m=dd<dist;dist=np.where(m,dd,dist);u=np.where(m,tc*L,u);seg=np.where(m,i,seg)
        Ls=[np.linalg.norm(q[i+1]-q[i]) for i in range(3)];h=.006
        # share of each bone from the place along the chain: a soft step at every joint
        s1=sm(-h*1.6,h*1.2,np.where(seg==0,u,9.));s2=np.where(seg==0,sm(Ls[0]-h,Ls[0]+h,u),np.where(seg>=1,sm(-h,h,np.where(seg==1,u,9.)),0));s3=np.where(seg==1,sm(Ls[1]-h,Ls[1]+h,u),np.where(seg==2,sm(-h,h,u),0))
        w=np.stack([s1-s2,s2-s3,s3],1);w=np.clip(w,0,1)
        reach=.024 if d else .030
        m=(dist<best)&(dist<reach);best=np.where(m,dist,best);dig=np.where(m,d+1,dig);W=np.where(m[:,None],w,W)
    # the bones themselves never bend: all of one bone goes with its own link
    for d,D_ in enumerate(out):
        for i,b in enumerate(D_['bones']):
            m=k==b;dig[m]=d+1;W[m]=np.eye(3)[i]
        if d:W[k==D_['mc']]=0
    for D_ in out:
        for b in [x['mc'] for x in out[1:]]:pass
    keep=(dig>0)&(W.sum(1)>.004)
    for d,D_ in enumerate(out):
        m=keep&(dig==d+1);vi=hv[m];w=W[m];part=w.argmax(1);t=np.zeros(m.sum());q=D_['p']
        for i in range(3):
            e=q[i+1]-q[i];ti=(ALLV[vi]-q[i])@e/(e@e);t=np.where(part==i,ti,t)
        pad=np.where(part==2,(t>.40)&(t<.80),np.where(part==1,(t>.35)&(t<.70),(t>.45)&(t<.80)))
        D_.update(vi=vi,S=ALLV[vi],w=w,part=part,pad=pad)
    if report:
        for a,b in zip(out,sk):print(side,a['f'],'bent at rest',np.round(a['rest'],0),'points',len(a['vi']),'bones mm',[round(float(np.linalg.norm(a['p'][i+1]-a['p'][i])*1e3)) for i in range(3)],'skin bones',[round(float(np.linalg.norm(b['p'][i+1]-b['p'][i])*1e3)) for i in range(3)],'knuckle',np.round(a['p'][0],3),'skin',np.round(b['p'][0],3))
    return out
if __name__=='__main__':
    print('layers',[l['n'] for l in LAY],'shell',len(SHV));[build(s,True) for s in(0,1)]
