# builds research/test-bsquat/app.js from the product's app.js (which is only read): adds the solver's skin and clothes as a second way to dress the back squat
T='$FLEXMIGO/research/test-bsquat/';s=open('$FLEXMIGO/walker/app.js').read()
def rep(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
rep("U={uB:{value:","U={uSoft:{value:0},uSk:{value:null},uB:{value:")
rep("mat4 skinM(){","uniform float uSoft;\nmat4 lbs(){return uB[int(aJ.x+.5)]*aW.x+uB[int(aJ.y+.5)]*aW.y+uB[int(aJ.z+.5)]*aW.z+uB[int(aJ.w+.5)]*aW.w;}\nmat4 skinM(){")
# clothes: the solver's garment is stood on the plain bones
rep("void cloth(highp isampler2DArray","mat4 skC(){return uSoft>.5?lbs():skinM();}\nvoid cloth(highp isampler2DArray") if s.find("const CLOTHV")>0 else 0
s=s.replace("transformed=(skinM()*vec4(vRest+o,1.)).xyz;","transformed=(skC()*vec4(vRest+o,1.)).xyz;")
rep("'(mat3(skinM())*vNr)')","'(mat3(skC())*vNr)')");rep("'(mat3(skinM())*'+(sk?'nor()':'vNr')+')'","'(mat3('+(sk?'skinM':'skC')+'())*'+(sk?'nor()':'vNr')+')'")
# CLOTHV is put before HEAD in the shader, so skC only declares there and is defined after skinM
rep("mat4 skC(){return uSoft>.5?lbs():skinM();}\nvoid cloth(","void cloth(");rep(" return m-A*a-B*b+(a+b)*N;}"," return m-A*a-B*b+(a+b)*N;}\nmat4 skC(){return uSoft>.5?lbs():skinM();}")
# skin: position and direction of every point come from the solver
SOFT="""
  if(/^(skin|skinpre|depth)$/.test(kind)){s.vertexShader=s.vertexShader.replace('void main() {',`uniform highp isampler2DArray uSk;${kind==='depth'||1?'uniform vec4 uCa;':''}
vec3 gSoft=vec3(0.,1.,0.);vec3 un8(int w){vec2 e=vec2(float(w>>8),float((w<<24)>>24))/127.;vec3 n=vec3(e,1.-abs(e.x)-abs(e.y));float t=max(-n.z,0.);n.x+=n.x>=0.?-t:t;n.y+=n.y>=0.?-t:t;return normalize(n);}
void main() {`).replace('transformed=squash(transformed);',`if(uSoft>.5){ivec2 q=ivec2(gl_VertexID&255,gl_VertexID>>8);ivec4 a=texelFetch(uSk,ivec3(q,int(uCa.x)),0),b=texelFetch(uSk,ivec3(q,int(uCa.y)),0);mat4 m=lbs();transformed=(m*vec4(position*1e-4+mix(vec3(a.xyz),vec3(b.xyz),uCa.z)*2e-5,1.)).xyz;gSoft=normalize(mat3(m)*mix(un8(a.w),un8(b.w),uCa.z));}else transformed=squash(transformed);`);
   if(kind==='skin')s.vertexShader=s.vertexShader.replace('vN2=normalize(mat3(viewMatrix)*norH())','vN2=normalize(mat3(viewMatrix)*(uSoft>.5?gSoft:norH()))');}
"""
a="  if(kind==='shell'){s.vertexShader='varying float vWeb;";rep(a,SOFT.strip('\n')+"\n"+a)
JS=r"""
// ---------- the solver's skin and clothes (research only): offsets from the plain bones at the moments the solver was read out
const mkSolv=async(dir,fem,id)=>{const J=u=>fetch(u).then(r=>r.json()),A8=u=>fetch(u).then(r=>r.arrayBuffer()),[bm,bb,mm,mb]=await Promise.all([J(dir+'base.json'),A8(dir+'base.bin'),J(dir+id+'.json'),A8(dir+id+'.bin')]),PO=mm.pose||null;
  // a movement worked out on a corrected pose brings that pose along (and how far her hands move from it)
  const own=v=>[v.frames,v.eq.bar,FEM.lift?.[id],FEM.lift?.[id+'Up'],FEM.grip?.[id]],put=(v,q)=>{v.frames=q[0];v.eq.bar=q[1];if(FEM.lift){FEM.lift[id]=q[2];FEM.lift[id+'Up']=q[3];(FEM.grip||={})[id]=q[4]}},mine=PO&&[PO.frames,PO.bar,PO.lift,PO.up,PO.grip];
  const dec=(buf,e,n,t)=>{const o=new Uint8Array(n*e[2]);T.MeshoptDecoder.decodeVertexBuffer(o,n,e[2],new Uint8Array(buf,e[0],e[1]));return t?new t(o.buffer):o};
  // the woman brings her own garments (cut from her body); the man wears the ones the page has
  let n=CLO.count,P=CLO.P,CJ=CLO.J,CW=CLO.W,ix=CLO.ix,geo=null;
  if(fem){await FEM.load0();n=bm.clothCount;const p=new T.InterleavedBuffer(dec(bb,bm.gp,n,Int16Array),4);P=p.array;CJ=dec(bb,bm.gj,n);CW=dec(bb,bm.gw,n);const ib=new Uint8Array(bm.gi[2]*4);T.MeshoptDecoder.decodeIndexBuffer(ib,bm.gi[2],4,new Uint8Array(bb,bm.gi[0],bm.gi[1]));ix=new Uint32Array(ib.buffer);
    const c=new Uint8Array(n*4),rim=new Float32Array(n);for(let i=0;i<n;i++){let a=0;for(let q=0;q<4;q++)if([8,9,10,11,17,18,19,20].includes(CJ[i*4+q]))a+=CW[i*4+q];c[i*4]=235;c[i*4+1]=Math.min(255,a);rim[i]=P[i*4+3]*1e-4}
    const at={position:new T.InterleavedBufferAttribute(p,3,0),aId:new T.BufferAttribute(new Float32Array(n).fill(NN-1),1),aBelly:new T.BufferAttribute(new Float32Array(n).fill(1),1),aC:new T.BufferAttribute(c,4),aJ:new T.BufferAttribute(CJ,4),aW:new T.BufferAttribute(CW,4,true),aRim:new T.BufferAttribute(rim,1),normal:new T.BufferAttribute(new Int8Array(n*4),4,true)};
    geo=[[0,bm.shorts],[bm.shorts,ix.length-bm.shorts]].map(([a,k])=>{const g=new T.BufferGeometry();for(const q in at)g.setAttribute(q,at[q]);g.setIndex(new T.BufferAttribute(ix.subarray(a,a+k),1));return g})}
  const sg=SKIN.mesh[0].geometry,sn=bm.skinCount,sp=sg.attributes.position,SP=new Float32Array(sn*3);for(let i=0;i<sn;i++){SP[i*3]=sp.getX(i);SP[i*3+1]=sp.getY(i);SP[i*3+2]=sp.getZ(i)}
  const mpb=dec(bb,bm.map,sn),mi=new Uint16Array(sn*3),mw=new Float32Array(sn*3);for(let i=0;i<sn;i++){const o=i*bm.map[2];for(let q=0;q<3;q++)mi[i*3+q]=mpb[o+q*2]|mpb[o+q*2+1]<<8;const a=mpb[o+6]/255,b=mpb[o+7]/255;mw[i*3]=1-a-b;mw[i*3+1]=a;mw[i*3+2]=b}
  const SJ=dec(bb,bm.sj,sn),SW=dec(bb,bm.sw,sn),wOld=mkSolv.w||=[sg.attributes.aJ,sg.attributes.aW],wNew=[new T.BufferAttribute(SJ,4),new T.BufferAttribute(SW,4,true)];
  const CP=new Float32Array(n*3);for(let i=0;i<n;i++)for(let q=0;q<3;q++)CP[i*3+q]=P[i*4+q];
  const mk=(m,o)=>({...o,k:m.k,kc:m.kc||0,nf:m.nf,tk:mm.tk,co:m.co,cc:m.cc,nb:m.count,b:Array.from({length:Math.ceil(m.k*3/60)},(_,i)=>dec(mb,m['b'+i],m.count,Int8Array)),c:m.c&&dec(mb,m.c,m.count,Int8Array),cs:m.c?.[2],done:0,tex:null,data:null,ms:0});
  const cloth=mk(mm.cloth,{n,P:CP,J:CJ,W:CW,ix,u:12500,pack:1}),skin=mk(mm.skin,{n:sn,P:SP,J:SJ,W:SW,ix:sg.index.array,u:50000,mi,mw});for(const H of[cloth,skin])H.h=Math.ceil(H.n/256);
  const ps=newPose(),Q=new Float32Array(NB*12);
  if(!U.uSk.value){const d=new T.DataArrayTexture(new Int16Array(4),1,1,1);d.format=T.RGBAIntegerFormat;d.type=T.ShortType;d.internalFormat='RGBA16I';d.needsUpdate=true;U.uSk.value=d}
  // one moment: add up the moving shapes, stand them on the bones, take the normals there and turn them back
  function frame(v,H,f){const t0=performance.now(),n=H.n,nb=H.nb,K=H.k,co=H.co[f],r=H.r||=new Float32Array(nb*3),R=H.R||=(H.mi?new Float32Array(n*3):r),X=H.X||=new Float32Array(n*3),N=H.N||=new Float32Array(n*3),B=H.B||=new Float32Array(n*9);H.data||=new Int16Array(256*H.h*4*H.nf);r.fill(0);N.fill(0);
    for(let k=0;k<K;k++){const j=k*3,b=H.b[j/60|0],st=b.length/nb,w=co[k];for(let i=0,e=j%60,o=0;i<nb;i++,e+=st,o+=3){r[o]+=b[e]*w;r[o+1]+=b[e+1]*w;r[o+2]+=b[e+2]*w}}
    if(H.mi)for(let i=0,o=0;i<n;i++,o+=3){const a=H.mi[o]*3,b=H.mi[o+1]*3,c=H.mi[o+2]*3,x=H.mw[o],y=H.mw[o+1],z=H.mw[o+2];R[o]=r[a]*x+r[b]*y+r[c]*z;R[o+1]=r[a+1]*x+r[b+1]*y+r[c+1]*z;R[o+2]=r[a+2]*x+r[b+2]*y+r[c+2]*z}
    const p=ps,was=mine&&!S.on&&own(v);if(was)put(v,mine);if(fem){const a=A,z=Z,b=blend,t=v.t;A=v;Z=null;blend=0;v.t=H.tk[f];sample(v.frames,v.t,p);FEM.pose(p);A=a;Z=z;blend=b;v.t=t}else sample(v.frames,H.tk[f],p);if(was)put(v,was);for(let b=0;b<NB;b++){const c=C0[b],e=m4.compose(p[b].p,p[b].q,fem?FEM.S[b]:one).multiply(new T.Matrix4().makeTranslation(-c.x,-c.y,-c.z)).elements;for(let y=0;y<3;y++)for(let x=0;x<4;x++)Q[b*12+y*4+x]=e[x*4+y]}
    for(let i=0,o=0;i<n;i++,o+=3){let a0=0,a1=0,a2=0,a3=0,b0=0,b1=0,b2=0,b3=0,c0=0,c1=0,c2=0,c3=0;for(let q=0;q<4;q++){const w=H.W[i*4+q]/255;if(w){const e=H.J[i*4+q]*12;a0+=Q[e]*w;a1+=Q[e+1]*w;a2+=Q[e+2]*w;a3+=Q[e+3]*w;b0+=Q[e+4]*w;b1+=Q[e+5]*w;b2+=Q[e+6]*w;b3+=Q[e+7]*w;c0+=Q[e+8]*w;c1+=Q[e+9]*w;c2+=Q[e+10]*w;c3+=Q[e+11]*w}}
      const x=H.P[o]*1e-4+R[o],y=H.P[o+1]*1e-4+R[o+1],z=H.P[o+2]*1e-4+R[o+2];X[o]=a0*x+a1*y+a2*z+a3;X[o+1]=b0*x+b1*y+b2*z+b3;X[o+2]=c0*x+c1*y+c2*z+c3;const g=i*9;B[g]=a0;B[g+1]=a1;B[g+2]=a2;B[g+3]=b0;B[g+4]=b1;B[g+5]=b2;B[g+6]=c0;B[g+7]=c1;B[g+8]=c2}
    const ix=H.ix;for(let t=0;t<ix.length;t+=3){const a=ix[t]*3,b=ix[t+1]*3,c=ix[t+2]*3,ux=X[b]-X[a],uy=X[b+1]-X[a+1],uz=X[b+2]-X[a+2],vx=X[c]-X[a],vy=X[c+1]-X[a+1],vz=X[c+2]-X[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;N[a]+=x;N[a+1]+=y;N[a+2]+=z;N[b]+=x;N[b+1]+=y;N[b+2]+=z;N[c]+=x;N[c+1]+=y;N[c+2]+=z}
    const O=H.data,o0=f*256*H.h*4,rd=Math.round,cc=H.cc?.[f];for(let i=0,o=0;i<n;i++,o+=3){const g=i*9,a=N[o],b=N[o+1],c=N[o+2];let x=B[g]*a+B[g+3]*b+B[g+6]*c,y=B[g+1]*a+B[g+4]*b+B[g+7]*c,z=B[g+2]*a+B[g+5]*b+B[g+8]*c;const s=Math.abs(x)+Math.abs(y)+Math.abs(z)||1;x/=s;y/=s;if(z<0){const t=x;x=(1-Math.abs(y))*(t<0?-1:1);y=(1-Math.abs(t))*(y<0?-1:1)}
      const d=o0+i*4;O[d+3]=rd(x*127)<<8|rd(y*127)&255;if(H.pack){let s=H.c[i*H.cs]/127;for(let k=0;k<H.kc;k++)s+=H.c[i*H.cs+1+k]*cc[k];const g=rd(clamp(s)*63);O[d]=rd(R[o]*H.u)<<2|g>>4;O[d+1]=rd(R[o+1]*H.u)<<2|g>>2&3;O[d+2]=rd(R[o+2]*H.u)<<2|g&3}else for(let q=0;q<3;q++)O[d+q]=Math.max(-32767,Math.min(32767,rd(R[o+q]*H.u)))}
    H.ms+=performance.now()-t0}
  const S={cloth,skin,geo,on:false,old:null,SKIN,longest:0,ready:()=>!!(cloth.tex&&skin.tex),
    work(ms){const v=mv[id];if(!v.frames||S.ready())return;const t=performance.now();for(const H of[skin,cloth]){if(H.tex)continue;while(H.done<H.nf){if(performance.now()-t>=ms)return;const a=performance.now();frame(v,H,H.done++);S.longest=Math.max(S.longest,performance.now()-a)}
      const x=H.tex=new T.DataArrayTexture(H.data,256,H.h,H.nf);x.format=T.RGBAIntegerFormat;x.type=T.ShortType;x.internalFormat='RGBA16I';x.needsUpdate=true;S.bytes=(S.bytes||0)+H.data.byteLength;H.data=null;x.onUpdate=()=>{x.image.data=null;x.onUpdate=null}}},
    set(on){const v=mv[id];if(on&&!S.ready()||!v.cloth)return false;S.old||={cloth:v.cloth,hb:v.hb};if(mine&&on!==S.on){if(on){S.was=own(v);put(v,mine)}else put(v,S.was)}S.on=on;v.cloth=on?cloth:S.old.cloth;v.hb=on?new Uint8Array(S.old.hb?.length||8266+4):S.old.hb;['aJ','aW'].forEach((k,i)=>sg.setAttribute(k,(on?wNew:wOld)[i]));U.uSk.value=skin.tex;U.uSoft.value=+on;hidOf=[];mkSolv.g||=[1,2].map(i=>SKIN.mesh[i].geometry);[1,2].forEach(i=>{SKIN.mesh[i].geometry=SKIN.pre[i].geometry=on&&geo?geo[i-1]:mkSolv.g[i-1]});return true}};
  return S};
// for checks: where her joints are at moment t of a movement
window.herAt=(id,t)=>{const v=mv[id],p=newPose(),a=A,z=Z,b=blend,o=v.t;A=v;Z=null;blend=0;v.t=t;sample(v.frames,t,p);FEM.pose(p);A=a;Z=z;blend=b;v.t=o;return p.map(q=>[...q.p.toArray(),...q.q.toArray()])};window.FEMX=FEM;
const SOLVK={},SOLVL=[];window.SOLVER=(sex,id)=>SOLVK[sex+id]||=mkSolv(`${sex?'newf':'new'}/${id}/`,!!sex,id).then(k=>(SOLVL.unshift(k),k));

"""
a="// ---------- ground: half-metre marks";rep(a,"//@SOFT\n"+a);
# it needs the movements to exist, so it goes in after them
i=s.index("setTimeout(async()=>{for(const m of MV)await get(m)");s=s.replace("//@SOFT\n","");i=s.index("setTimeout(async()=>{for(const m of MV)await get(m)");s=s[:i]+JS.lstrip('\n')+s[i:]
rep("setTimeout(async()=>{for(const m of MV)await get(m).catch(()=>{});cardText()},1200);","")
rep("ctl.update();pose();clothPose();","SOLVL.find(k=>!k.ready())?.work(14);ctl.update();pose();clothPose();")
# her: the body's shape files are loaded without switching to her, and the skin under the solver's clothes is all there
rep("  async load(){const[j,buf]=await","  async load0(){if(!this.geo)await this.load()},\n  async load(){const[j,buf]=await")
rep("if(uFem<.5?(vHid","if(uSoft<.5&&(uFem<.5?(vHid");rep("abs(vPf.x))),dLeg(vPf,vTint.g))>.006))discard;","abs(vPf.x))),dLeg(vPf,vTint.g))>.006)))discard;")
rep("return`uniform float uFem;varying vec3 vPf;","return`uniform float uFem;uniform float uSoft;varying vec3 vPf;")
rep("if(FEM.geo){const f=FEM.on;for(const i of[1,2])","if(FEM.geo){const f=FEM.on&&!U.uSoft.value;for(const i of[1,2])")
# her palms stay on one spot of the bar, elbows give way (same step as her() in fem_pose.py)
rep("if(Math.abs(e)>1e-4)this.stand(P,e,this.lift[(k>.5?Z:A).id+'Up']||0);","const gx=this.grip?.[(k>.5?Z:A).id]||0;if(Math.abs(e)>1e-4||gx)this.stand(P,e,this.lift[(k>.5?Z:A).id+'Up']||0,gx*(Z?Math.abs(2*k-1):1),gx);")
rep("stand(P,e,up=0){","stand(P,e,up=0,gw=0,gx=0){");rep("addScaledVector(n,e),d=T_.clone()","addScaledVector(n,e);if(gx){const h=o+3,i=+(o===17),q=this.xf.clone().copy(this.G[i]).sub(C0[h]).multiplyScalar(this.S[h].x).applyQuaternion(P[h].q);T_.x+=((i?-gx:gx)-W.x-q.x)*gw/gx}const d=T_.clone()")
rep("async show(id,t){","async load(id){await get(mv[id]);await dress(mv[id])},async show(id,t){")
open(T+'app.js','w').write(s);print('test app.js',len(s))
