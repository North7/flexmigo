# cloth that is held against the body (pressed by a bench, tucked in the waistband) rides on the skin under it, not on the bones: same bone weights as the skin just below, and never nearer to it than at rest or GAP.
import numpy as np;from scipy.spatial import cKDTree
GAP=.004
def nrm(s,F):
    c=np.cross(s[F[:,1]]-s[F[:,0]],s[F[:,2]]-s[F[:,0]]);v=np.zeros_like(s);[np.add.at(v,F[:,k],c) for k in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-12)
class Held:
    def __init__(s,x,M0,SV,SJ,SW,SF,posed,nb=25):   # x: the held points where the clothes hang (pose M0); the skin of the arms does not hold the shirt
        arm=(SW*np.isin(SJ,[8,9,10,11,17,18,19,20])).sum(1);s.tr=np.where(arm<.5)[0];s.SV,s.SJ,s.SW,s.SF,s.posed=SV,SJ,SW,SF,posed;y=posed(M0,SV,SJ,SW)
        W=np.zeros((len(SV),nb));np.add.at(W,(np.arange(len(SV))[:,None],SJ),SW);leg=(SW*np.isin(SJ,[3,4,5,6,7,12,13,14,15,16])).sum(1);tk=np.where((arm<.5)&(leg<.35))[0]   # carried by the trunk alone: a hem tucked in goes with the pelvis, not with the thigh
        d,i=cKDTree(y[tk]).query(x,k=16);i=tk[i];u=np.exp(-(d-d[:,:1])**2/(2*.012**2))+1e-9;u/=u.sum(1,keepdims=True)
        s.w=np.einsum('vk,vkb->vb',u,W[i]);b=np.einsum('vb,bij->vij',s.w,M0[:nb]);s.r=np.linalg.solve(b[:,:,:3],(x-b[:,:,3])[...,None])[...,0]
        q=cKDTree(x);s.nb=q.query(x,k=min(10,len(x)))[1];s.tr=tk   # only the trunk pushes it out: in a deep hip bend the hem is caught in the fold between belly and thigh, the thigh must not push it through to its far side
    def __call__(s,M,y=None):
        y=s.posed(M,s.SV,s.SJ,s.SW) if y is None else y;n=nrm(y,s.SF);b=np.einsum('vb,bij->vij',s.w,M[:s.w.shape[1]]);x=np.einsum('vij,vj->vi',b[:,:,:3],s.r)+b[:,:,3];t=cKDTree(y[s.tr])
        for _ in range(6):   # out of the skin, the push shared with the points around so that the cloth stays smooth
            d,i=t.query(x);i=s.tr[i];g=((x-y[i])*n[i]).sum(1);p=np.where(d<.06,np.maximum(0,GAP-g),0)[:,None]*n[i]
            if np.abs(p).max()<1e-5:break
            x=x+np.where(np.linalg.norm(p,axis=1,keepdims=True)>0,p,p[s.nb].mean(1))
        return x
