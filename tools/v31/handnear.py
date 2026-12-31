import sys,json,glob,os,numpy as np;sys.path.insert(0,'v11');from kp import posed;from scipy.spatial import cKDTree
z=np.load('v11/body.npz');SV,SJ,SW=z['V'],z['J'].astype(int),z['W'];hw=(SW*np.isin(SJ,[11,20])).sum(1)>.5;aw=(SW*np.isin(SJ,[8,9,10,11,17,18,19,20])).sum(1)
H=np.where(hw)[0][::6];S=np.where((SV[:,1]>.55)&(((aw<.3)|((SW*np.isin(SJ,[8,17])).sum(1)>.6))))[0][::4]
for l in open('v19/moves.txt'):
    m=l.split()[0];p='v19/sim/track_%s.npz'%m
    if not os.path.exists(p):continue
    M=np.load(p)['M'];lead=int(l.split()[3]);best=9;c=0
    for k in range(lead,len(M),max(1,(len(M)-lead)//8)):
        M_=M[k];y=posed(M_,SV,SJ,SW);d=cKDTree(y[S]).query(y[H])[0];best=min(best,d.min());c=max(c,int((d<.03).sum()))
    if best<.03:print(m,'hand to clothes mm %.0f'%(best*1e3),c)
