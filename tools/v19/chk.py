# cloth as the page shows it: skin standing outside the cloth that should cover it. python v19/chk.py <move>...   (area mm2 seen, worst of the phases; where)
import sys,json,os,numpy as np,meshoptimizer as mo;os.environ['KEEP']='1'
A_=sys.argv[1:];src=open('v19/hem.py').read();P='v19/page';sys.path.insert(0,'v11');from kp import posed
from scipy.spatial import cKDTree
for mv in A_:
    try:
        sys.argv=['h',mv,P,'x','v17/c0.json'];g={};exec(src[:src.index('# where each point of the lower shirt')],g);NF,n0,n=g['NF'],g['n0'],g['n'];T=g['T'];SV,SJ,SW,SF=g['SV'],g['SJ'],g['SW'],g['SF'];hid=np.unpackbits(np.frombuffer(g['buf'][g['S']['hid'][0]:sum(g['S']['hid'])],'u1'))[:len(SV)].astype(bool);out=[]
        BR=SJ[np.arange(len(SJ)),SW.argmax(1)];tr0=cKDTree(g['GRc']);d0,i0=tr0.query(SV);cov=(d0<.05)&(g['rim'][i0]>.03)
        for k in range(0,NF,max(1,NF//7)):
            M=g['pose'](k/NF);B=np.einsum('vk,vkij->vij',g['w'],M[g['J']]);x=np.einsum('vij,vj->vi',B[:,:,:3],g['base']+g['R'][k])+B[:,:,3];s=posed(M,SV,SJ,SW);c=np.cross(s[SF[:,1]]-s[SF[:,0]],s[SF[:,2]]-s[SF[:,0]]);ar=np.linalg.norm(c,axis=1)/2;sn=np.zeros_like(s);[np.add.at(sn,SF[:,q],c) for q in range(3)];sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-12
            cn=g['nrm'](x);i=np.where(cov&~hid)[0];d,j=cKDTree(x).query(s[i],k=6);dt=((x[j]-s[i][:,None])*sn[i][:,None]).sum(2);al=(cn[j]*sn[i][:,None]).sum(2)>.3;bad=np.zeros(len(s),bool);bad[i]=(np.where(al,dt,-1).max(1)<-.0005)&(al.any(1))&(d[:,0]<.03)&(dt.max(1)<.001)
            f=bad[SF].all(1);out.append((ar[f].sum()*1e6,k/NF,np.bincount(BR[SF[f][:,0]],minlength=25)))
        w=max(out,key=lambda o:o[0]);print(mv,'max %.0f'%w[0],'at %.2f'%w[1],'mean %.0f'%np.mean([o[0] for o in out]),{int(b):int(w[2][b]) for b in np.argsort(-w[2])[:3] if w[2][b]},'deep',round(float(np.abs(g['R']).max()),2),flush=True)
    except Exception as e:print(mv,'ERR',repr(e)[:200])
