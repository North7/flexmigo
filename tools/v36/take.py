# take.py <tag> : the frames computed so far -> out/<tag>_{body,shorts,shirt}.npy
import sys,glob,numpy as np;from frontend import App
from frontend._session_ import kept_vertex_order
tag=sys.argv[1];R=App.get_proj_root();S=R+'/local/share/ppf-cts/git-main/fm_%s/session'%tag;mp=kept_vertex_order(S);F=sorted(glob.glob(S+'/output/vert_*.bin'),key=lambda a:int(a.split('_')[-1].split('.')[0]))
V=[np.fromfile(f,'<f4').reshape(-1,3) for f in F];n=min(len(v) for v in V);print(tag,'frames',len(V))
SZ={};c=np.load(R+'/out/cloth0.npz');SZ[int(c['n0'])]='shorts';SZ[len(c['X'])-int(c['n0'])]='shirt'
for k,nm in [(k,SZ.get(len(mp[k]),'body')) for k in mp]:np.save(R+'/out/%s_%s.npy'%(tag,nm),np.array([v[mp[k]] for v in V]))
