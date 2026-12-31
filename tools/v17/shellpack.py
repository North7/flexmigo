# v17/shell.npz → <walker>/shell.bin, and app.js draws the shell from it
import sys,json,numpy as np,meshoptimizer as mo
O=sys.argv[1]+'/';z=np.load('v17/shell.npz');V,N,F,J,W=[z[k] for k in'VNFJW'];n=len(V)
f=F.astype(np.uint32).ravel();x=np.zeros_like(f);mo.optimize_vertex_cache(x,f,len(f),n);u,fi=np.unique(x,return_index=True);od=u[np.argsort(fi)];rm=np.zeros(n,np.uint32);rm[od]=np.arange(len(od));f=rm[x].astype(np.uint32);n=len(od)
blob=bytearray();s={'count':n}
def put(k,a):
    a=np.ascontiguousarray(a[od]);raw=a.tobytes();st=len(raw)//n;e=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st));s[k]=[len(blob),len(e),st];blob.extend(e+b'\0'*(-len(e)%4))
put('p',np.c_[np.round(V*1e4),0*V[:,0]].astype('<i2'));put('n',np.c_[np.round(N*127),0*V[:,0]].astype('i1'));put('j',J);put('w',W)
e=bytes(mo.encode_index_buffer(f,len(f),n));s['i']=[len(blob),len(e),len(f)];blob+=e+b'\0'*(-len(e)%4);open(O+'shell.bin','wb').write(blob);print(len(blob),s)
A=open('v17/app_before_shell.js').read()
def r(a,b):
    global A
    assert A.count(a)==1,(A.count(a),a);A=A.replace(a,b)
r('let D,SQ,bin,skinBuf,clothBuf;','let D,SQ,bin,skinBuf,clothBuf,shellBuf;');r('[D,SQ,bin,skinBuf,clothBuf]=','[D,SQ,bin,skinBuf,clothBuf,shellBuf]=')
r("throw Error('cloth');return r.arrayBuffer()}),","throw Error('cloth');return r.arrayBuffer()}),fetch('shell.bin').then(r=>{if(!r.ok)throw Error('shell');return r.arrayBuffer()}),")
r("const G=[g,...clothGeo(g)];","const G=[g,...clothGeo(g),shellGeo()];")
r("cut,'pick'),10,0)","cut,'pick'),10,3)");r("cut,'shell'),11,0)","cut,'shell'),11,3)")
r("const SKIN=(()=>{const META=","""// the see-through shell of the muscle view: grown outward from the muscles and bones themselves, a few millimetres for skin and fat (an estimate), and it bends with them
const shellGeo=()=>{const L="""+json.dumps(s,separators=(',',':'))+""",bin=new Uint8Array(shellBuf),n=L.count,g=new T.BufferGeometry(),dec=k=>{const[o,l,st]=L[k],t=new Uint8Array(n*st);T.MeshoptDecoder.decodeVertexBuffer(t,n,st,bin.subarray(o,o+l));return t},A=(a,k,m)=>new T.BufferAttribute(a,k,m);
  g.setAttribute('position',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Int16Array(dec('p').buffer),4),3,0));g.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Int8Array(dec('n').buffer),4),3,0,true));
  g.setAttribute('aJ',A(dec('j'),4));g.setAttribute('aW',A(dec('w'),4,true));g.setAttribute('aC',A(new Uint8Array(n*4),4));g.setAttribute('aId',A(new Float32Array(n).fill(NN-2),1));g.setAttribute('aBelly',A(new Float32Array(n),1));g.setAttribute('aTuck',A(new Float32Array(n),1));
  const[o,l,m]=L.i,ix=new Uint8Array(m*4);T.MeshoptDecoder.decodeIndexBuffer(ix,m,4,bin.subarray(o,o+l));g.setIndex(A(new Uint32Array(ix.buffer),1));return g};
const SKIN=(()=>{const META=""")
# the prints belong to the foot that is on show: the bones point 13 degrees further out than the skin's foot and are 3 cm shorter
r("m.position.set((left?1:-1)*stanceX,.002,stanceZ+(at-t)*D.stride);m.scale.x=left?1:-1;","const g=1-U.uSkin.value,sd=left?1:-1;m.position.set(sd*(stanceX+.010*g),.002,stanceZ-.010*g+(at-t)*D.stride);m.scale.x=sd;m.scale.z=1-.13*g;m.rotation.y=sd*.25*g;")
r("肌肉外面那層透明的殼是皮膚的外輪廓，方便看出體型。中間的空隙不是量到的脂肪厚度。","肌肉外面那層透明的殼，是從這副肌肉和骨頭往外長出來的輪廓：手腳約 3–6 公釐，大腿和上臂約 8 公釐，臀部最厚。厚度是照精瘦體型估的，不是量到的皮下脂肪。")
open(O+'app.js','w').write(A)
