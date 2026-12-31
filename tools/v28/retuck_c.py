# 2026-12-31, after v28/swap.py: same as v15/tuck.py, reading the new body and writing under v28/
# outer sheets always win over the sheet beneath: where an outer muscle lies over an inner one on the standing body, the inner one steps back in depth. → v15/tuck.npz
import sys;sys.path[:0]=['v13'];from lib import *
K,buf,P,ID,J,W,N,T,cn=load();nm=[x[0].lower() if x else '' for x in K['names']];h=np.load('v28/tuck0.npz')['h'].copy();h0=h.copy();ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def m(p,s):return np.array([bool(re.search(p,x)) and (s in x or not re.search('left|right',x)) for x in nm]+[False]*60)[ID]
TZ='trapezius';LD='latissimus';FA='posterior layer of thoracolumbar';EO='external oblique';IO='internal oblique';TA='transversus abdominis'
# an outer sheet that the inner one had wrongly pushed through was itself marked as covered: undo that first, on its outward side
for o,i,cov in((LD,FA,TZ),(EO,IO,'latissimus|pectoralis major'),(TZ,LD,'nothing'),(TZ,'rhomboid|scapula','nothing')):
    for s in('left','right'):
        if not m(i,s).any():continue   # the fascia piece is gone: the flat tendon is part of the latissimus now
        a=np.where(m(o,s))[0];r=P[a]*[1,0,1]-[0,0,-.01];r/=np.linalg.norm(r,axis=1)[:,None];d,_=cKDTree(P[m(i,s)]).query(P[a]);C=m(cov,s);c=cKDTree(P[C]).query(P[a])[0] if C.any() else np.full(len(a),9.);k=a[((N[a]*r).sum(1)>.15)&(d<.03)&(c>.014)&(h[a]>.05)];print('uncovered',o,s,len(k));h[k]=0
for s in('left','right'):
    for o,i,v in((TZ,LD,.42),(TZ,FA,.62),(TZ,'rhomboid|supraspinatus|levator scap',.40),(LD,FA,.55),(LD,'teres major|serratus anterior',.45),(LD,'serratus posterior|iliocostalis|longissimus|spinalis|multifid|quadratus lumb|\\brib$|intercostal|vertebra|sacrum',.85),(LD,IO+'|'+EO,.35),(LD,TA,.7),(FA,'iliocostalis|longissimus|spinalis|multifid|serratus posterior',.85),(EO,IO,.40),(EO,TA,.75),(EO,'rectus abdominis',.25),(EO,'\\brib$|costal cart|intercostal|iliacus|psoas',.85),('gluteus maximus','gluteus medius',.25),('gluteus maximus','gluteus minimus|piriformis|gemell|obturator|quadratus fem',.6),('gluteus medius','gluteus minimus|piriformis',.5),('pectoralis major','pectoralis minor',.45),('pectoralis major','\\brib$|costal cart|intercostal|subclav',.85)):
        A=m(o,s);B=np.where(m(i,s))[0]
        if not A.any() or not len(B):print('none',o,i);continue
        t=T[A[T].all(1)];w3=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]]);Q=np.concatenate([np.einsum('k,tkj->tj',w,P[t]) for w in w3]);NQ=np.concatenate([np.einsum('k,tkj->tj',w,N[t]) for w in w3]);NQ/=np.linalg.norm(NQ,axis=1)[:,None]+1e-9
        d,q=cKDTree(Q).query(P[B],distance_upper_bound=.045);ok=np.isfinite(d);k=B[ok];q=q[ok];D=P[k]-Q[q];n=NQ[q];al=(D*n).sum(1);la=np.sqrt(np.maximum((D**2).sum(1)-al**2,0))
        w=(1-ss(.006,.012,la))*(al<.012)*(al>-.035);h[k]=np.maximum(h[k],v*w)
h[m(FA,'left')|m(FA,'right')]=np.maximum(h[m(FA,'left')|m(FA,'right')],.62)
np.savez('v28/tuck.npz',h=h);print('changed',(h>h0+.02).sum(),'of',len(h))
