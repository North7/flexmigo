# every movement with a bar, man and woman, measured from the page's own files: bar against bare skin (hands left out), arm joints over the whole round, sideways drift of the bar. barreview.py [move ...] ; run in work/
import sys,json,os,numpy as np;sys.path[:0]=['../ppf/t','v25'];import fem_pose as FP;from armang import angles;from scipy.spatial.transform import Rotation as Ro
wk=FP.wk;g=np.load('../web/pageskin_m.npz');p,J,W=g['p'],g['J'],g['W']/255.;W/=W.sum(1,keepdims=True);ph=np.load('../web/pageskin_f.npz')['p'];BN=json.load(open(wk+'walk.json'))['bones'];hand=(W*np.isin(J,[11,20])).sum(1)>.05
def lbs(R,P,X,C):
    B=np.concatenate([R,(P-np.einsum('bij,bj->bi',R,C))[:,:,None]],2);return np.einsum('vk,vkij,vj->vi',W,B[J],np.c_[X,np.ones(len(X))])
MV=sys.argv[1:] or 'bsquat frontsquat goodmorning ohp deadlift sumo rdl uprow bentrow thrust bench incline cgbench skull bbcurl'.split()
LIM=dict(turn=(-122,60),elbow=(-3,150),wrist_bend=(-60,95),wrist_side=(-35,30),wrist_twist=(-14,14))
for m in MV:
    if not os.path.exists(wk+m+'.json'):print(m,'missing');continue
    d=json.load(open(wk+m+'.json'));F=np.array(d['frames']);bar=np.array(d['bar'],float) if d.get('bar') is not None else None
    if F.shape[0]<25 or bar is None or bar.ndim!=2:print(m,'frames',F.shape,'bar',None if bar is None else bar.shape);continue
    n=F.shape[1];ks=range(0,n,n//24);A=[angles(F,k) for k in ks];bad=[]
    for q,(lo,hi) in LIM.items():
        v=np.array([a[q] for a in A])
        if v.min()<lo or v.max()>hi:bad.append('%s %.0f~%.0f'%(q,v.min(),v.max()))
    l=FP.fj['lift'].get(m);up=FP.fj['lift'].get(m+'Up',0) or 0;res={}
    for who in('him','her'):
        o=[];wh=[]
        for k in ks:
            R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy();b=bar[int(k*len(bar)/n)].copy()
            if who=='her':
                e=0. if not l else np.interp(k/n*len(l),np.arange(len(l)+1),list(l)+[l[0]])*1e-3
                R,P,db=FP.her(R,P,e,up,1.,(FP.fj.get('grip')or{}).get(m,0),m in FP.FLOOR);b+=db[1:];Y=lbs(R,P,ph,FP.C1)
            else:Y=lbs(R,P,p,FP.C0)
            s=~hand;r=np.hypot(Y[s,1]-b[0],Y[s,2]-b[1])-.014;i=r.argmin();o.append(r[i]*1e3);wh.append(BN[J[s][i][W[s][i].argmax()]])
        o=np.array(o);i=o.argmin();res[who]='%.0f mm at %.2f (%s), inside in %d of %d'%(o[i],list(ks)[i]/n,wh[i],(o<-1).sum(),len(o))
    print('%-11s elbow %3.0f~%3.0f | out of range: %s | bar drift %3.0f mm\n            him %s\n            her %s'%(m,min(a['elbow'] for a in A),max(a['elbow'] for a in A),', '.join(bad) or '-',np.ptp(bar[:,1])*1e3,res['him'],res['her']),flush=True)
