import sys,numpy as np,json;sys.path.insert(0,'v11');from kp import posed;from scipy.spatial import cKDTree
import runpy,io,contextlib
sys.argv=['tidy.py',sys.argv[1]];mv=sys.argv[1]
src=open('v19/tidy.py').read().split('# the openings of the shirt')[0];exec(src)
a=np.load('v19/sim/%s.xs.npz'%mv);X,Ms=a['X'],a['M'];SL=(w*np.isin(J,[8,9,10,11,17,18,19,20])).sum(1)[n0:]>.6
ua=(SW*np.isin(SJ,[8,17])).sum(1)>.45
for k in range(0,len(X),6):
    s=posed(Ms[k],SV,SJ,SW);sn=snrm(s);z=X[k][n0:][SL];id_=np.where(ua)[0];d,j=cKDTree(s[id_]).query(z,k=4);j=id_[j];g=((z[:,None]-s[j])*sn[j]).sum(2).max(1);b=isb[n0:][SL]
    print('t %.2f sleeve pts %d  inside >1mm %d  >5mm %d  >20mm %d | hem inside %d of %d  min %.0f mm'%(k/len(X),len(z),(g<-.001).sum(),(g<-.005).sum(),(g<-.02).sum(),(g[b]<-.001).sum(),b.sum(),g.min()*1e3))
