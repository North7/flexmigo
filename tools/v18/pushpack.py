# shell.bin with the new weights, push.bin with the way it gives, and app.js. run after bend.py: python v18/pushpack.py <walker>
import sys,json,re,numpy as np,meshoptimizer as mo
sys.path[:0]=['v13','v11'];O=sys.argv[1]+'/';from lib import MV
z=np.load('v18/shell.npz');V,N,F,J,W=[z[k] for k in'VNFJW'];n=len(V)
f=F.astype(np.uint32).ravel();x=np.zeros_like(f);mo.optimize_vertex_cache(x,f,len(f),n);u,fi=np.unique(x,return_index=True);od=u[np.argsort(fi)];rm=np.zeros(n,np.uint32);rm[od]=np.arange(len(od));f=rm[x].astype(np.uint32);n=len(od)
def enc(a):a=np.ascontiguousarray(a);raw=a.tobytes();st=len(raw)//n;return bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st)),st
blob=bytearray();s={'count':n}
def put(k,a):e,st=enc(a[od]);s[k]=[len(blob),len(e),st];blob.extend(e+b'\0'*(-len(e)%4))
put('p',np.c_[np.round(V*1e4),0*V[:,0]].astype('<i2'));put('n',np.c_[np.round(N*127),0*V[:,0]].astype('i1'));put('j',J);put('w',W)
e=bytes(mo.encode_index_buffer(f,len(f),n));s['i']=[len(blob),len(e),len(f)];blob+=e+b'\0'*(-len(e)%4);open(O+'shell.bin','wb').write(blob)
pb=bytearray();pm={}
for m in MV:e,st=enc(np.load('v18/off/%s.npy'%m).T[od]);pm[m]=[len(pb),len(e)];pb+=e+b'\0'*(-len(e)%4)
open(O+'push.bin','wb').write(pb);print('shell',len(blob),'push',len(pb))
A=open(O+'app.js').read()
def r(a,b):
    global A
    assert A.count(a)==1,(A.count(a),a);A=A.replace(a,b)
A,k=re.subn(r'(const shellGeo=\(\)=>\{const L=)\{.*?\}(,bin=)',lambda m:m[1]+json.dumps(s,separators=(',',':'))+m[2],A,1);assert k==1
r("s.vertexShader=HEAD+s.vertexShader","s.vertexShader=(/^(shell|pick)$/.test(kind)?'attribute float aPush;\\n':'')+HEAD+s.vertexShader")
r("'transformed=squash(transformed);\\n#include <project_vertex>'","(/^(shell|pick)$/.test(kind)?'if(aPush>0.)transformed+=aPush*normalize(mat3(skinM())*nor());':'')+'transformed=squash(transformed);\\n#include <project_vertex>'")
r("g.setAttribute('aTuck',A(new Float32Array(n),1));\n  const[o,l,m]=L.i","g.setAttribute('aTuck',A(new Float32Array(n),1));g.setAttribute('aPush',PUSH.at=A(new Float32Array(n),1));PUSH.at.setUsage(T.DynamicDrawUsage);\n  const[o,l,m]=L.i")
r("const shellGeo=()=>{","""// muscles slide and swing out further than a skin that only follows the bones, most of all when the arms go up: for 8 moments of each movement, how far each point of the shell has to give way (0.25 mm steps)
const PUSH={L:"""+json.dumps(pm,separators=(',',':'))+""",buf:null,at:null,got:{},key:''};fetch('push.bin').then(r=>r.ok?r.arrayBuffer():null).then(b=>{PUSH.buf=b;PUSH.key=''}).catch(()=>{});
function shellPush(){const a=PUSH.at;if(!a||!PUSH.buf||U.uSkin.value>.998)return;const get=id=>PUSH.got[id]||=(()=>{const[o,l]=PUSH.L[id]||[],t=new Uint8Array(a.count*8);if(l)T.MeshoptDecoder.decodeVertexBuffer(t,a.count,8,new Uint8Array(PUSH.buf,o,l));return t})(),k=Z?ease(blend):0,key=A.id+A.t+(Z?Z.id+Z.t+k:'');if(key===PUSH.key)return;PUSH.key=key;
  const o=a.array;o.fill(0);for(const[v,w]of Z?[[A,1-k],[Z,k]]:[[A,1]]){const d=get(v.id),x=mod(v.t)*8,i=Math.floor(x)%8,j=(i+1)%8,e=(x-Math.floor(x))*w*.00025,g=w*.00025-e;for(let q=0,p=0;q<a.count;q++,p+=8)o[q]+=d[p+i]*g+d[p+j]*e}a.needsUpdate=true}
const shellGeo=()=>{""")
r("function clothPose(){","function clothPose(){shellPush();")
open(O+'app.js','w').write(A)
