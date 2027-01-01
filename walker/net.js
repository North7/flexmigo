// The sixth picture, 網格: one even net of quads over the whole body, with the working muscles coloured in on it.
// Nothing of this is fetched before it is first chosen. The net (net.bin, made by tools/net/) is a surface wrapped round the visible muscles and bones; it carries the same bones,
// hand and hip corrections as the flesh, so every movement and both bodies use the same one. Its material is the ordinary flesh material with a few lines exchanged here; the other five pictures never see them.
const pair=(s,a,b)=>{const n=s.split(a).length-1;if(n!==1)throw Error(`net: ${n} x ${a.slice(0,50)}`);return s.replace(a,()=>b)},all=(s,a,b)=>{if(!s.includes(a))throw Error('net: 0 x '+a.slice(0,50));return s.replaceAll(a,b)};

// a cell's lines lie where u or v is a whole number; they are a fixed part of a cell wide, never thinner than half a pixel. From far away they turn into an even tone
const WIRE=`varying vec3 vO;varying vec2 vG;uniform float uNet;
vec3 wire(vec3 hot,float act,float fc,float li,float px,float dk){float ot=max(vO.y,vO.z),ow=vO.x-ot,oe=max(length(vec2(dFdx(ow),dFdy(ow))),1e-5);if(vO.x>0.&&ot>0.)act*=smoothstep(.1,1.1*px,ow/oe)*smoothstep(.0005,.004,ow);
 vec2 g=vec2(length(vec2(dFdx(vG.x),dFdy(vG.x))),length(vec2(dFdx(vG.y),dFdy(vG.y))))+1e-5;float far=smoothstep(.24,.54,max(g.x,g.y));
 vec2 w=clamp(.030/g,.30*px,.95*px),d=abs(fract(vG+.5)-.5)/g,q=1.-smoothstep(w-.5,w+.6,d);q*=mix(vec2(1.),w*2./vec2(px),smoothstep(.5,.3,w/px)*.3);float l=mix(max(q.x,q.y),.26,far),rim=pow(1.-fc,2.1),up=li*li;
 vec3 f=mix(vec3(.011,.011,.0115)+vec3(.045)*up*up+vec3(.55,.55,.545)*rim+vec3(.14)*smoothstep(.80,1.,li)*rim,vec3(.87,.855,.825)*mix(.70,1.,li)-vec3(.44)*rim,dk),c=mix(vec3(.60,.60,.59)*mix(.45,1.,li)+vec3(.45)*rim,vec3(.30,.29,.27),dk);
 f=mix(f,hot*mix(mix(.34,.66,li),1.,dk)+hot*rim*.70*(1.-dk),act);c=mix(c,mix(hot*mix(.95,1.2,li)+.14,hot*.55,dk),act);return mix(f,c,l);}
`,DIS='if(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>=uNet)discard;\n';

