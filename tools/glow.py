# last step of bm.sh: working muscles light up and glow in the solid (and see-through) look. The illustration and the skin stay as they were.
import sys
F=sys.argv[1]+'/app.js';a=open(F).read()
def r(o,n,c=1):
    global a;assert a.count(o)==c,(a.count(o),o[:120]);a=a.replace(o,n)
# one brightness curve for the surface and for the halo: share of full strength -> 0..1, full light from about 65 %
HOT='pow(min(vA*1.5,1.),1.15)'
r("hot=pow(min(vA*1.7,1.),1.15)*smoothstep(.05,.6,vBelly)*(1.-uSkin);","hr="+HOT+"*(1.-uSkin),hot=hr*smoothstep(.05,.6,vBelly);")
r("uCut:cut});","uCut:cut});")
# surface: fibres carry the light, brightest where they run together into the tendon; deep orange -> orange -> gold with effort
r(".replace('#include <emissivemap_fragment>',`totalEmissiveRadiance+=uHot*hot*pow(vTint.r,1.8)*mix(mix(.20,.05,uDay),mix(.34,.10,uDay),uLook);`);",""".replace('#include <emissivemap_fragment>',`
    vec4 fr2=texelFetch(uAx,ivec2(int(vId+.5),2),0),cn=texelFetch(uAx,ivec2(int(vId+.5),1),0);float s1=max(length(fr2.xyz),.002);vec3 e1=fr2.xyz/s1,e2=cross(vAx.xyz,e1);
    // go round the muscle's own middle line: strands stay lengthwise and close up where the muscle narrows into its tendon
    vec2 pq=vec2(dot(vRest,e1)-cn.z,(dot(vRest,e2)-cn.w)/fr2.w)+(vec2(vn(vRest*22.),vn(vRest*22.+7.))-.5)*s1*.16;float rr=length(pq),rk=smoothstep(.40*s1,1.15*s1,rr);pq/=max(rr,1e-5);
    vec3 q1=vec3(pq*s1*330.,al*5.),q2=vec3(pq*s1*820.+9.,al*9.);
    vec2 w0=fwidth(pq);float wd=min(length(w0),1.),g1=1.-smoothstep(.45,1.4,wd*s1*330.),g2=1.-smoothstep(.45,1.4,wd*s1*820.),t1=1.-abs(vn(q1)*2.-1.),t2=1.-abs(vn(q2)*2.-1.);
    float thr=mix(.34,smoothstep(.66,.98,t1),g1*rk)*(.45+.55*vn(vec3(pq*s1*90.,al*14.)))*.95+mix(.24,smoothstep(.70,1.,t2),g2*rk)*.42,face=abs(dot(normal,normalize(vViewPosition))),endz=exp(-pow((vBelly-.24)/.15,2.));
    float el=hr*max(smoothstep(.05,.6,vBelly),endz*.9),eh=el*(.24+thr*.80+endz*.42),lit=el*(.10+thr*1.15+endz*.45)*mix(.28,1.,smoothstep(.05,.75,face)),seam=mix(.40,.88,smoothstep(.06,.35,el));
    diffuseColor.rgb*=mix(1.,mix(.15,.50,uDay),smoothstep(.05,.7,el));
    totalEmissiveRadiance+=heat(eh)*lit*mix(.18,1.,smoothstep(.10,.95,cav))*mix(GLOWN,GLOWD,uDay);`);""")
