import sys
S=sys.argv[1];a=open('v10/before/app.js').read()
def r(o,n,c=1):
    global a;assert a.count(o)==c,(a.count(o),o[:120]);a=a.replace(o,n)
# --- loading
r("let D,SQ,bin,skinBuf,clothBuf;","let D,SQ,bin,skinBuf,clothBuf;")
# --- uniforms
r("uClo:{value:null},","uClo:{value:null},uClo2:{value:null},uHid:{value:new T.Vector2(0,1)},uGrip:{value:0},")
# --- fingers close around a bar
r("mat4 skinM(){","""uniform float uGrip;
float f4(float x,vec4 v){return mix(mix(mix(v.x,v.y,clamp((x-.228)/.020,0.,1.)),v.z,clamp((x-.248)/.020,0.,1.)),v.w,clamp((x-.268)/.0265,0.,1.));}
void flex(inout vec3 p,inout vec3 n,vec2 c,float a){float s=sin(a),k=cos(a);p.yz=c+mat2(k,-s,s,k)*(p.yz-c);n.yz=mat2(k,-s,s,k)*n.yz;}
// the hand closes: each finger folds at its own knuckles (places read off this hand), the thumb comes over the front
void grip(inout vec3 p,inout vec3 n){float x=abs(p.x),g=uGrip;if(g<=0.||x<.200||p.y>.885||p.y<.72)return;float own=step(${D.names.length}.5,aId+.6);
 if(x>.285&&p.y>.792&&p.z>.072-.35*(p.y-.80)){vec2 a=mix(vec2(.843,.0695),vec2(.848,.072),own),b=mix(vec2(.8182,.0846),vec2(.831,.104),own);float w1=smoothstep(-.006,.008,dot(p.yz-a,vec2(-.85,.52))),w2=smoothstep(-.007,.007,dot(p.yz-b,mix(vec2(-.80,.60),vec2(-.55,.83),own)));
  flex(p,n,b,-g*w2*mix(1.17,.95,own));flex(p,n,a,g*w1*mix(.59,.05,own));return;}
 vec2 a=vec2(f4(x,vec4(.811,.805,.800,.799)),f4(x,vec4(.060,.058,.056,.056))),b=vec2(f4(x,vec4(.7915,.778,.770,.7713)),f4(x,vec4(.087,.0895,.091,.0827))),c=vec2(f4(x,vec4(.794,.781,.769,.769)),f4(x,vec4(.106,.115,.118,.1055)));
 float w1=smoothstep(-.007,.007,dot(p.yz-a,vec2(-.65,.76))),w2=smoothstep(-.006,.006,dot(p.yz-b,vec2(-.34,.94))),w3=smoothstep(-.005,.005,dot(p.yz-c,vec2(.34,.94)));
 flex(p,n,c,-g*w3*.35);flex(p,n,b,g*w2*f4(x,vec4(1.45,1.36,1.24,1.31)));flex(p,n,a,-g*w1*f4(x,vec4(.35,.14,0.,0.)));}
mat4 skinM(){""")
r("return uB[int(aJ.x+.5)]*aW.x+uB[int(aJ.y+.5)]*aW.y+uB[int(aJ.z+.5)]*aW.z+uB[int(aJ.w+.5)]*aW.w;}","return uB[int(aJ.x+.5)]*aW.x+uB[int(aJ.y+.5)]*aW.y+uB[int(aJ.z+.5)]*aW.z+uB[int(aJ.w+.5)]*aW.w;}\nvec3 nor(){vec3 p=position*1e-4,n=normal;grip(p,n);return n;}")
r("vec3 transformed=(skinM()*vec4(vRest-normal*(1.-own)*uSkin*.0035+normal*aBelly*","vec3 gP=vRest,gN=normal;grip(gP,gN);vec3 transformed=(skinM()*vec4(gP-gN*(1.-own)*uSkin*.0035+gN*aBelly*")
r("'vec3 objectNormal=normalize(mat3(skinM())*normal);'","'vec3 objectNormal=normalize(mat3(skinM())*nor());'")
r("(mat3(skinM())*'+(w==='skin'?'normal':'vNr')+')","(mat3(skinM())*'+(w==='skin'?'nor()':'vNr')+')")
r("(mat3(skinM())*normal),0.)","(mat3(skinM())*nor()),0.)")
r(".replaceAll('(mat3(skinM())*normal)','(mat3(skinM())*vNr)')",".replaceAll('(mat3(skinM())*nor())','(mat3(skinM())*vNr)')")
# --- cloth: two movements, two textures
r("uniform isampler2DArray uClo;uniform vec4 uCa;","uniform isampler2DArray uClo;uniform isampler2DArray uClo2;uniform vec4 uCa;")
r("void cloth(int l,float k,","void cloth(highp isampler2DArray uClo,int l,float k,")
r("{cloth(int(uCa.x),(1.-uCa.z)*(1.-uCb.x),o,m,c);cloth(int(uCa.y),uCa.z*(1.-uCb.x),o,m,c);}","{cloth(uClo,int(uCa.x),(1.-uCa.z)*(1.-uCb.x),o,m,c);cloth(uClo,int(uCa.y),uCa.z*(1.-uCb.x),o,m,c);}")
r("{cloth(int(uCb.y),(1.-uCb.w)*uCb.x,o,m,c);cloth(int(uCb.z),uCb.w*uCb.x,o,m,c);}","{cloth(uClo2,int(uCb.y),(1.-uCb.w)*uCb.x,o,m,c);cloth(uClo2,int(uCb.z),uCb.w*uCb.x,o,m,c);}")
r("cloth(int(uCa.x),1.-uCb.x,o,m,c);if(uCb.x>0.)cloth(int(uCb.y),uCb.x,o,m,c);","cloth(uClo,int(uCa.x),1.-uCb.x,o,m,c);if(uCb.x>0.)cloth(uClo2,int(uCb.y),uCb.x,o,m,c);")
r("BEGIN+'\\nvHid=aHid;'","BEGIN+'\\n{int h=int(aHid+.5);vHid=float((h>>int(uHid.x))&(h>>int(uHid.y))&1);}'")
r("'attribute float aHid;varying float vHid;'+FORM","'attribute float aHid;uniform vec2 uHid;varying float vHid;'+FORM")
r("b:Array.from({length:Math.ceil(M.k*3/60)},(_,i)=>new Int8Array(dec('b'+i).buffer)),c:new Int8Array(dec('c').buffer),cs:M.c[2],done:0,h:Math.ceil(n/256)});M.data=new Int16Array(256*M.h*4*(M.nw+M.ns));","h:Math.ceil(n/256)});")
i=a.index("// unpack one moment:");j=a.index("  const B=new Float32Array(12),blend=i=>");k=a.index("function clothPose(){");l=a.index("\n",k)
a=a[:i]+"""// each movement brings its own moving shapes; walking and squatting share one file
function clothBlock(M,buf,from,nf){const B=new Uint8Array(buf),n=CLO.count,dec=k=>{const[o,l,st]=M[k],t=new Uint8Array(n*st);T.MeshoptDecoder.decodeVertexBuffer(t,n,st,B.subarray(o,o+l));return new Int8Array(t.buffer)};
  return{k:M.k,kc:M.kc,nf,co:M.co.slice(from,from+nf),cc:M.cc.slice(from,from+nf),cs:M.c[2],b:Array.from({length:Math.ceil(M.k*3/60)},(_,i)=>dec('b'+i)),c:dec('c'),done:0,tex:null,data:null}}
// unpack one moment: add up the moving shapes, stand the cloth on the posed bones, take its normals there and turn them back
function clothFrame(v,f){const M=CLO,H=v.cloth;H.data||=new Int16Array(256*CLO.h*4*H.nf);const n=M.count,K=H.k,R=M.R||=new Float32Array(n*3),X=M.X||=new Float32Array(n*3),N=M.N||=new Float32Array(n*3),Z=M.Z||=new Float32Array(n),Q=M.Q||=new Float32Array(NB*12),co=H.co[f],cc=H.cc[f];R.fill(0);N.fill(0);
  for(let i=0;i<n;i++){let x=0,y=0,z=0;for(let k=0;k<K;k++){const j=k*3,b=H.b[j/60|0],e=i*(b.length/n)+j%60,w=co[k];x+=b[e]*w;y+=b[e+1]*w;z+=b[e+2]*w}R[i*3]=x;R[i*3+1]=y;R[i*3+2]=z;let s=H.c[i*H.cs]/127;for(let k=0;k<H.kc;k++)s+=H.c[i*H.cs+1+k]*cc[k];Z[i]=clamp(s)}
  const P=sample(v.frames,f/H.nf,M.ps||=newPose());for(let b=0;b<NB;b++){const c=C0[b],e=m4.compose(P[b].p,P[b].q,one).multiply(new T.Matrix4().makeTranslation(-c.x,-c.y,-c.z)).elements;for(let r=0;r<3;r++)for(let q=0;q<4;q++)Q[b*12+r*4+q]=e[q*4+r]}
"""+a[j:a.index("// a few moments at a time, so the page never stalls; the skin")]+"""// what the camera needs first is unpacked first, a few moments at a time, so the page never stalls
function clothWork(ms){const t=performance.now();for(const v of[...new Set([Z||A,A,want])]){const H=v?.cloth;if(!H||H.tex)continue;while(H.done<H.nf){if(performance.now()-t>=ms)return;clothFrame(v,H.done++)}
  const x=H.tex=new T.DataArrayTexture(H.data,256,CLO.h,H.nf);x.format=T.RGBAIntegerFormat;x.type=T.ShortType;x.internalFormat='RGBA16I';x.needsUpdate=true;H.data=null;x.onUpdate=()=>{x.image.data=null;x.onUpdate=null};H.used=t;
  const old=MV.filter(m=>m.cloth?.tex&&m!==A&&m!==Z&&m!==want).sort((a,b)=>a.cloth.used-b.cloth.used);while(old.length>2){const o=old.shift().cloth;o.tex.dispose();o.tex=null;o.done=0}return}}
const worn=()=>!!(A.cloth?.tex&&(!Z||Z.cloth?.tex));
function clothPose(){const f=v=>{const w=mod(v.t)*v.cloth.nf,i=Math.floor(w);return[i%v.cloth.nf,(i+1)%v.cloth.nf,w-i]};if(!worn())return;const a=f(A);U.uClo.value=A.cloth.tex;U.uClo2.value=(Z||A).cloth.tex;U.uCa.value.set(...a,0);if(Z)U.uCb.value.set(ease(blend),...f(Z));else U.uCb.value.set(0,0,0,0);U.uHid.value.set(A.i,(Z||A).i)}"""+a[l:]
r("const O=M.data,o0=f*256*M.h*4","const O=H.data,o0=f*256*M.h*4")
r("hid[i]=hb[i>>3]>>(7-(i&7))&1;g.setAttribute('aHid',new T.BufferAttribute(hid,1));","hid[i]=(hb[i>>3]>>(7-(i&7))&1)*3;g.setAttribute('aHid',out.hid=new T.BufferAttribute(hid,1));")
r('const hid=new Uint8Array(n)','const hid=new Uint16Array(n)')
# --- movements
r("// ---------- pose: sample one motion, or step between the two\nconst F=D.frames,NF=120,","""// ---------- the movements. t = place in the cycle, T = seconds per cycle, two = the other side does the same half a cycle later
const MV=[{id:'walk',zh:'走路',T:1.1,two:1,frames:D.frames,w:1.12,z:0},{id:'squat',zh:'深蹲',T:3.6,frames:SQ.frames,w:1.5,z:.12},
 {id:'lunge',zh:'弓箭步',T:7.2,two:1,file:1,w:1.75,z:.02},{id:'rdl',zh:'硬舉',T:4.4,file:1,grip:1,w:1.62,z:-.03,az:2.42},{id:'press',zh:'腿推',T:4,file:1,grip:1,w:2.4,z:-.12,y:.66,az:1.32},
 {id:'bsquat',zh:'背蹲',T:4.4,file:1,grip:1,w:1.75,z:-.02,az:.62},{id:'thrust',zh:'臀推',T:3.8,file:1,grip:1,w:1.9,z:.22,y:.45,az:1.15,k:.8},{id:'calf',zh:'提踵',T:3,file:1,w:1.2,z:.1,y:.96,az:2.2,k:1.12},
 {id:'legext',zh:'腿伸屈',T:3.8,file:1,grip:1,w:2.3,z:-.28,y:.66,az:1.1,k:.85},{id:'legcurl',zh:'腿彎舉',T:3.8,file:1,grip:1,w:2.5,z:.12,y:.6,az:2.05,k:.85},{id:'hipabd',zh:'髖外展',T:3.8,file:1,grip:1,w:2.2,z:-.25,y:.66,az:.55,k:.85},{id:'hipadd',zh:'髖內收',T:3.8,file:1,grip:1,w:2.2,z:-.2,y:.62,az:.22,el:.42,k:.85}];
const KIND=[['徒手',['walk','squat','lunge','calf']],['槓鈴',['bsquat','rdl','thrust']],['機械',['press','legext','legcurl','hipabd','hipadd']]],AIM={walk:'整條腿',squat:'大腿前側',lunge:'大腿前側、臀',calf:'小腿',bsquat:'大腿前側、臀',rdl:'大腿後側、臀',thrust:'臀',press:'大腿前側、臀',legext:'大腿前側',legcurl:'大腿後側',hipabd:'臀側面',hipadd:'大腿內側'};
MV.forEach((m,i)=>{m.i=i;m.t=0;m.rate=0});const mv=Object.fromEntries(MV.map(m=>[m.id,m]));mv.walk.t=.12;mv.walk.rate=1;
mv.walk.cloth=clothBlock(CLO,clothBuf,0,CLO.nw);mv.squat.cloth=clothBlock(CLO,clothBuf,CLO.nw,CLO.ns);
let A=mv.walk,Z=null,blend=0;
// the other movements arrive on their own after the page is up; asking for one early just moves it to the front
const get=m=>m.frames?Promise.resolve(m):m.wait||=(async()=>{const j=await fetch(m.id+'.json').then(r=>{if(!r.ok)throw Error(m.id);return r.json()});
  D.groups.forEach(g=>g[m.id]=j.act?.[g.key]||null);m.eq=j;m.frames=j.frames;return m})().catch(e=>{m.wait=null;throw e});
const dress=m=>m.cloth||!m.file?Promise.resolve(m):m.wear||=(async()=>{await get(m);const j=m.eq;if(!j.cloth)return m;const b=await fetch(m.id+'.bin').then(r=>{if(!r.ok)throw Error(m.id);return r.arrayBuffer()}),h=SKIN.hid,hb=new Uint8Array(b,...j.cloth.hid);for(let i=0;i<h.count;i++)if(hb[i>>3]>>(7-(i&7))&1)h.array[i]|=1<<m.i;h.needsUpdate=true;m.cloth=clothBlock(j.cloth,b,0,j.cloth.nf);return m})().catch(e=>{m.wear=null;throw e});

// ---------- pose: sample one motion, or step between two
const F=D.frames,""")
r("const x=mod(p)*NF,i=Math.floor(x)%NF,","const NF=F[0].length,x=mod(p)*NF,i=Math.floor(x)%NF,")
r("const dat=(g,S)=>S?g.squat:g.walk,","const dat=(g,m)=>g[m.id],")
i=a.index("function pose(){const P=blend<=0");j=a.index("const footL=F[")
a=a[:i]+"""function pose(){const P=!Z||blend<=0?sample(A.frames,A.t,PW):blend>=1?sample(Z.frames,Z.t,PS):mix(sample(A.frames,A.t,PW),sample(Z.frames,Z.t,PS),blend,PM);
  for(let b=0;b<NB;b++){const c=C0[b];U.uB.value[b].compose(P[b].p,P[b].q,one).multiply(m4.makeTranslation(-c.x,-c.y,-c.z))}
  const e=Z?ease(blend):0,bl=(a,b)=>a<0||b<0||(a>1.5)!==(b>1.5)?(e>.5?b:a):a+(b-a)*e;U.uGrip.value=(A.grip||0)*(1-ease(blend*2.2))*(Z||blend<=0?1:0)+(Z?.grip||0)*ease(blend*2.2-1.2);if(!Z)U.uGrip.value=A.grip||0;
  D.groups.forEach((g,k)=>{for(let s=0;s<2;s++){const f=m=>lvl(dat(g,m),m.t+(m.two?s*.5:0));U.uAct.value[(k+1)*2+s]=Z?bl(f(A),f(Z)):f(A)}})}
const share=m=>A===m?(Z?1-ease(blend):1):Z===m?ease(blend):0;
"""+a[j:]
r("m.material.opacity=(1-ease(blend))*(t<=at","m.material.opacity=share(mv.walk)*(t<=at")
r("let phase=.12,speed=1,rate=1,playing=!reduce","let speed=1,playing=!reduce")
r("let mode='walk',blend=0,sq=0,sqRate=0;const SQUAT_S=3.6;\nconst SPH=","let mode=mv.walk;const say=(m,p)=>SAY[m.id].find(z=>p<z[0])[1];\nconst SAY={squat:")
r("[1.01,'站穩，準備往下']];\nconst STRIDE_S=1.1;\nconst PH=[[","""[1.01,'站穩，準備往下']],
lunge:[[.03,'站穩，準備跨出'],[.13,'往前跨一大步'],[.23,'往下沉，前腿撐住重量'],[.265,'最低點，後膝快碰到地'],[.38,'前腳用力推回去'],[.47,'收腳站回來'],[.53,'站穩，換另一腳'],[.63,'往前跨一大步'],[.73,'往下沉，前腿撐住重量'],[.765,'最低點，後膝快碰到地'],[.88,'前腳用力推回去'],[.97,'收腳站回來'],[1.01,'站穩，換另一腳']],
rdl:[[.06,'站直，槓鈴貼著大腿'],[.44,'屁股往後推，槓鈴貼著腿往下'],[.54,'最低點，大腿後側拉到最長'],[.80,'臀部往前推，把身體帶起來'],[.90,'快站直，臀部收尾'],[1.01,'站直，槓鈴貼著大腿']],
press:[[.06,'腿快伸直，準備放下'],[.44,'慢慢放下，大腿前側煞住'],[.54,'最低點，膝蓋彎到最多'],[.88,'往上推，大腿前側最用力'],[1.01,'腿快伸直，膝蓋不鎖死']],
bsquat:[[.06,'站穩，槓鈴壓在上背'],[.44,'屁股往後往下坐，慢慢沉'],[.54,'最低點，大腿差不多水平'],[.80,'腳踩穩，往上站'],[.90,'快站直，臀部收尾'],[1.01,'站穩，槓鈴壓在上背']],
thrust:[[.05,'臀部在低處，上背靠著長椅'],[.38,'腳跟踩地，把臀部往上頂'],[.54,'最高點，身體拉成一直線'],[.92,'慢慢放下'],[1.01,'臀部在低處，準備再推']],
calf:[[.05,'腳跟低於踏階，小腿拉長'],[.34,'踮起腳跟'],[.48,'最高點，停一下'],[.90,'慢慢放下腳跟'],[1.01,'腳跟低於踏階，小腿拉長']],
legext:[[.05,'膝蓋彎著，小腿在滾墊後面'],[.38,'把小腿往前踢直'],[.52,'最高點，大腿前側最用力'],[.92,'慢慢放下'],[1.01,'膝蓋彎著，準備再踢']],
legcurl:[[.05,'腿伸直，腳踝勾住滾墊'],[.38,'把腳跟往屁股勾'],[.50,'彎到最多，大腿後側最用力'],[.92,'慢慢放回去'],[1.01,'腿快伸直，準備再勾']],
hipabd:[[.05,'膝蓋併攏，外側頂著墊子'],[.36,'兩腿往外打開'],[.50,'開到最大，臀部側面最用力'],[.92,'慢慢收回來'],[1.01,'膝蓋併攏，準備再開']],
hipadd:[[.05,'兩腿打開，內側頂著墊子'],[.36,'兩腿往內夾'],[.50,'夾到最緊，大腿內側最用力'],[.92,'慢慢打開'],[1.01,'兩腿打開，準備再夾']],
walk:[[""")
r("[1.01,'腿後側收力，準備落地']];","[1.01,'腿後側收力，準備落地']]};")
i=a.index("seg('mot','walk',v=>{");j=a.index("\n",i)
a=a[:i]+"""// all the movements on one sheet, grouped by equipment; the pill in the dock always names the current one
$('moves').innerHTML=KIND.map(([k,l])=>`<h3>${k}</h3><div>${l.map(i=>`<button data-v="${i}"><b>${mv[i].zh}</b><span>${AIM[i]}</span></button>`).join('')}</div>`).join('');
const sheet=o=>{const s=$('moves');if(o===s.classList.contains('on'))return;s.classList.toggle('on',o);s.inert=!o;$('mot').setAttribute('aria-expanded',o);if(o)$('about').hidden=true};$('moves').inert=true;
$('mot').onclick=()=>sheet(!$('moves').classList.contains('on'));addEventListener('pointerdown',e=>{if(!e.target.closest('#moves,#mot'))sheet(false)},true);addEventListener('keydown',e=>{if(e.key==='Escape')sheet(false)});
const setMot=v=>{$('motn').textContent=mv[v].zh;document.querySelectorAll('#moves button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===v))};setMot('walk');
$('moves').onclick=e=>{const b=e.target.closest('button');if(b){setMot(b.dataset.v);sheet(false);choose(b.dataset.v)}};
const choose=(v=>{const m=mv[v];if(m===mode){want=m;$('mot').classList.remove('wait');return}const go=async()=>{if(dressed){await dress(m);while(want===m&&dressed&&m.cloth&&!m.cloth.tex)await new Promise(r=>setTimeout(r,30))}else dress(m).catch(()=>{});if(want!==m)return;mode=m;$('mot').classList.remove('wait');if(!playing)toggle();cardText();if(view)goView(view)};want=m;$('mot').classList.add('wait');get(m).then(go).catch(()=>{if(want===m){$('mot').classList.remove('wait');want=mode;setMot(mode.id);$('now').innerHTML='這個動作沒載到，檢查網路後再點一次'}})});""".replace("catch(()=>{if(want===m){","catch(()=>{if(want===m){")+a[j:]
r("let dressed=false;","let dressed=false,want=mv.walk;")
r("const S=mode==='squat',w=dat(D.groups[sel],S),k=amp(w),y=a=>","const w=dat(D.groups[sel],mode),k=amp(w),y=a=>")
r("${W*(S?.46:.61)}","${W*({walk:.61,lunge:.5}[mode.id]||.46)}")
i=a.index("function srcText(w,S){");j=a.index("const[kind,who]=REF",i)
a=a[:i]+"""function srcText(w,m){const k=amp(w);if(!w)return`<b>還沒找到可用的公開資料</b><span>缺${m.zh}時的量測，所以先空著，不用猜的補。</span>`;if(w.why)return w.why;
  """+a[j:]