export async function make({FX,patch,head,uNet}){
  const{T,D}=FX,NB=D.names.length,neut=D.names.findIndex(n=>n?.[0]==='Left tibialis anterior');
  const r=await fetch('net.bin');if(!r.ok)throw Error('net.bin '+r.status);
  const buf=await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),hl=new DataView(buf).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,hl))),rest=()=>new Promise(f=>setTimeout(f));let due=performance.now()+6;const breathe=()=>performance.now()<due?null:rest().then(()=>{due=performance.now()+6});   // six thousandths of a second at a time, so nothing on the page stands still
  let at=4+hl;const X={};
  for(const[k,n,c,b]of H.s){const o=new Int32Array(n*c);for(let j=0;j<c;j++){const B=new Uint8Array(buf,at,n*b);at+=n*b;let v=0;
      for(let i=0;i<n;i++){let z=B[i];if(b>1)z|=B[n+i]<<8;if(b>2)z|=B[2*n+i]<<16;v=b>1?v+(z>>>1^-(z&1)):v+z&255;o[i*c+j]=v}await breathe()}
    X[k]=o;}
  // one point of the net is used by several cells and, on a border, by several muscles: R[i] is the point, o how much of it belongs to this muscle and to the two next to it
  const N=H.N,R=new Uint32Array(N);{let v=0,p=0;for(let i=0;i<N;i++){const d=X.r[i]-p&255;p=X.r[i];v+=d;R[i]=v}}
  const lab=H.names.map(n=>n==null?NB:D.names.findIndex(x=>x?.[0]===n));if(lab.some(i=>i<0))throw Error('net: a muscle is missing');
  const g=new T.BufferGeometry,put=(k,a,z,nm)=>g.setAttribute(k,new T.BufferAttribute(a,z,nm)),P=new Int16Array(N*4),Q=new Int8Array(N*4),J=new Uint8Array(N*4),W=new Uint8Array(N*4),A=new Uint8Array(N*4),B=new Uint8Array(N*4),F=new Int16Array(N*4),C=new Uint8Array(N*4),O=new Uint16Array(N*4),G=new Uint16Array(N*4);
  for(let i=0;i<N;i++){const s=R[i],a=i*4;for(let q=0;q<3;q++){P[a+q]=X.p[s*3+q];F[a+q]=X.f[s*3+q];O[a+q]=X.o[i*3+q]*16;C[a+q]=150}
    let x=X.n[s*2]/1023,y=X.n[s*2+1]/1023;const z=1-Math.abs(x)-Math.abs(y);if(z<0){const t=x;x=(1-Math.abs(y))*(t>=0?1:-1);y=(1-Math.abs(t))*(y>=0?1:-1)}const l=127/Math.hypot(x,y,z);Q[a]=Math.round(x*l);Q[a+1]=Math.round(y*l);Q[a+2]=Math.round(z*l);
    for(let q=0;q<4;q++){J[a+q]=X.j[s*4+q];W[a+q]=X.w[s*4+q];A[a+q]=X.g[s*4+q];B[a+q]=X.h[s*4+q]}
    const id=lab[X.l[i]];F[a+3]=X.b[s];C[a+3]=D.names[id]?.[1]??0;G[a]=X.u[i]&1;G[a+1]=X.u[i]>>1;G[a+2]=id;if((i&8191)===8191)await breathe()}
  const IL=(k,a,z,o,nm,b=new T.InterleavedBuffer(a,4))=>g.setAttribute(k,new T.InterleavedBufferAttribute(b,z,o,nm));
  IL('position',P,3,0);IL('normal',Q,3,0,true);put('aJ',J,4);put('aW',W,4,true);put('aFg',A,4,true);put('aFh',B,4,true);put('aC',C,4);put('aO',O,4,true);put('aG',G,4);{const b=new T.InterleavedBuffer(F,4);IL('aF',F,3,0,false,b);IL('aBl',F,1,3,false,b)}
  const I=new Uint32Array(H.T*3);for(let i=0;i<H.T;i++){const a=X.t0[i];I[i*3]=a;I[i*3+1]=a+X.t1[i];I[i*3+2]=a+X.t2[i]}await breathe();g.setIndex(new T.BufferAttribute(I,1));

  // body=1: the net; 0: the plain head, which brings its own grid
  const cut={value:-.5,li:1},V=(v,body)=>{
    v=pair(v,'attribute vec3 aF;','attribute vec4 aG;attribute vec4 aO;varying vec3 vO;varying vec2 vG;attribute vec3 aF;');v=all(v,'vRest=position*1e-4;',`vO=${body?'aO.xyz*(65535./64000.)':'vec3(1.,0.,0.)'};vG=aG.xy${body?'*.5':''};vRest=position*1e-4;`);
    if(body){v=pair(v,'attribute float aBelly;attribute float aId;attribute float aTuck;',`attribute float aBl;const float aTuck=0.;\n#define aBelly (aBl/255.)\n#define aId ${neut}.\n`);
      // it bends like plain flesh; only the colour asks which muscle this is. From the wrist down it was wrapped round the skin's hand, so it follows that one
      v=all(v,'vAx=texelFetch(uAx,ivec2(int(aId+.5),0),0);','vAx=texelFetch(uAx,ivec2(int(aG.z+.5),0),0);');v=all(v,'vId=aId;','vId=aG.z;');
      v=pair(v,`||p.y<.72)return;float own=step(${NB}.5,aId+.6);`,'||p.y<.72)return;float own=1.;');v=pair(v,`if(G<=0.||aId<${NB}.-.2)`,'if(G<=0.)');v=pair(v,`bool sk=aId>${NB}.-.2;`,'bool sk=true;')}
    // while it dissolves in over the muscles it lies a hair in front of them
    return pair(v,'#include <project_vertex>',`#include <project_vertex>\nif(uNet<1.){vec4 q=projectionMatrix*vec4(mvPosition.xy,mvPosition.z+.012,1.);gl_Position.z=q.z/q.w*gl_Position.w;}`).replace('void main() {','uniform float uNet;void main() {')};
  const LI='abs(dot(normalize(vNormal),normalize(vViewPosition))),smoothstep(-.35,.8,nl),max(uVp.z,1.),uDay)';
  const Fr=(f,kind)=>{f=pair(f,'void main() {',WIRE+'void main() {\n'+DIS+'if(vO.x<max(vO.y,vO.z)-.0015)discard;\n');
    for(const c of['lights_fragment_begin','lights_fragment_maps','lights_fragment_end','aomap_fragment'])f=pair(f,`#include <${c}>`,'');   // the colour is worked out below; no lamp is asked
    const a=f.indexOf(' edge=smoothstep(.06,.42,e/16.);}'),b=f.lastIndexOf('{vec2 q=gl_FragCoord.xy-vec2(uVp.x,0.)',a);if(a<0||b<0)throw Error('net: no edge');f=f.slice(0,b)+f.slice(a+33);
    if(kind==='bone')return pair(f,'outgoingLight=mix(outgoingLight,flat_,uToon);}',`outgoingLight=wire(vec3(1.),0.,${LI};}`);
    f=pair(f,'clamp(thr*1.5-.12,','clamp(.45,');
    return pair(f,' outgoingLight=mix(outgoingLight,flat_,uToon);outgoingLight*=1.-edge*seam*(1.-uToon)*(1.-uLook)*(1.-uSkin);}',`if(vAx.w>3.5)outgoingLight=wire(vec3(1.),0.,${LI};else outgoingLight=wire(flat_/(1.+fibre*.34*(1.-bare))*(vSel>.5?1.12:1.),max(smoothstep(.13,.22,k),smoothstep(.02,.16,vS)),${LI};}`)};
  const dress=(m,kind,body,frag=1)=>{patch(m,cut,kind);const was=m.onBeforeCompile;m.onBeforeCompile=(s,r)=>{was(s,r);s.uniforms.uNet=uNet;s.vertexShader=V(s.vertexShader,body);if(frag)s.fragmentShader=Fr(s.fragmentShader,kind)};m.customProgramCacheKey=()=>'net'+kind+body;return m};
  const m=new T.Mesh(g,dress(new T.MeshStandardMaterial({side:T.DoubleSide}),'flesh',1));m.customDepthMaterial=dress(new T.MeshDepthMaterial({side:T.DoubleSide}),'depth',1,0);
  const hg=head.geometry.clone(),hp=hg.attributes.position,w=97,h=65,arc=new Float32Array(h),hG=new Float32Array(w*h*4);for(let j=1;j<h;j++)arc[j]=arc[j-1]+Math.hypot(hp.getY(j*w)-hp.getY(j*w-w),hp.getZ(j*w)-hp.getZ(j*w-w));
  for(let i=0;i<w*h;i++){hG[i*4]=(i%w)/96*64;hG[i*4+1]=arc[i/w|0]/arc[h-1]*50}hg.setAttribute('aG',new T.BufferAttribute(hG,4));
  const hd=new T.Mesh(hg,dress(new T.MeshStandardMaterial,'bone',0));
  for(const o of[m,hd]){o.castShadow=o.receiveShadow=true;o.frustumCulled=false;o.visible=false;FX.scene.add(o)}hd.customDepthMaterial=head.customDepthMaterial;
  return[m,hd]}