r("const NOISE=`","const HEAT=`vec3 heat(float e){return mix(mix(vec3(.62,.060,.006),vec3(1.,.225,.018),smoothstep(.05,.48,e)),vec3(1.,.56,.105),smoothstep(.50,1.15,e));}\\n`;\nconst NOISE=HEAT+`uniform highp sampler2D uAx;")
r("f=FH+`void main(){${CUT}float i=vId+1.;","f=FH+`void main(){${CUT}float i=vId+1.;")
r("AX=new Float32Array(NN*8)","AX=new Float32Array(NN*12)");r("new T.DataTexture(AX,NN,2,","new T.DataTexture(AX,NN,3,")
# each muscle's middle line, width and flatness, so strands can run round it
r("AX.set([...v,SHEATH.test(D.names[k]?.[0])?1:0],k*4)}","AX.set([...v,SHEATH.test(D.names[k]?.[0])?1:0],k*4);{const M=q=>[A*q[0]+d*q[1]+e*q[2],d*q[0]+B_*q[1]+f*q[2],e*q[0]+f*q[1]+C*q[2]],dt=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],off=q=>{const g=dt(q,v),w=q.map((t,i)=>t-g*v[i]),l=Math.hypot(...w)||1;return w.map(t=>t/l)};let u=off([.7,.2,.6]);for(let i=0;i<24;i++)u=off(M(u));const w=[v[1]*u[2]-v[2]*u[1],v[2]*u[0]-v[0]*u[2],v[0]*u[1]-v[1]*u[0]],s=Math.sqrt(Math.max(dt(u,M(u)),1e-9)),z2=Math.sqrt(Math.max(dt(w,M(w)),1e-10)),ce=[x*1e-4,y*1e-4,z*1e-4],sm=s*1e-4;AX[(NN+k)*4+2]=dt(ce,u);AX[(NN+k)*4+3]=dt(ce,w);AX.set([u[0]*sm,u[1]*sm,u[2]*sm,Math.max(z2/s,.08)],(NN*2+k)*4)}}")
r("smoothstep(.12,1.,cav)),smoothstep(.05,.8,hot));","smoothstep(.12,1.,cav)),smoothstep(.12,.7,hot));")
r('<p>斜線會跟著變亮的，','<p>「實體」和「透視」裡，越用力越亮，顏色由深橘到金黃。亮絲和光暈是畫出來的效果，不是量到的東西；要看精確大小請用「圖解」。</p>\n<p>斜線會跟著變亮的，')
r("outgoingLight=mix(outgoingLight,flat_,uToon);}\n#include <opaque_fragment>`;\nconst TBONE","outgoingLight=mix(outgoingLight,flat_,uToon);outgoingLight*=1.-edge*seam*(1.-uToon)*(1.-uLook)*(1.-uSkin);}\n#include <opaque_fragment>`;\nconst TBONE")
r('function drawIds(){','function drawIds(cam_=cam){');r('R.clear();R.render(pickScene,cam);R.setRenderTarget(null);R.setClearColor(cc,ca);','R.clear();R.render(pickScene,cam_);R.setRenderTarget(null);R.setClearColor(cc,ca);')
# halo source: the same muscles drawn once more, small, only their light; everything in front of them blocks it
r("  // the skin is drawn as if 2.5 cm nearer","""  if(kind==='glow')f=FH+HEAT+`void main(){${CUT}float hr="""+HOT+"""*(1.-uSkin),b=max(smoothstep(.05,.6,vBelly),exp(-pow((vBelly-.24)/.15,2.))),e=hr*b;if(uLook>.5&&vId>=0.&&e<.03&&vHas+vRel>=0.&&FLESHY)discard;gl_FragColor=vec4(heat(e)*pow(e,1.35),1.);}`.replace('FLESHY',cut.li?'true':'false');
  // the skin is drawn as if 2.5 cm nearer""")
