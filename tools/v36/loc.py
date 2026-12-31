import sys,json,numpy as np;from frontend import App
from frontend._session_ import kept_vertex_order
tag,d=sys.argv[1:3];R=App.get_proj_root();S=R+'/local/share/ppf-cts/git-main/fm_%s/session'%tag;r=json.load(open(S+'/output/intersection_records.json'));mp=kept_vertex_order(S);z=np.load(R+'/out/%s_drive.npz'%d);X,kind,ip=z['X'],z['kind'],z['ip'];pin=np.zeros(len(X),bool);pin[ip]=1
rc=r.get('records',r) if isinstance(r,dict) else r
for q in rc[:8]:
    pos=[np.array(v) for k,v in q.items() if 'pos' in k];print({k:v for k,v in q.items() if 'pos' not in k});
    for p in pos:print(np.round(p,4).tolist())
import pickle;print({k:(v[:3],len(v)) for k,v in mp.items()})
import glob
F=sorted(glob.glob(S+'/output/vert_*'),key=lambda a:int(a.split('_')[-1].split('.')[0]));v=np.fromfile(F[-1],'<f4').reshape(-1,3)[mp[list(mp)[0]]];print(len(F),len(v))
from scipy.spatial import cKDTree
for q in rc[:8]:
    for k,p in q.items():
        if 'pos' in k:
            for a in np.array(p,float).reshape(-1,3):d_,i=cKDTree(v).query(a);print(k,'mm',round(d_*1e3,1),'rest',np.round(X[i],3),'kind',kind[i],'pinned',pin[i])
