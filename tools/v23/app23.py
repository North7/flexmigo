# finger bones in the page: python v23/app23.py <walker>   (run once on an app.js without them)
import sys,json,numpy as np;sys.path.insert(0,'v23');from hand3 import build
RD=sys.argv[1]+'/';s=open(RD+'app.js').read();assert 'uFj' not in s,'already patched'
jj=[];xx=[]
for side in(0,1):
    for d in build(side):
        jj+=[np.round(p,5).tolist() for p in d['p'][:3]];xx+=[np.round(d[k],4).tolist() for k in'abc']
HAND=json.dumps({'j':jj,'x':xx},separators=(',',':'))
def rep(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
# data
rep("let D,SQ,bin,skinBuf,clothBuf,shellBuf;\ntry{[D,SQ,bin,skinBuf,clothBuf,shellBuf]=await Promise.all([","let D,SQ,bin,skinBuf,clothBuf,shellBuf,handBuf;\ntry{[D,SQ,bin,skinBuf,clothBuf,shellBuf,handBuf]=await Promise.all([")
rep("fetch('shell.bin').then(r=>{if(!r.ok)throw Error('shell');return r.arrayBuffer()}),T.MeshoptDecoder.ready])}","fetch('shell.bin').then(r=>{if(!r.ok)throw Error('shell');return r.arrayBuffer()}),fetch('hand.bin').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null),T.MeshoptDecoder.ready])}")
# uniforms
rep("uGrip:{value:new T.Vector2},","uGrip:{value:new T.Vector2},uFon:{value:new T.Vector2},uFs:{value:[new T.Vector3,new T.Vector3]},uFa:{value:Array.from({length:10},()=>new T.Vector4)},uFj:{value:FGR.j.map(v=>new T.Vector3(...v))},uFx:{value:FGR.x.map(v=>new T.Vector3(...v))},")
i=s.index("const FA=(w=>{const l=Math.hypot(...w)")
s=s[:i]+"// finger bones of the skin's hands, in metres of the resting body: 3 joints and 3 axes (sideways, first bone, the two after it) for each of 5 digits, left hand then right. MakeHuman's rig and weights (CC0)\nconst FGR="+HAND+";\n"+s[i:]
# shader
rep("uniform vec2 uGrip;\nfloat f4(","""uniform vec2 uGrip;uniform vec2 uFon;uniform vec3 uFs[2];uniform vec4 uFa[10];uniform vec3 uFj[30];uniform vec3 uFx[30];attribute vec4 aFg;attribute vec4 aFh;
mat3 turn(vec3 a,float t){float s=sin(t),k=cos(t),q=1.-k;return mat3(k+a.x*a.x*q,a.y*a.x*q+a.z*s,a.z*a.x*q-a.y*s,a.x*a.y*q-a.z*s,k+a.y*a.y*q,a.z*a.y*q+a.x*s,a.x*a.z*q+a.y*s,a.y*a.z*q-a.x*s,k+a.z*a.z*q);}
// one digit: every joint turns the point by its share of that joint's angle (the weights say how far along the finger it is), last joint first. A turn spread like this keeps a knuckle round where blending whole bones would flatten it
vec3 fg1(vec3 p,inout vec3 n,vec4 f){int d=int(f.w*255.+.5)-1,b=d*3;vec4 A=uFa[d];float s3=f.z,s2=s3+f.y,s1=s2+f.x;vec3 q=p;
 mat3 R=turn(uFx[b+2],A.w*s3);q=R*(q-uFj[b+2])+uFj[b+2];n=R*n;R=turn(uFx[b+2],A.z*s2);q=R*(q-uFj[b+1])+uFj[b+1];n=R*n;R=turn(uFx[b],A.x*s1)*turn(uFx[b+1],A.y*s1);q=R*(q-uFj[b])+uFj[b];n=R*n;return q-p;}
void fing(inout vec3 p,inout vec3 n){if(aFg.w<.002)return;vec3 m=n,d=fg1(p,n,aFg);if(aFh.w>.002)d+=fg1(p,m,aFh);p+=d;}
float f4(""")
a="void grip(inout vec3 p,inout vec3 n){float y=p.y,G=p.x>0.?uGrip.x:uGrip.y;grip_(p,n);if(G>0.&&aId>${D.names.length}.-.2&&y<1.1){"
b="void grip(inout vec3 p,inout vec3 n){float y=p.y,G=p.x>0.?uGrip.x:uGrip.y;bool sk=aId>${D.names.length}.-.2,fb=sk&&(p.x>0.?uFon.x:uFon.y)>.5;if(fb){if(abs(p.x)>=.2&&y>=.72&&y<.95){fing(p,n);if(G<0.&&y<.92)flex(p,n,vec2(.893,.045),G*.1125*(1.-smoothstep(.868,.915,y)));}}else grip_(p,n);if(G>0.&&sk&&y<1.1){"
rep(a,b)
a="p+=vec3(0.,.015,-.0163)*G*w*(1.-smoothstep(.88,1.09,y));}}"
rep(a,"p+=(fb?uFs[p.x>0.?0:1]:vec3(0.,.015,-.0163))*G*w*(1.-smoothstep(.88,1.09,y));}}")
# attributes on the skin
a="g.setAttribute('aC',new T.BufferAttribute(c,4));g.setAttribute('aJ',new T.BufferAttribute(J,4));g.setAttribute('aW',new T.BufferAttribute(W,4,true));\n  const[o,l,m]=L.i"
rep(a,"g.setAttribute('aC',new T.BufferAttribute(c,4));g.setAttribute('aJ',new T.BufferAttribute(J,4));g.setAttribute('aW',new T.BufferAttribute(W,4,true));\n  {const fa=new Uint8Array(n*4),fh=new Uint8Array(n*4);if(handBuf){const k=new Uint32Array(handBuf,0,1)[0],ix=new Uint32Array(handBuf,4,k),a=new Uint8Array(handBuf,4+k*4,k*4),b=new Uint8Array(handBuf,4+k*8,k*4);for(let i=0;i<k;i++){fa.set(a.subarray(i*4,i*4+4),ix[i]*4);fh.set(b.subarray(i*4,i*4+4),ix[i]*4)}}g.setAttribute('aFg',new T.BufferAttribute(fa,4,true));g.setAttribute('aFh',new T.BufferAttribute(fh,4,true))}\n  const[o,l,m]=L.i")
# per move: FG[id] = {a:[left 5x4, right 5x4] in degrees, s:[left shift, right shift]}
a="for(const i of[0,1])U.uGrip.value.setComponent(i,Z?gr(A,i)*(1-ease(blend*2.2))+gr(Z,i)*ease(blend*2.2-1.2):gr(A,i));"
rep(a,a+"{const M=Z&&blend>.5?Z:A,f=handBuf&&FG[M.fg||M.id];for(const i of[0,1]){U.uFon.value.setComponent(i,f?1:0);if(f){U.uFs.value[i].fromArray(f.s?.[i]||[0,.015,-.0163]);for(let d=0;d<5;d++){const a=f.a[i][d];U.uFa.value[i*5+d].set(a[0]*.0174533,a[1]*.0174533,a[2]*.0174533,a[3]*.0174533)}}}}")
rep("const FX=window.FX={hooks:{}};","const FG={};\nconst FX=window.FX={hooks:{},FG};")
open(RD+'app.js','w').write(s);print('patched',len(s))
