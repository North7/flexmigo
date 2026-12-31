import sys,numpy as np;from frontend import App
P=sys.argv[1];g=np.load(P+'/b/hand_geo.npz');app=App.create('handtet');o={}
for s in(0,1):
    m=app.mesh.create.tri(g['V%d'%s],g['F%d'%s]);X,S,T=m.tetrahedralize(backend='tetgen',max_volume=(.0034**3)/6*1.4);n=len(g['V%d'%s]);print('hand',s,'pts',len(X),'surface',len(np.unique(S)),'of',n,'tets',len(T),'same order',np.abs(X[:n]-g['V%d'%s]).max()*1e3);o.update({'X%d'%s:X,'S%d'%s:S,'T%d'%s:T})
np.savez(P+'/dl/root/out/hand_tet.npz',**o)