i=a.index("function cmpText(g){");j=a.index("function cardText(){",i)
a=a[:i]+"""function cmpText(g){const pk=m=>amp(g[m.id])==='pct'?g[m.id].m:amp(g[m.id])==='beat'?({主力:.4,輔助:.2,穩定:.1}[g[m.id].tier]||.01):0,o=MV.filter(m=>m!==mode&&m.frames&&pk(m)>0).sort((a,b)=>pk(b)-pk(a)).slice(0,4);return[mode,...o].sort((a,b)=>pk(b)-pk(a)).map(m=>{const d=g[m.id],k=amp(d),v=k==='pct'?Math.round(d.m):k==='tiny'?5:0,s=k==='pct'?v+'%':k==='tiny'?'很低':k==='beat'?'大小不明':'沒資料';
  return`<div class="${m===mode?'on':''}"><span>${m.zh}</span><u class="${k}"><i style="width:${v}%;background:${band(v)[2]}"></i></u><em>${s}</em></div>`}).join('')}
"""+a[j:]
r("const g=D.groups[sel],S=mode==='squat';document.querySelector('h1').textContent=S?'深蹲時的肌肉':'走路時的肌肉';","const g=D.groups[sel],m=mode;document.querySelector('h1').textContent=m.zh+'時的肌肉';")
r("(S?['站直','最低點','站直']:['腳跟著地','離地','再著地'])","({walk:['腳跟著地','離地','再著地'],lunge:['這腳跨出','換另一腳','再跨出'],press:['伸直','最低點','伸直'],thrust:['低處','最高點','低處'],calf:['腳跟低','踮到最高','腳跟低'],legext:['彎著','伸直','彎著'],legcurl:['伸直','彎到最多','伸直'],hipabd:['併攏','開到最大','併攏'],hipadd:['打開','夾到最緊','打開']}[m.id]||['站直','最低點','站直'])")
r("$('src').innerHTML=srcText(dat(g,S),S);","$('src').innerHTML=srcText(dat(g,m),m);");r("S?'一次深蹲的進度':'一步的進度'","m.zh+'一次的進度'")
i=a.index("const myPhase=()=>");j=a.index("plot.onpointerdown=",i)
a=a[:i]+"""const off=()=>mode.two&&selSide?.5:0,myPhase=()=>mod(mode.t+off()),seek=x=>{const m=mode;m.t=m===mv.walk?Math.max(0,Math.floor(m.t)+x-off()):mod(x-off());if(m===mv.walk)start=Math.floor(m.t*2)-9};
let wasOn=false;const scrub=e=>{const r=plot.getBoundingClientRect();seek(clamp((e.clientX-r.left)/r.width,0,.9999))};
"""+a[j:]
r("playing=false;rate=sqRate=0;icon();scrub(e)","playing=false;mode.rate=0;icon();scrub(e)")
r("if(playing)toggle();rate=sqRate=0;if(mode==='squat')sq=mod(sq+d);else phase=Math.max(0,phase+d)}};","if(playing)toggle();mode.rate=0;mode.t=mode===mv.walk?Math.max(0,mode.t+d):mod(mode.t+d)}};")
r("function ui(){const S=mode==='squat',p=myPhase(),w=dat(D.groups[sel],S),","function ui(){const S=!mode.two,p=myPhase(),w=dat(D.groups[sel],mode),")
r("const say=S?SPH.find(z=>sq<z[0])[1]:PH.find(z=>mod(phase)<z[0])[1],k=say+s+selSide+mode+sel;","const sy=say(mode,mod(mode.t)),k=sy+s+selSide+mode.id+sel;")
r("h=1.86*zoom/(free.h/innerHeight),S=mode==='squat',w=(S?1.5:1.12)*zoom/(free.w/innerWidth)","h=1.86*(k==='q'&&mode.k||1)*zoom/(free.h/innerHeight),m=mode,w=m.w*zoom/(free.w/innerWidth)")
r("const[az,el,zoom,ty]=VW[k],free=freeBox()","let[az,el,zoom,ty]=VW[k];if(k==='q'){az=mode.az||az;ty=mode.y||ty;el=mode.el||el}const free=freeBox()")
r("new T.Vector3(0,ty,S?.12:0)","new T.Vector3(0,ty,m.z)")
i=a.index("SKIN.x=to(SKIN.x,CLO.done<0?SKIN.to:0);");j=a.index("  for(const l of LAYERS){l.v+=",i)
a=a[:i]+"""SKIN.x=to(SKIN.x,worn()?SKIN.to:0);move(dt);
"""+a[j:]
r("function step(dt){","""// from one movement to the next: turn back if asked halfway, or finish the step first and then go on to the new one
function move(dt){const stop=m=>{m.rate*=Math.exp(-dt*14)};if(!Z&&mode!==A){Z=mode;blend=0;Z.rate=0;if(Z!==mv.walk)Z.t=0;first=PW[B.footL].p.y>PW[B.footR].p.y?'L':'R'}
  if(Z){const back=mode===A,q=mode===Z||back?1:1.8;blend=reduce?+!back:clamp(blend+(back?-1:1)*dt*q/1.25);if(blend>=1){A=Z;Z=null;blend=0}else if(blend<=0)Z=null}
  for(const m of MV){if(!Z&&m===A)m.rate+=((playing?speed:0)-m.rate)*(1-Math.exp(-dt*7));else stop(m);if(m.rate>1e-4)m.t=m===mv.walk?m.t+dt*m.rate/m.T:mod(m.t+dt*m.rate/m.T)}}
function step(dt){""")
r("gu.uZ.value=(phase*D.stride)%.5;drawPrints(phase);ui()}","gu.uZ.value=(mv.walk.t*D.stride)%.5;drawPrints(mv.walk.t);equip();ui()}")
i=a.index("pause(){playing=false;rate=sqRate=0;icon()},set(o){");j=a.index("};",a.index("get(){return{",i))
a=a[:i]+"MV,mv,get cur(){return[A.id,Z?.id,blend]},pause(){playing=false;MV.forEach(m=>m.rate=0);icon()},async show(id,t){const m=mv[id];await get(m);await dress(m);mode=want=m;A=m;Z=null;blend=0;m.t=t;setMot(id);cardText()}"+a[a.index("};",a.index("get(){return{",i)):]
r("  requestAnimationFrame(frame)}\n","  requestAnimationFrame(frame)}\nsetTimeout(async()=>{for(const m of MV)await get(m).catch(()=>{});cardText()},1200);\n")
# --- equipment
r("// ---------- interaction state\n",open('equip.js').read()+"\n// ---------- interaction state\n")
r("U.uDay.value=d?1:0;","U.uDay.value=d?1:0;EQ.paint(d);")
# --- the card and the legend stand on the dock, however many rows it takes
r("let VT,VN;\n","let VT,VN;\nnew ResizeObserver(()=>{const v=Math.round(innerHeight-$('dock').getBoundingClientRect().top)+'px';if(document.body.style.getPropertyValue('--dk')===v)return;document.body.style.setProperty('--dk',v);size();if(view)goView(view)}).observe($('dock'));\n")
# --- until a muscle has been tapped, the card shows the hardest-working one of the movement
r("let dressed=false,","let chosen=0;const lead=m=>{if(chosen)return;let b=-1,v=0;D.groups.forEach((g,i)=>{const d=g[m.id];if(d?.m>v&&d.tier!=='穩定'){v=d.m;b=i}});if(b>=0){sel=b;selSide=0;U.uSel.value=b+1}};let dressed=false,")
r("if(!playing)toggle();cardText();if(view)goView(view)};want=m;","if(!playing)toggle();lead(m);cardText();if(view)goView(view)};want=m;")
r("if(n&&n[1]>1)pick(","if(n&&n[1]>1)chosen=1,pick(")
# --- card: measured size with guessed timing (est), or only a tier
r("$('now').innerHTML=S?say:`<b>左腿：</b>${say}`","$('now').innerHTML=mode===mv.walk?`<b>左腿：</b>${sy}`:sy")
r("K==='pct'?s+'<small> %</small>'","K==='pct'?(w.est?'<small>約 </small>':'')+s+'<small> %</small>'")
r("K==='beat'?'只知道時機':'沒有資料';$('pct')","K==='beat'?w.tier||'只知道時機':'沒有資料';$('pct')")
r("K==='beat'?(w.flat?'，幾乎不變':'，大小不明')","K==='beat'?(w.flat?'，幾乎不變':w.tier?'，推論':'，大小不明')")
r("k==='beat'?'大小不明':'沒資料';","k==='beat'?d.tier||'大小不明':'沒資料';")
r("the same muscle in both movements","the same muscle in every movement")
r("會什麼" if 0 else "<p>走路、深蹲和每一塊肌肉都用同一把尺：現在用了這塊肌肉全力的幾 %。所以兩個動作可以直接比，兩塊肌肉也可以比誰比較接近自己的極限。</p>","<p>每個動作、每一塊肌肉都用同一把尺：現在用了這塊肌肉全力的幾 %。兩塊肌肉可以比誰比較接近自己的極限。</p>")
r("<p>斜線會跟著變亮的，是只知道什麼時候用力、沒有可靠大小的肌肉。斜線不動的是完全沒有資料。</p>","<p>斜線會跟著變亮的，是知道它有出力、但沒有可靠大小的肌肉。斜線不動的是完全沒有資料。</p>")
r("<h2>來源</h2>","""<h2>走路、深蹲以外的十個動作</h2>
<p>姿勢是我們做的，不是量真人：固定住該固定的地方（腳踩地、手握槓、背靠墊），再照一般教法決定彎多少。硬舉是羅馬尼亞硬舉；背蹲的重心一直在腳掌上方；提踵是徒手站在踏階上。</p>
<p>「約幾 %」的大小來自論文，取各研究的中位數；什麼時候變高、變低，是照動作推估。論文給的多是平均值，走路和深蹲用的是最高點，所以這十個動作的數字會偏低，跨動作比只能看大概。寫「推論」的沒有找到量測，只依解剖作用分成主力、輔助、穩定。</p>
<details><summary>每個動作的數字來自哪裡</summary><ol>
<li>弓箭步：${L_('https://doi.org/10.1589/jpts.30.642','Khaiyat 與 Norris（2018）')}，12 人徒手；臀部另用 ${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC6350668/','Macadam 與 Feser（2019）')}和 ${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC7727410/','Moore 等人（2020）')}。</li>
<li>背蹲：${L_('https://doi.org/10.1155/2017/9084725','Yavuz 與 Erdag（2017）')}、${L_('https://doi.org/10.3390/ijerph192013480','Park 等人（2022）')}、${L_('https://doi.org/10.3389/fphys.2025.1727141','Bozkurt 等人')}；臀大肌另用 ${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC7039033/','Neto 等人的回顧（2020）')}。</li>
<li>硬舉：${L_('https://doi.org/10.70252/ZAOJ6139','Dicus 等人（2023）')}、${L_('https://doi.org/10.26603/001c.172559','Yona 等人（2026）')}，重量都偏輕；小肌群取自 ${L_('https://doi.org/10.1371/journal.pone.0229507','硬舉回顧（2020）')}和 ${L_('https://doi.org/10.3390/ijerph17124306','核心肌群回顧（2020）')}。</li>
<li>臀推：${L_('https://doi.org/10.1123/jab.2014-0301','Contreras 等人（2015）')}、${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC6544005/','Neto 等人的回顧（2019）')}；豎脊肌取自核心肌群回顧，是最大重量時的值。</li>
<li>提踵：${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC5380866/','Cibulka 等人（2017）')}、${L_('https://doi.org/10.1177/1941738111416911','Mullaney 等人（2011）')}、${L_('https://doi.org/10.1519/jsc.0b013e31824435cf','Hébert-Losier 等人（2012）')}，都是徒手。</li>
<li>腿推：${L_('https://doi.org/10.3390/ijerph17134626','Martín-Fuentes 等人的回顧（2020）')}，各研究差距很大。</li>
<li>腿伸屈：${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC3537465/','Jakobsen 等人（2012）')}；股直肌另用 ${L_('https://doi.org/10.3390/jfmk9010022','Adeel 等人的回顧（2024）')}。</li>
<li>腿彎舉：${L_('https://doi.org/10.3390/ijerph18168733','Llurda-Almuzara 等人的回顧（2021）')}、${L_('https://doi.org/10.1371/journal.pone.0245838','Hirose 等人（2021）')}；半腱肌和半膜肌只有${L_('https://doi.org/10.1186/s13102-026-01910-7','核磁共振研究')}，不能換算成幾 %。</li>
<li>髖外展：${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC6088126/','Bishop 等人（2018）')}、${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC4595911/','Macadam 等人的回顧（2015）')}、Moore 等人（2020）；一部分是側躺抬腿量的。</li>
<li>髖內收：${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC5455186/','Krommes 等人（2017）')}，量的是用膝蓋夾球，不是夾腿機。</li></ol></details>
<p>槓鈴照標準尺寸：槓長 2.2 公尺、槓片直徑 45 公分。機器照常見的樣子畫，不是某一台的實際尺寸。</p>
<h2>來源</h2>""")
r("照這兩個動作一格一格算重力","照每個動作一格一格算重力")
open(S+'/app.js','w').write(a);h=open('v10/before/index.html').read()
def rh(o,n):
    global h;assert h.count(o)==1,(h.count(o),o[:80]);h=h.replace(o,n)
