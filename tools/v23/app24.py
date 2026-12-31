# all layers on finger bones, angles blended between moves: python v23/app24.py <walker>   (after app23.py, once)
import sys,json,numpy as np;sys.path.insert(0,'v23');import hand3,hand5
RD=sys.argv[1]+'/';s=open(RD+'app.js').read();assert 'handbBuf' not in s,'already patched'
jj=[];xx=[]
for HM in(hand3,hand5):
    for side in(0,1):
        for d in HM.build(side):
            jj+=[np.round(p,5).tolist() for p in d['p'][:3]];xx+=[np.round(d[k],4).tolist() for k in'abc']
def rep(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
i=s.index("const FGR=");j=s.index(";\n",i);s=s[:i]+"const FGR="+json.dumps({'j':jj,'x':xx},separators=(',',':'))+s[j:]
rep("// finger bones of the skin's hands, in metres of the resting body: 3 joints and 3 axes (sideways, first bone, the two after it) for each of 5 digits, left hand then right. MakeHuman's rig and weights (CC0)","// finger bones, in metres of the resting body: 3 joints and 3 axes (sideways, first bone, the two after it) for each of 5 digits; four hands: the skin's left and right (MakeHuman's rig and weights, CC0), then the anatomical layers' left and right (joints read off the finger bones)")
rep("uFa:{value:Array.from({length:10},()=>new T.Vector4)}","uFa:{value:Array.from({length:20},()=>new T.Vector4)}")
rep("uniform vec4 uFa[10];uniform vec3 uFj[30];uniform vec3 uFx[30];","uniform vec4 uFa[20];uniform vec3 uFj[60];uniform vec3 uFx[60];")
rep("void fing(inout vec3 p,inout vec3 n){if(aFg.w<.002)return;vec3 m=n,d=fg1(p,n,aFg);if(aFh.w>.002)d+=fg1(p,m,aFh);p+=d;}","void fing(inout vec3 p,inout vec3 n){if(aFg.w<.002||aFg.w>.09)return;vec3 m=n,d=fg1(p,n,aFg);if(aFh.w>.002&&aFh.w<.09)d+=fg1(p,m,aFh);p+=d;}")
rep("bool sk=aId>${D.names.length}.-.2,fb=sk&&(p.x>0.?uFon.x:uFon.y)>.5;","bool sk=aId>${D.names.length}.-.2,fb=(p.x>0.?uFon.x:uFon.y)>.5;")
rep("let D,SQ,bin,skinBuf,clothBuf,shellBuf,handBuf;\ntry{[D,SQ,bin,skinBuf,clothBuf,shellBuf,handBuf]=await Promise.all([","let D,SQ,bin,skinBuf,clothBuf,shellBuf,handBuf,handbBuf;\ntry{[D,SQ,bin,skinBuf,clothBuf,shellBuf,handBuf,handbBuf]=await Promise.all([")
rep("fetch('hand.bin').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null),","fetch('hand.bin').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null),fetch('handb.bin').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null),")
# attribute on the anatomical layers and the shell
rep("const LAYERS=[],pickScene=new T.Scene(),low=new Float32Array(NN).fill(9);","const LAYERS=[],pickScene=new T.Scene(),low=new Float32Array(NN).fill(9);\n// which finger bone each point of the anatomical layers and the shell follows (handb.bin: a block per layer, the shell last)\nconst HB=[];if(handbBuf){const dv=new DataView(handbBuf),nl=dv.getUint32(0,true);let o=4;for(let l=0;l<nl;l++){const k=dv.getUint32(o,true);o+=4;HB.push({k,ix:new Uint32Array(handbBuf,o,k),a:new Uint8Array(handbBuf,o+k*4,k*4)});o+=k*8}}\nconst fgAt=(g,n,h)=>{const fa=new Uint8Array(n*4);if(h)for(let i=0;i<h.k;i++)fa.set(h.a.subarray(i*4,i*4+4),h.ix[i]*4);g.setAttribute('aFg',new T.BufferAttribute(fa,4,true));g.setAttribute('aFh',new T.BufferAttribute(new Uint8Array(n*4),4,true))};")
rep("g.setAttribute('aJ',new T.BufferAttribute(dec('j'),4));g.setAttribute('aW',new T.BufferAttribute(dec('w'),4,true));\n  const[o,l,n]=L.i,ix=new Uint8Array(n*4);","g.setAttribute('aJ',new T.BufferAttribute(dec('j'),4));g.setAttribute('aW',new T.BufferAttribute(dec('w'),4,true));fgAt(g,L.count,HB[li]);\n  const[o,l,n]=L.i,ix=new Uint8Array(n*4);")
rep("g.setAttribute('aPush',PUSH.at=A(new Float32Array(n),1));PUSH.at.setUsage(T.DynamicDrawUsage);","g.setAttribute('aPush',PUSH.at=A(new Float32Array(n),1));PUSH.at.setUsage(T.DynamicDrawUsage);fgAt(g,n,HB[D.layers.length]);")
# per frame: both kinds of hand, blended from one move to the next
i=s.index("{const M=Z&&blend>.5?Z:A,f=handBuf&&FG[");j=s.index("}}}}",i)+4
s=s[:i]+"{const fa=handBuf&&FG[A.id],fz=Z&&FG[Z.id],S0=[0,.015,-.0163],R=.0174533;for(const i of[0,1]){U.uFon.value.setComponent(i,fa?1:0);if(!fa)continue;const sa=fa.s[i]||S0,sz=fz?fz.s[i]||S0:sa;U.uFs.value[i].set(sa[0]+(sz[0]-sa[0])*e,sa[1]+(sz[1]-sa[1])*e,sa[2]+(sz[2]-sa[2])*e);for(let k=0;k<2;k++){const qa=(k?fa.b:fa.a)[i],qz=fz?(k?fz.b:fz.a)[i]:qa;for(let d=0;d<5;d++){const a=qa[d],z=qz[d];U.uFa.value[k*10+i*5+d].set((a[0]+(z[0]-a[0])*e)*R,(a[1]+(z[1]-a[1])*e)*R,(a[2]+(z[2]-a[2])*e)*R,(a[3]+(z[3]-a[3])*e)*R)}}}}"+s[j:]
open(RD+'app.js','w').write(s);print('patched',len(s))
