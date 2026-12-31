import json,numpy as np
_K=json.load(open('v11/web/walk.json'));C=np.array(_K['c0'])
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lbs(M,V,J,W):
    B=np.einsum('vk,vkij->vij',W,M[J]);return np.einsum('vij,vj->vi',B[:,:,:3],V)+B[:,:,3]
import os
def posed(M,V,J,W,on=os.environ.get('KEEP','1')=='1'):   # same as skinM + keep() in the page
    q=lbs(M,V,J,W)
    if not on:return q
    for s in(0,9):
        for up in(1,0):
            m=(V[:,1]>.98)&((V[:,0]>0)==(s==0))&((V[:,1]>1.262)==bool(up));u=((J>=9+s)&(J<=11+s))|((J==8+s)&bool(up));w=(W*u).sum(1);k=np.where(m&(w>=.004)&(w<=.996))[0]
            if not len(k):continue
            b=(8 if up else 9)+s;c=M[b][:,:3]@C[b]+M[b][:,3];d=np.zeros(len(k))
            for r in range(4):
                m_=M[J[k,r]];p=np.einsum('vij,vj->vi',m_[:,:,:3],V[k])+m_[:,:,3];d+=W[k,r]*np.linalg.norm(p-c,axis=1)
            v=q[k]-c;h=1-sst(.02,.40,(W[k]*(J[k]<2)).sum(1));q[k]=c+v*(1+(np.clip(d/np.maximum(np.linalg.norm(v,axis=1),1e-4),1,1.9)-1)*h)[:,None]
    return q
