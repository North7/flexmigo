# front squat: where could the bar lie? clearance of a 28 mm bar to the neck/head and to the shoulders and chest, for bar places around the present one (chest frame, mm). rack.py ; run in work/
import sys,json,os,numpy as np;sys.path[:0]=['../ppf/t'];import fem_pose as FP;from scipy.spatial.transform import Rotation as Ro
g=np.load('../web/pageskin_m.npz');p,J,W=g['p'],g['J'],g['W']/255.;W/=W.sum(1,keepdims=True);ph=np.load('../web/pageskin_f.npz')['p'];BN=json.load(open(FP.wk+'walk.json'))['bones']
w=lambda *n:(W*np.isin(J,[BN.index(q) for q in n])).sum(1);arm=w('ulnaL','radL','handL','ulnaR','radR','handR')>.05;neck=w('head')>.25
d=json.load(open(FP.wk+'frontsquat.json'));F=np.array(d['frames']);bar=np.array(d['bar'])
for who in('him','her'):
    k=0;R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy();b=np.r_[0,bar[k]];C,X=FP.C0,p
    if who=='her':R,P,db=FP.her(R,P,(FP.fj['lift'].get('frontsquat') or [0])[0]*1e-3,FP.fj['lift'].get('frontsquatUp',0));b=b+db;C,X=FP.C1,ph
    B=np.concatenate([R,(P-np.einsum('bij,bj->bi',R,C))[:,:,None]],2);Y=np.einsum('vk,vkij,vj->vi',W,B[J],np.c_[X,np.ones(len(X))]);T=R[1];L=(Y-b)@T;s=~arm&(abs(L[:,0])<.21)&(np.hypot(L[:,1],L[:,2])<.15);L,nk,x=L[s],neck[s],abs(L[s][:,0])
    print(who,'rows: down (mm), columns: back (mm); each: neck / shoulders(x 9-18 cm) / chest(x<8 cm)');Dz=range(-8,17,4);print('        '+''.join('%16d'%z for z in Dz))
    for dy in range(-8,17,4):
        o=[]
        for dz in Dz:
            r=(np.hypot(L[:,1]+dy*1e-3,L[:,2]+dz*1e-3)-.014)*1e3;q=lambda m:r[m].min() if m.any() else 99;o.append('%5.0f/%3.0f/%3.0f  '%(q(nk),q(~nk&(x>.09)&(x<.18)),q(~nk&(x<.08))))
        print('%5d   '%dy+''.join('%16s'%v for v in o))
