# real cloth: replaces the painted folds with shapes from the cloth simulation (cloth.bin)
import json
def apply(a):
    META=open('v9/cloth.meta').read()
    def r(o,n,c=1):
        nonlocal a;assert a.count(o)==c,(a.count(o),o[:110]);a=a.replace(o,n)
    r("return r.arrayBuffer()}),T.MeshoptDecoder.ready])","return r.arrayBuffer()}),fetch('cloth.bin').then(r=>{if(!r.ok)throw Error('cloth');return r.arrayBuffer()}),T.MeshoptDecoder.ready])")
    r("let D,SQ,bin,skinBuf;","let D,SQ,bin,skinBuf,clothBuf;");r("[D,SQ,bin,skinBuf]=","[D,SQ,bin,skinBuf,clothBuf]=")
    r("uSkin:{value:0},","uSkin:{value:0},uClo:{value:null},uCa:{value:new T.Vector4},uCb:{value:new T.Vector4},")
    # vertex: rest point + what the simulation adds, then the bones
    i=a.index("   const OFF=w==='tee'?");j=a.index("   // the shade in the armpit belongs to a hanging arm")
    a=a[:i]+"""   if(w!=='skin')s.vertexShader=s.vertexShader.replace(BEGIN,BEGIN+`\\n{vec3 o=vec3(0.),m=vec3(0.);float c=0.;
    if(uCb.x<1.){cloth(int(uCa.x),(1.-uCa.z)*(1.-uCb.x),o,m,c);cloth(int(uCa.y),uCa.z*(1.-uCb.x),o,m,c);}
    if(uCb.x>0.){cloth(int(uCb.y),(1.-uCb.w)*uCb.x,o,m,c);cloth(int(uCb.z),uCb.w*uCb.x,o,m,c);}
    vNr=m;vFold=c;vRim=aRim;transformed=(skinM()*vec4(vRest+o,1.)).xyz;}`).replaceAll('(mat3(skinM())*normal)','(mat3(skinM())*vNr)');
   else s.vertexShader=s.vertexShader.replace(BEGIN,BEGIN+'\\nvHid=aHid;');
"""+a[j:]
    r("s.vertexShader=(w!=='skin'?NOISE+NECK+FOLD:'')+(BEND?'varying vec3 vNr;varying vec3 vBend;':'')+","s.vertexShader=(w!=='skin'?CLOTHV:'attribute float aHid;varying float vHid;')+(BEND?'varying vec3 vNr;varying vec3 vBend;':'')+")
    r("vN2=normalize(mat3(viewMatrix)*(mat3(skinM())*normal));vP2","vN2=normalize(mat3(viewMatrix)*(mat3(skinM())*${w==='skin'?'normal':'vNr'}));vP2") if "vN2=normalize(mat3(viewMatrix)*(mat3(skinM())*normal));vP2=-mvPosition.xyz;'+UP" not in a else r("'#include <project_vertex>\\nvN2=normalize(mat3(viewMatrix)*(mat3(skinM())*normal));vP2=-mvPosition.xyz;'+UP","'#include <project_vertex>\\nvN2=normalize(mat3(viewMatrix)*(mat3(skinM())*'+(w==='skin'?'normal':'vNr')+'));vP2=-mvPosition.xyz;'+UP")
    # fragment: no cutting any more, the garment has its own edge
    r("(w==='skin'?(wear[2]?'':RELIEF):wear[2]?'':FOLD)+'void main() {'","(w==='skin'?'varying float vHid;'+(wear[2]?'':RELIEF):'varying vec3 vNr;varying float vFold;varying float vRim;')+'void main() {'")
    r("E=w==='tee'?TEE:w==='shorts'?SHORTS:'1.';","E=w==='skin'?'1.':'vRim';")
    r("CUT+`float hem=${E};if(hem<${w!=='skin'&&wear[2]?'fwidth(hem)':'0.'})discard;\\n`","CUT+(w==='skin'?'if(vHid>.5&&uLook<.5)discard;float hem=1.;\\n':`float hem=${E};${wear[2]?'if(hem<fwidth(hem))discard;':''}\\n`)")
    r("CLOTHF.replace('FOLDH',w==='tee'?'foldT(vRest,normalize(vNr),vTint.g,vCl)':'foldS(vRest,normalize(vNr),vCl)').replace(","CLOTHF.replace(")
    r("wear[1]==='tee'?'.038':'.033'","wear[1]==='tee'?'(.034+.12*uCb.x*(1.-uCb.x))':'.031'")
    i=a.index("const CLOTHF=`");j=a.index("function patch(m,cut,kind)")
    a=a[:i]+"""// ---------- cloth: every fold comes from a simulation of a cotton tee and shorts on this body; here only the knit, the seams and the light are drawn
const CLOTHV=`precision highp isampler2DArray;uniform isampler2DArray uClo;uniform vec4 uCa;uniform vec4 uCb;attribute float aRim;varying vec3 vNr;varying float vFold;varying float vRim;
void cloth(int l,float k,inout vec3 o,inout vec3 m,inout float c){ivec4 q=texelFetch(uClo,ivec3(gl_VertexID&255,gl_VertexID>>8,l),0);o+=vec3(q.xyz>>2)*k*4e-5;c+=float((q.x&3)*16+(q.y&3)*4+(q.z&3))/63.*k;
 vec2 e=vec2(float(q.w>>8),float((q.w<<24)>>24))/127.;vec3 n=vec3(e,1.-abs(e.x)-abs(e.y));float t=max(-n.z,0.);n.x+=n.x>=0.?-t:t;n.y+=n.y>=0.?-t:t;m+=normalize(n)*k;}
`;
const CLOTHF=`{vec3 n=normalize(vN2),v=normalize(vP2);if(!gl_FrontFacing)n=-n;
 float px=length(fwidth(vRest))*900.,knit=(vn(vRest*vec3(900.,520.,900.))-.5)*(1.-smoothstep(.5,1.6,px)),cav=smoothstep(.05,.62,vFold),w0=HEMW,st=smoothstep(w0-.0012,w0-.0002,hem)-smoothstep(w0+.0002,w0+.0014,hem);
 float ao=mix(smoothstep(.05,.92,vTint.r),1.,vUp)*mix(.62,1.,cav),fr=1.-max(dot(n,v),0.);
 // a doubled hem stands up a hair and is pressed down along the stitch
 vec3 sx=dFdx(vP2),sy=dFdy(vP2),r1=cross(sy,n),r2=cross(n,sx);float dt=dot(sx,r1),fh=.0007*(1.-smoothstep(w0-.002,w0+.001,hem))-.0004*st+knit*.00016;n=normalize(abs(dt)*n-sign(dt)*(dFdx(fh)*r1+dFdy(fh)*r2));
 float heather=vn(vRest*vec3(150.,420.,150.))-.5;vec3 base=CLOTH*(1.+knit*.22+heather*.13);base*=1.-.16*st;base*=mix(.86,1.,smoothstep(0.,.002,hem));
 // woven cotton is matt: a clear key light from the front right, a weak one from the back left, and the sky
 vec3 l1=normalize(vec3(.62,.60,.50)),up=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);float d1=clamp((dot(n,l1)+.12)/1.12,0.,1.),d2=clamp(dot(n,normalize(vec3(-.85,.15,.25))),0.,1.),h=dot(n,up)*.5+.5;
 vec3 li=vec3(1.02,1.,.96)*d1*mix(.86,.80,uDay)*mix(.75,1.,ao)+vec3(.80,.90,1.)*d2*.16*ao+mix(mix(vec3(.20,.185,.18),vec3(.36,.345,.33),uDay),mix(vec3(.36,.37,.40),vec3(.55,.56,.58),uDay),h)*ao;
 vec3 c=base*li*mix(.95,1.02,cav)+base*pow(fr,2.2)*mix(.10,-.20,uDay);if(!gl_FrontFacing)c=mix(base*mix(.30,.62,uDay),c*.9,smoothstep(.10,.15,hem));
 outgoingLight=c;float a=mix(1.,.05+pow(fr,2.)*.45,uLook);diffuseColor.a=min(a,1.)*uSkin;}
#include <opaque_fragment>`;
"""+a[j:]
    r(".replace('CLOTH',w==='tee'?",".replace('HEMW',w==='tee'?'.016':'.020').replace('CLOTH',w==='tee'?")
    # old fold maths and the old cut lines are gone
    i=a.index("const TEE='");a=a[:i]+a[a.index("\n",i)+1:]
    # skin mesh: hidden flag; clothes get their own mesh
    r("const cut={value:-9},add=(mt,k)=>{const q=new T.Mesh(g,mt);q.frustumCulled=false;q.renderOrder=k;q.visible=false;scene.add(q);return q};\n  // shorts and tee are the same surface pushed outwards in the shader, so they bend exactly with the skin",
      "const hid=new Uint8Array(n),hb=new Uint8Array(clothBuf,CLO.hid[0],CLO.hid[1]);for(let i=0;i<n;i++)hid[i]=hb[i>>3]>>(7-(i&7))&1;g.setAttribute('aHid',new T.BufferAttribute(hid,1));const G=[g,...clothGeo(g)];\n  const cut={value:-9},add=(mt,k,i)=>{const q=new T.Mesh(G[i],mt);q.frustumCulled=false;q.renderOrder=k;q.visible=false;scene.add(q);return q};")
    r("cut,name+'pre'),4+i*2))","cut,name+'pre'),4+i*2,i))");r("cut,name),5+i*2))});","cut,name),5+i*2,i))});")
    r("// ---------- skin and clothes: soft surfaces computed around the muscles and bones above, with the plain head.","""// ---------- the clothes: one mesh, and for each moment of each movement the shape the simulation gave it
const CLO="""+META+""";
function clothGeo(){const M=CLO,B=new Uint8Array(clothBuf),n=M.count,dec=k=>{const[o,l,st]=M[k],t=new Uint8Array(n*st);T.MeshoptDecoder.decodeVertexBuffer(t,n,st,B.subarray(o,o+l));return t};
  const p=new T.InterleavedBuffer(new Int16Array(dec('p').buffer),4),J=dec('j'),W=dec('w'),c=new Uint8Array(n*4),[o,l,m]=M.i,ib=new Uint8Array(m*4);T.MeshoptDecoder.decodeIndexBuffer(ib,m,4,B.subarray(o,o+l));const ix=new Uint32Array(ib.buffer),rim=new Float32Array(n);
  for(let i=0;i<n;i++){let arm=0;for(let q=0;q<4;q++)if([8,9,10,11,17,18,19,20].includes(J[i*4+q]))arm+=W[i*4+q];c[i*4]=235;c[i*4+1]=Math.min(255,arm);rim[i]=p.array[i*4+3]*1e-4}
  Object.assign(M,{P:p.array,J,W,ix,b:Array.from({length:Math.ceil(M.k*3/60)},(_,i)=>new Int8Array(dec('b'+i).buffer)),c:new Int8Array(dec('c').buffer),cs:M.c[2],done:0,h:Math.ceil(n/256)});M.data=new Int16Array(256*M.h*4*(M.nw+M.ns));
  const at={position:new T.InterleavedBufferAttribute(p,3,0),aId:new T.BufferAttribute(new Float32Array(n).fill(NN-1),1),aBelly:new T.BufferAttribute(new Float32Array(n).fill(1),1),aC:new T.BufferAttribute(c,4),aJ:new T.BufferAttribute(J,4),aW:new T.BufferAttribute(W,4,true),aRim:new T.BufferAttribute(rim,1),normal:new T.BufferAttribute(new Int8Array(n*4),4,true)};
  return[[0,M.shorts],[M.shorts,m-M.shorts]].map(([s,k])=>{const g=new T.BufferGeometry();for(const q in at)g.setAttribute(q,at[q]);g.setIndex(new T.BufferAttribute(ix.subarray(s,s+k),1));return g})}
// unpack one moment: add up the moving shapes, stand the cloth on the posed bones, take its normals there and turn them back
function clothFrame(f){const M=CLO,n=M.count,K=M.k,R=M.R||=new Float32Array(n*3),X=M.X||=new Float32Array(n*3),N=M.N||=new Float32Array(n*3),Z=M.Z||=new Float32Array(n),Q=M.Q||=new Float32Array(NB*12),co=M.co[f],cc=M.cc[f];R.fill(0);N.fill(0);
  for(let i=0;i<n;i++){let x=0,y=0,z=0;for(let k=0;k<K;k++){const j=k*3,b=M.b[j/60|0],e=i*(b.length/n)+j%60,w=co[k];x+=b[e]*w;y+=b[e+1]*w;z+=b[e+2]*w}R[i*3]=x;R[i*3+1]=y;R[i*3+2]=z;let s=M.c[i*M.cs]/127;for(let k=0;k<M.kc;k++)s+=M.c[i*M.cs+1+k]*cc[k];Z[i]=clamp(s)}
  const S=f>=M.nw,P=sample(S?SQ.frames:F,S?(f-M.nw)/M.ns:f/M.nw,M.ps||=newPose());for(let b=0;b<NB;b++){const c=C0[b],e=m4.compose(P[b].p,P[b].q,one).multiply(new T.Matrix4().makeTranslation(-c.x,-c.y,-c.z)).elements;for(let r=0;r<3;r++)for(let q=0;q<4;q++)Q[b*12+r*4+q]=e[q*4+r]}
  const B=new Float32Array(12),blend=i=>{B.fill(0);for(let q=0;q<4;q++){const w=M.W[i*4+q]/255;if(w){const b=M.J[i*4+q]*12;for(let t=0;t<12;t++)B[t]+=Q[b+t]*w}}};
  for(let i=0;i<n;i++){blend(i);const x=M.P[i*4]*1e-4+R[i*3],y=M.P[i*4+1]*1e-4+R[i*3+1],z=M.P[i*4+2]*1e-4+R[i*3+2];for(let r=0;r<3;r++)X[i*3+r]=B[r*4]*x+B[r*4+1]*y+B[r*4+2]*z+B[r*4+3]}
  const ix=M.ix;for(let t=0;t<ix.length;t+=3){const a=ix[t]*3,b=ix[t+1]*3,c=ix[t+2]*3,ux=X[b]-X[a],uy=X[b+1]-X[a+1],uz=X[b+2]-X[a+2],vx=X[c]-X[a],vy=X[c+1]-X[a+1],vz=X[c+2]-X[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const q of[a,b,c]){N[q]+=x;N[q+1]+=y;N[q+2]+=z}}
  const O=M.data,o0=f*256*M.h*4,rd=Math.round;for(let i=0;i<n;i++){blend(i);const a=N[i*3],b=N[i*3+1],c=N[i*3+2];let x=B[0]*a+B[4]*b+B[8]*c,y=B[1]*a+B[5]*b+B[9]*c,z=B[2]*a+B[6]*b+B[10]*c;const s=Math.abs(x)+Math.abs(y)+Math.abs(z)||1;x/=s;y/=s;if(z<0){const t=x;x=(1-Math.abs(y))*(t<0?-1:1);y=(1-Math.abs(t))*(y<0?-1:1)}
    const o=o0+i*4,g=rd(Z[i]*63);O[o]=rd(R[i*3]*25000)<<2|g>>4;O[o+1]=rd(R[i*3+1]*25000)<<2|g>>2&3;O[o+2]=rd(R[i*3+2]*25000)<<2|g&3;O[o+3]=rd(x*127)<<8|rd(y*127)&255}}
// a few moments at a time, so the page never stalls; the skin fades in once they are all there
function clothWork(ms){const M=CLO;if(M.done<0)return;const t=performance.now(),all=M.nw+M.ns;while(M.done<all&&performance.now()-t<ms)clothFrame(M.done++);
  if(M.done===all){const x=U.uClo.value=new T.DataArrayTexture(M.data,256,M.h,all);x.format=T.RGBAIntegerFormat;x.type=T.ShortType;x.internalFormat='RGBA16I';x.needsUpdate=true;M.done=-1;M.b=M.R=M.X=M.N=M.Z=null}}
function clothPose(){const M=CLO,w=mod(phase)*M.nw,s=mod(sq)*M.ns,i=Math.floor(w),j=Math.floor(s);U.uCa.value.set(i%M.nw,(i+1)%M.nw,w-i,0);U.uCb.value.set(ease(blend),M.nw+j%M.ns,M.nw+(j+1)%M.ns,s-j)}

// ---------- skin and clothes: soft surfaces computed around the muscles and bones above, with the plain head.""")
    r("ctl.update();pose();","ctl.update();pose();clothPose();clothWork(SKIN.to>.5?30:6);")
    r("out.mesh[0].customDepthMaterial=patch(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking}),cut,'depth');","out.mesh.forEach((q,i)=>{q.customDepthMaterial=patch(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:i?T.DoubleSide:T.FrontSide}),cut,i?'clothdepth':'depth')});")
    r("SKIN.mesh[0].castShadow=sk>.6;","for(const q of SKIN.mesh)q.castShadow=sk>.6;")
    r("  if(kind==='bone')f=f.replace('#include <color_fragment>',`{vec3 c=pow","  if(kind==='clothdepth')s.vertexShader=CLOTHV+s.vertexShader.replace(BEGIN,BEGIN+`\\n{vec3 o=vec3(0.),m=vec3(0.);float c=0.;cloth(int(uCa.x),1.-uCb.x,o,m,c);if(uCb.x>0.)cloth(int(uCb.y),uCb.x,o,m,c);transformed=(skinM()*vec4(vRest+o,1.)).xyz;}`);\n  if(kind==='bone')f=f.replace('#include <color_fragment>',`{vec3 c=pow")
    r("SKIN.x=to(SKIN.x,SKIN.to);","SKIN.x=to(SKIN.x,CLO.done<0?SKIN.to:0);")
    # the depth pass and the colour pass are different programs: a hair of slack, so rounding cannot punch pinholes while two movements blend
    r("new T.MeshBasicMaterial({colorWrite:false,transparent:true,side,forceSinglePass:true})","new T.MeshBasicMaterial({colorWrite:false,transparent:true,side,forceSinglePass:true,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:8})")
    return a
