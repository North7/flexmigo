import json,sys,numpy as np,meshoptimizer as mo
from scipy.spatial import cKDTree
S=sys.argv[1];from scipy import ndimage as nd;PH=np.load('v8/phi_ao.npy',mmap_mode='r');Z_=sys.argv[2];z=np.load('v8/'+Z_+'.npz');V,N,F,J,W=[z[k] for k in'VNFJW'];r=np.load('rig.npz');RV=r['V'];RJ=r['J'];RW=r['W'];M=json.load(open('m.json'));K=json.load(open(S+'/walk.json'));nm=K['names']
g=np.full(len(RV),-1);
for i,m in enumerate(M):
    if m['layer']!='skeleton' and nm[i]:g[m['v0']:m['v1']]=nm[i][1]
ok=np.where(g>=0)[0];d,i=cKDTree(RV[ok]).query(V,k=12,workers=-1);G=g[ok][i];gid=np.array([np.bincount(x).argmax() for x in G]);gid[V[:,1]>1.5]=0;gid=gid+256*np.round(np.clip(z['D'],0,3)/3*127).astype(int);assert gid.max()<32768
ao=0
for d_,w_ in((.012,.3),(.024,.35),(.045,.35)):ao=ao+w_*np.clip((nd.map_coordinates(PH,((V+N*d_-np.array([-.36,-.02,-.20]))/.002).T,order=1,mode='nearest')+.0005)/(d_*.92),0,1)
print('ao',np.quantile(ao,[0,.05,.25,.5,1]).round(2),file=sys.stderr)
o=len(V);blob=bytearray();s={'count':o}
def put(k,a):
    a=np.ascontiguousarray(a);raw=a.tobytes();st=len(raw)//o;e=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),o,st));assert np.asarray(mo.decode_vertex_buffer(o,st,e)).tobytes()[:len(raw)]==raw;s[k]=[len(blob),len(e),st];blob.extend(e+b'\0'*(-len(e)%4))
put('p',np.c_[np.round(V*1e4),gid].astype('<i2'));put('n',np.c_[np.round(N*127).astype(int)&255,(ao*255).astype(int)].astype('u1'));put('j',J);put('w',W)
f=F.astype(np.uint32).ravel();e=bytes(mo.encode_index_buffer(f,len(f),o));s['i']=[len(blob),len(e),len(f)];blob+=e+b'\0'*(-len(e)%4)
open('v8/'+Z_+'.bin','wb').write(blob);print(json.dumps(s),len(blob))
# rest-pose check: how much muscle or bone sticks out of the skin