r("const cut={value:-.5},kind=li?'flesh':'bone';","const cut={value:-.5,li},kind=li?'flesh':'bone';")
r("m.customProgramCacheKey=()=>kind;","m.customProgramCacheKey=()=>kind+(kind==='glow'&&cut.li?1:0);")
r("LAYERS.push({cut,ink,mesh:m,pick:q,","LAYERS.push({cut,ink,glow:patch(new T.MeshBasicMaterial({side:T.DoubleSide}),cut,'glow'),mesh:m,pick:q,")
r("return{mesh,solid,fade,pick:","return{mesh,solid,fade,glow:patch(new T.MeshBasicMaterial,cut,'glow'),pick:")
r("G[k].visible=false;scene.add(G[k])}","G[k].visible=false;G[k].traverse(o=>o.layers.enable(1));scene.add(G[k])}")
r("function draw(){setLook(","""// ---------- the halo: light of the working muscles, blurred at a few small sizes and laid over the finished picture
const GL=(()=>{const o={type:T.HalfFloatType,depthBuffer:false,generateMipmaps:false},src=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,generateMipmaps:false}),dn=Array.from({length:4},()=>new T.WebGLRenderTarget(4,4,o)),up=Array.from({length:3},()=>new T.WebGLRenderTarget(4,4,o)),black=new T.MeshBasicMaterial({color:0}),qs=new T.Scene,qc=new T.OrthographicCamera(-1,1,1,-1,0,1);
  const mk=(f,u,x)=>new T.ShaderMaterial({uniforms:u,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 v;uniform sampler2D a;uniform vec2 p;'+f,depthTest:false,depthWrite:false,...x}),U2=()=>({a:{value:null},b:{value:null},p:{value:new T.Vector2},k:{value:0},day:{value:0}});
  const D_=mk('void main(){gl_FragColor=(texture2D(a,v)*4.+texture2D(a,v+p)+texture2D(a,v-p)+texture2D(a,v+vec2(p.x,-p.y))+texture2D(a,v-vec2(p.x,-p.y)))/8.;}',U2());
  const U_=mk('uniform sampler2D b;uniform float k;void main(){vec4 s=texture2D(a,v+vec2(-2.*p.x,0.))+texture2D(a,v+vec2(2.*p.x,0.))+texture2D(a,v+vec2(0.,2.*p.y))+texture2D(a,v-vec2(0.,2.*p.y))+2.*(texture2D(a,v+p)+texture2D(a,v-p)+texture2D(a,v+vec2(p.x,-p.y))+texture2D(a,v-vec2(p.x,-p.y)));gl_FragColor=s/12.*k+texture2D(b,v);}',U2());
  // night: light adds up without ever burning out. Day: paper cannot get brighter, so the halo tints it
  const C_=mk('uniform sampler2D b;uniform float k,day;float h(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.545);}void main(){vec3 c=texture2D(a,v).rgb*k;c*=1.-.90*texture2D(b,v).a;float m=max(c.r,max(c.g,c.b));vec3 t=pow(1.-exp(-c),vec3(1./2.2));float n=(h(gl_FragCoord.xy)-.5)/255.;float al=(1.-exp(-m*1.15))*.80;vec3 ink=pow(c/max(m,1e-4),vec3(1./2.2));gl_FragColor=day>.5?vec4(ink*al+n*al,al):vec4(max(t+n*step(.004,m),0.),max(t.r,max(t.g,t.b))*.0);}',U2(),{transparent:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcColorFactor});
  const quad=new T.Mesh(new T.PlaneGeometry(2,2),D_);quad.frustumCulled=false;qs.add(quad);const run=(m,t)=>{quad.material=m;R.setRenderTarget(t);R.render(qs,qc)};let w=0,h=0;
  return{gain:[.85,1.0],low:false,draw(cam,k){R.getDrawingBufferSize(db);// the halo keeps its width on the body, whether the figure is small on a phone or fills the screen; steps, so a moving camera does not resize it all the time
    const hh=650*1.3**Math.round(Math.log(clamp(cam.position.distanceTo(ctl.target)/4.2,1,2.6))/Math.log(1.3)),q=Math.min(1,hh/db.y,Math.sqrt((this.low?.35e6:1e6)/(db.x*db.y))),W=Math.max(16,Math.round(db.x*q)),H=Math.max(16,Math.round(db.y*q));
    if(W!==w||H!==h){w=W;h=H;src.setSize(W,H);dn.forEach((t,i)=>t.setSize(Math.max(2,W>>i+1),Math.max(2,H>>i+1)));up.forEach((t,i)=>t.setSize(Math.max(2,W>>i+1),Math.max(2,H>>i+1)))}
    R.getClearColor(cc);const ca=R.getClearAlpha(),ac=R.autoClear,su=R.shadowMap.autoUpdate,ms=[...LAYERS.map(l=>[l.pick,l.glow]),[HEADM.pick,HEADM.glow]],was=ms.map(x=>x[0].material);
    R.setClearColor(0,0);R.setRenderTarget(src);R.clear();R.autoClear=false;R.shadowMap.autoUpdate=false;ms.forEach(x=>x[0].material=x[1]);R.render(pickScene,cam);ms.forEach((x,i)=>x[0].material=was[i]);
    if(EQ.KEYS.some(k=>EQ.G[k].visible)){const bg=scene.background,ly=cam.layers.mask;scene.background=null;scene.overrideMaterial=black;cam.layers.set(1);R.render(scene,cam);cam.layers.mask=ly;scene.overrideMaterial=null;scene.background=bg}
    let s=src;for(const t of dn){D_.uniforms.a.value=s.texture;D_.uniforms.p.value.set(1/s.width,1/s.height);run(D_,t);s=t}
    for(let i=2;i>=0;i--){U_.uniforms.a.value=s.texture;U_.uniforms.b.value=dn[i].texture;U_.uniforms.k.value=[.50,.36,.28][i];U_.uniforms.p.value.set(.5/s.width,.5/s.height);run(U_,up[i]);s=up[i]}
    const d=U.uDay.value>.5;C_.uniforms.a.value=s.texture;C_.uniforms.b.value=src.texture;C_.uniforms.k.value=k*this.gain[+d];C_.uniforms.day.value=+d;const f=d?T.OneMinusSrcAlphaFactor:T.OneMinusSrcColorFactor;if(C_.blendDst!==f){C_.blendDst=f;C_.needsUpdate=true}run(C_,null);
    R.autoClear=ac;R.shadowMap.autoUpdate=su;R.setClearColor(cc,ca)}}})();
function draw(cam_=cam){setLook(""")
r("if(tn>.001&&sk<.999)drawIds();R.render(scene,cam)}","if((tn>.001||lk<.999)&&sk<.999)drawIds(cam_);R.render(scene,cam_);const gl=(1-ease(tn))*(1-sk);if(gl>.004)GL.draw(cam_,gl)}")
r("R.setPixelRatio(Math.min(R.getPixelRatio(),1.25))}}","R.setPixelRatio(Math.min(R.getPixelRatio(),1.25));GL.low=true}}")
r("await R.compileAsync(scene,cam);draw();$('load')","await R.compileAsync(scene,cam);GL.draw(cam,0);draw();$('load')")
r("__w={SKIN,D,","__w={GL,theme,SKIN,D,")
a=a.replace('GLOWN','1.50').replace('GLOWD','.90')
open(F,'w').write(a)