rh('bottom:calc(112px + env(safe-area-inset-bottom));padding:11px 16px 9px','bottom:calc(var(--dk,162px) + 8px);padding:10px 16px 8px');rh('#en,#side{font-size:12px}','#en{display:none}#side{font-size:12px}');rh('bottom:calc(92px + env(safe-area-inset-bottom));width:260px','bottom:calc(var(--dk,65px) + 27px);width:260px')
rh('#card{position:fixed;right:var(--x);top:50%;transform:translateY(-50%);','#card{position:fixed;right:var(--x);bottom:calc(var(--dk,65px) + 126px);')
rh('@media(max-width:760px){','@media(min-width:761px) and (max-height:820px){#src span{display:none}#plot{height:60px}#pct{font-size:42px;margin-top:2px}#pct.txt{font-size:28px}#card{padding:14px 18px 12px}#cmp{margin-top:8px}#src{margin-top:8px}}\n@media(max-width:760px){')
rh('</em>只知道時機</b>','</em>大小不明</b>');rh('會走路和深蹲的 3D 骨骼肌肉人體原型，兩個動作可以切換','會走路、深蹲、弓箭步、硬舉和腿推的 3D 骨骼肌肉人體原型，五個動作可以切換')
rh('同一塊肌肉在兩個動作的最高點','同一塊肌肉最用力的幾個動作')
rh('#cmp div{display:grid;grid-template-columns:30px 1fr 56px;','#cmp div{display:grid;grid-template-columns:42px 1fr 56px;')
rh('#cmp{grid-column:1/3;display:flex;gap:16px;margin:4px 0 0;font-size:12px}#cmp div{flex:1;grid-template-columns:26px 1fr auto;gap:6px}','#cmp{grid-column:1/3;display:flex;gap:8px;margin:4px 0 0;font-size:12px}#cmp div{flex:1;grid-template-columns:1fr;gap:3px;line-height:1.25}#cmp em{text-align:left}#cmp u{height:5px}')
rh('<div class="seg" id="mot"><button data-v="walk">走路</button><button data-v="squat">深蹲</button></div>','<button id="mot" aria-expanded="false" aria-controls="moves" aria-label="選動作"><b id="motn">走路</b><svg class="i" viewBox="0 0 24 24"><path d="M7 14.5l5-5 5 5"/></svg></button>')
rh('<div id="about" hidden></div>','<div id="moves" role="group" aria-label="動作"></div>\n<div id="about" hidden></div>')
rh('#look{position:fixed;left:50%;top:calc(16px','#mot{display:flex;align-items:center;gap:6px;height:44px;padding:0 13px 0 19px;border-radius:99px;background:var(--hot);color:var(--onhot);box-shadow:inset 0 1px #fff3,0 6px 20px #0003;transition:transform .35s cubic-bezier(.3,2.2,.5,1)}#mot b{font-weight:700;min-width:3em;text-align:center;white-space:nowrap}#mot svg{width:18px;height:18px;stroke-width:2.4;transition:transform .35s cubic-bezier(.3,1.6,.5,1)}#mot[aria-expanded=true] svg{transform:rotate(180deg)}#mot:active{transform:scale(.94)}#mot.wait svg{animation:hop .7s ease-in-out infinite alternate}@keyframes hop{to{transform:translateY(-4px)}}\n#moves{position:fixed;left:50%;bottom:calc(var(--dk,65px) + 14px);width:min(640px,calc(100vw - 24px));max-height:calc(100dvh - var(--dk,65px) - 90px);overflow:auto;box-sizing:border-box;padding:18px 20px 20px;border-radius:20px;background:var(--card);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);box-shadow:inset 0 1px var(--edge),0 14px 44px #0006;z-index:4;transform:translateX(-50%) translateY(16px) scale(.96);transform-origin:50% 100%;opacity:0;visibility:hidden;transition:transform .42s cubic-bezier(.3,1.5,.5,1),opacity .18s,visibility .18s}#moves.on{transform:translateX(-50%);opacity:1;visibility:visible}\n#moves h3{margin:14px 0 6px 12px;font-size:13px;font-weight:500;color:var(--dim)}#moves h3:first-child{margin-top:0}#moves div{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}#moves button{display:block;text-align:left;padding:9px 12px;border-radius:14px;transition:background .2s,transform .35s cubic-bezier(.3,2.2,.5,1)}#moves button b{display:block;font-weight:700;font-size:16px;line-height:1.35}#moves button span{display:block;font-size:12.5px;line-height:1.35;color:var(--dim)}#moves button:active{transform:scale(.95)}@media(hover:hover){#moves button:hover{background:var(--well)}}#moves button[aria-pressed=true]{background:var(--hot);color:var(--onhot)}#moves button[aria-pressed=true] span{color:inherit}\n#look{position:fixed;left:50%;top:calc(16px')
rh('#t{width:128px}','#t{width:142px}');rh(' h1{font-size:19px}',' #mot{height:42px;padding:0 10px 0 15px;font-size:15px}#moves{padding:14px 10px 12px}#moves h3{margin:10px 0 3px 10px}#moves div{grid-template-columns:repeat(3,1fr);gap:2px}#moves button{padding:7px 10px}#moves button b{font-size:15px}#moves button span{font-size:12px}\n h1{font-size:19px}')
rh('會走路、深蹲、弓箭步、硬舉和腿推的 3D 骨骼肌肉人體原型，五個動作可以切換','3D 骨骼肌肉人體原型，十二個腿部動作可以切換，看每塊肌肉用了多少力')
open(S+'/index.html','w').write(h);print('ok',len(a))
