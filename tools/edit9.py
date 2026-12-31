import sys
S=sys.argv[1];a=open('v8/old_app.js').read();h=open('v8/old_index.html').read();L=open('v8/old_LICENSE.txt').read()
def r(o,n,c=1):
    global a;assert a.count(o)==c,(a.count(o),o[:80]);a=a.replace(o,n)
def rh(o,n,c=1):
    global h;assert h.count(o)==c,(h.count(o),o[:80]);h=h.replace(o,n)
# ---- one ruler: uAct carries share of full strength 0..1; 2..3 = rhythm only; -1 = no data
r("fetch('squat.json').then(r=>r.json()),bytes('body.bin')","fetch('squat.json').then(r=>r.json()),bytes('body.bin'),fetch('skin.bin').then(r=>{if(!r.ok)throw Error('skin');return r.arrayBuffer()})")
r("let D,SQ,bin;\ntry{[D,SQ,bin]=","let D,SQ,bin,skinBuf;\ntry{[D,SQ,bin,skinBuf]=")
r("varying float vSel;flat varying float vId;flat varying float vHas;\nmat4","varying float vSel;varying float vRel;flat varying float vId;flat varying float vHas;\nmat4")
r("vA=max(uAct[gi],0.);","float ac=gi>1?uAct[gi]:0.;vRel=ac>1.5?ac-2.:0.;vA=ac>1.5?0.:max(ac,0.);")
r("vHas=gi>1&&uAct[gi]>-.5?1.:0.;","vHas=gi>1&&ac>-.5?(ac>1.5?.5:1.):0.;")
r("normal*aBelly*vA*.0032","normal*aBelly*max(min(vA*1.7,1.),vRel*.4)*.0032")
r("varying float vSel;flat varying float vId;flat varying float vHas;\\n`;\n// flat","varying float vSel;varying float vRel;flat varying float vId;flat varying float vHas;\\n`;\n// flat")
r("vec3 mid=mix(none,rest,vHas),tm=mix(none*1.35,uPt,vHas);","""float has=step(.75,vHas),rel=step(.25,vHas)-has;
 // timing known, size unknown: same hatching, but it brightens in step; it never borrows a colour from the ruler
 none=mix(none,mix(vec3(.15,.18,.23),vec3(.33,.385,.46),vRel)*mix(.62,1.,smoothstep(.35*uVp.z,.85*uVp.z,abs(fract((gl_FragCoord.x+gl_FragCoord.y)/(6.5*uVp.z))-.5)*6.5*uVp.z))*mix(.85,1.,hs),rel);
 vec3 mid=mix(none,rest,has),tm=mix(none*1.35,uPt,has);""")
r("float k=clamp(vA,0.,1.)*vHas;","float k=clamp(vA,0.,1.)*has;")
r("smoothstep(.22,.52,k)),h3,smoothstep(.58,.95,k))","smoothstep(.36,.45,k)),h3,smoothstep(.55,.66,k))")
r("mid=mix(mid,low,smoothstep(.05,.13,k));","mid=mix(mid,low,smoothstep(.012,.07,k));")
r("(1.-mus)*.6),smoothstep(.13,.25,k));","(1.-mus)*.6),smoothstep(.155,.25,k));")
r("edge*mix(.50,.94,vHas)","edge*mix(.60,.94,vHas)")
r("hot=pow(vA,1.15)*","hot=pow(min(vA*1.7,1.),1.15)*")
r("// lvl: colour level. No data -1 (grey); measured but flat stays low; muscles that peak under 10% of full strength never pass yellow.\nconst dat=(g,S)=>S?g.squat:g.walk,lvl=(d,p)=>!d?-1:d.flat?.10:at(d.c,p)*(d.low?.30:1);",
"""// ---------- one ruler for every muscle and every movement: share of that muscle's full strength (maximal voluntary contraction)
// amp: 'pct' a published share exists · 'tiny' only microvolts, a few at most, so it sits at the bottom · 'beat' timing only, no size · '' nothing
const dat=(g,S)=>S?g.squat:g.walk,amp=d=>!d?'':d.m?'pct':d.uv?'tiny':'beat';
const lvl=(d,p)=>{const k=amp(d);return!k?-1:k==='pct'?at(d.c,p)*d.m/100:k==='tiny'?.02+.05*at(d.c,p):2+at(d.c,p)*(d.flat?.5:1)};
const BAND=[[20,'低','#2fae97'],[40,'中','#ffbe5c'],[60,'高','#ff8a30'],[1e9,'很高','#df3b22']],band=v=>BAND.find(b=>v<=b[0]);""")
r("bl=(a,b)=>a<0||b<0?(e>.5?b:a):a+(b-a)*e;","bl=(a,b)=>a<0||b<0||(a>1.5)!==(b>1.5)?(e>.5?b:a):a+(b-a)*e;")
# ---- skin mesh
r('uToon:{value:0},','uToon:{value:0},uSkin:{value:0},')
r("\n// ---------- ground: half-metre","""
// ---------- skin: one closed surface wrapped around the muscles and bones above, with the plain head. Muscles that work show through.
const SKIN=(()=>{const L={"count":17010,"p":[0,83465,8],"n":[83468,51636,4],"j":[135104,32203,4],"w":[167308,41245,4],"i":[208556,196703,102000]},bin=new Uint8Array(skinBuf),n=L.count;
  const dec=k=>{const[o,l,st]=L[k],t=new Uint8Array(n*st);T.MeshoptDecoder.decodeVertexBuffer(t,n,st,bin.subarray(o,o+l));return t},g=new T.BufferGeometry(),p=new T.InterleavedBuffer(new Int16Array(dec('p').buffer),4),c=new Uint8Array(n*4);
  for(let i=0;i<n;i++)c[i*4+3]=p.array[i*4+3];
  g.setAttribute('position',new T.InterleavedBufferAttribute(p,3,0));g.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Int8Array(dec('n').buffer),4),3,0,true));
  g.setAttribute('aId',new T.BufferAttribute(new Float32Array(n).fill(NN-1),1));g.setAttribute('aBelly',new T.BufferAttribute(new Float32Array(n).fill(1),1));g.setAttribute('aC',new T.BufferAttribute(c,4));g.setAttribute('aJ',new T.BufferAttribute(dec('j'),4));g.setAttribute('aW',new T.BufferAttribute(dec('w'),4,true));
  const[o,l,m]=L.i,ix=new Uint8Array(m*4);T.MeshoptDecoder.decodeIndexBuffer(ix,m,4,bin.subarray(o,o+l));g.setIndex(new T.BufferAttribute(new Uint32Array(ix.buffer),1));
  const cut={value:-9},add=(mt,k)=>{const q=new T.Mesh(g,mt);q.frustumCulled=false;q.renderOrder=k;q.visible=false;scene.add(q);return q};
  return{pre:add(patch(new T.MeshBasicMaterial({colorWrite:false,transparent:true}),cut,'skinpre'),4),ink:add(patch(new T.MeshBasicMaterial({side:T.BackSide}),cut,'ink'),0),mesh:add(patch(new T.MeshPhysicalMaterial({roughness:.58,envMapIntensity:.6,transparent:true,depthWrite:false}),cut,'skin'),5),x:0,to:0}})();

// ---------- ground: half-metre""")
r("  if(kind==='ink'){s.vertexShader=","""  if(kind==='skin')f=f.replace('#include <color_fragment>','vec3 tone=SKINT;diffuseColor.rgb=tone;').replace('#include <opaque_fragment>',`{vec3 nn=normalize(vNormal);float nl=dot(nn,normalize(vec3(.46,.66,.60))),rim=1.-abs(dot(nn,normalize(vViewPosition)));
    vec3 fl=tone*mix(vec3(.50,.50,.58),vec3(1.),smoothstep(-.30,.60,nl))*(1.+.14*smoothstep(.72,.96,nl));outgoingLight=mix(outgoingLight,fl,uToon);
    float on=mix(smoothstep(.10,.26,vA),.6*smoothstep(.015,.06,vA)+.4*smoothstep(.12,.22,vA),uToon);diffuseColor.a=uSkin*mix(mix(.92,.16,on)+rim*rim*.45,.10+pow(rim,1.6)*.75,uLook);diffuseColor.a=min(diffuseColor.a,uSkin);}
  #include <opaque_fragment>`);
  if(kind==='ink'){s.vertexShader=""")
r("const FH=`uniform highp sampler2D uId;","const FH=`uniform float uSkin;uniform highp sampler2D uId;")
r("const CUTS={all:[-.5,-.5,-.5],","const CUTS={skin:[-.5,-.5,-.5],all:[-.5,-.5,-.5],")
r("v=>LAYERS.forEach((l,i)=>l.to=CUTS[v][i]));","v=>{SKIN.to=+(v==='skin');LAYERS.forEach((l,i)=>l.to=CUTS[v][i])});")
r("tn=to(tn,tnTo);","tn=to(tn,tnTo);SKIN.x=to(SKIN.x,SKIN.to);")
r("function draw(){setLook(ease(lk),ease(tn));","function draw(){setLook(ease(lk),ease(tn));const sk=ease(SKIN.x);U.uSkin.value=sk;SKIN.mesh.visible=sk>.002;SKIN.pre.visible=sk>.002;")
r("window.__w={draw,","window.__w={SKIN,D,lvl,pick,draw,")
r("vRest=position*1e-4;vec3 transformed=(skinM()*vec4(vRest+normal*","vRest=position*1e-4;float own=step(${D.names.length}.5,aId+.6);vec3 transformed=(skinM()*vec4(vRest-normal*(1.-own)*uSkin*.0035+normal*")
r("attribute float aId;uniform sampler2D uAx;","attribute float aId;uniform float uSkin;uniform sampler2D uAx;")
r("const FH=`uniform float uSkin;","const FH=`")
r("  s.fragmentShader=f};m.customProgramCacheKey","  // the skin is drawn as if 2.5 cm nearer, so a muscle bulging in a deep bend never breaks through it\n  if(kind==='skin'||kind==='skinpre')s.vertexShader=s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\n{vec4 q=projectionMatrix*vec4(mvPosition.xy,mvPosition.z+.025,1.);gl_Position.z=q.z/q.w*gl_Position.w;}');\n  if(f.includes('uSkin'))f='uniform float uSkin;\\n'+f;s.fragmentShader=f};m.customProgramCacheKey")
r("LAYERS)l.ink.visible=k>.01&&l.on;","LAYERS)l.ink.visible=k>.01&&l.on&&SKIN.x<.5;SKIN.ink.visible=k>.01&&SKIN.x>=.5;")
# under the skin, whatever is not coloured by the ruler takes the skin tone, so no grey scraps show at the edges
r("float soft=smoothstep(-.25,.55,nl);","float bare=uSkin*(1.-smoothstep(.012,.05,k));mid=mix(mid,SKINT,bare);float soft=smoothstep(-.25,.55,nl);")
r("*(1.+fibre*.34);","*(1.+fibre*.34*(1.-bare));")
r("edge*mix(.60,.94,vHas)","edge*mix(.60,.94,vHas)*(1.-bare)")
r("flat_=mix(flat_,vec3(.004,.010,.016),edge*.45);","flat_=mix(mix(flat_,vec3(.004,.010,.016),edge*.45),SKINT*mix(vec3(.58,.60,.66),vec3(1.),smoothstep(-.25,.55,nl)),uSkin);")
r("if(vSel>.5)c=mix(c,c*1.4+.04,.55);","c=mix(c,SKINT,uSkin*(1.-uLook)*(1.-smoothstep(.04,.25,hot)));if(vSel>.5)c=mix(c,c*1.4+.04,.55*(1.-uSkin));")
r("f.includes('uSkin'))f='uniform","f.includes('uSkin'))f='#define SKINT mix(vec3(.43,.255,.170),vec3(.56,.355,.250),uDay)\\nuniform")
import skin_js,cloth_js
a=skin_js.apply(a);a=cloth_js.apply(a)
# ---- card
i=a.index("function drawPlot(){");j=a.index("const ro=new ResizeObserver(drawPlot)")
a=a[:i]+"""const TOP=60,relY=d=>amp(d)==='pct'?d.m/TOP:amp(d)==='tiny'?.07:.8;
function drawPlot(){W=plot.clientWidth;H=plot.clientHeight;if(!W)return;plot.replaceChildren();dot=line=null;const S=mode==='squat',w=dat(D.groups[sel],S),k=amp(w),y=a=>H-2-a*(H-10),beat=k==='beat';
  mk('path',{d:`M0 ${H}H${W}M${W*(S?.46:.61)} ${H}v-6`,stroke:'var(--rail)','stroke-width':1.5});if(!beat&&k)for(const v of[20,40,60]){mk('path',{d:`M0 ${y(v/TOP)}H${W-28}`,stroke:'var(--rail)','stroke-width':1,'stroke-dasharray':'2 5'});const t=mk('text',{x:W,y:y(v/TOP)+4,'text-anchor':'end','font-size':11,fill:'var(--dim)'});t.textContent=v+'%'}if(!w)return;
  const q=relY(w);let d='';for(let i=0;i<=60;i++)d+=(i?'L':'M')+(i/60*W).toFixed(1)+' '+y(at(w.c,i/60)*q).toFixed(1);const col=beat?'var(--dim)':'var(--hot)';
  mk('path',{d:d+`L${W} ${H}L0 ${H}Z`,fill:col,opacity:beat?.10:.2});mk('path',{d,fill:'none',stroke:col,'stroke-width':beat?1.8:2.4,'stroke-linejoin':'round',...(beat?{'stroke-dasharray':'5 4'}:{})});line=mk('path',{stroke:'var(--ink)','stroke-width':1.2,opacity:.6});dot=mk('circle',{r:5,fill:'var(--ink)'})}
"""+a[j:]
i=a.index("function srcText(");j=a.index("function cardText(){")
a=a[:i]+"""function srcText(w,S){const k=amp(w);if(!w)return`<b>還沒找到可用的公開資料</b><span>缺${S?'深蹲':'走路'}時的實測曲線，所以先空著，不用猜的補。</span>`;
  const[kind,who]=REF[w.ref]||['實測','GaitAtlas'];let t=w.s>1?`起伏來自 ${w.s} 份公開資料的平均。`:`起伏來自 ${who}。`;
  if(k==='pct')t+=w.ms>1?`最高點取 ${w.ms} 份研究、${w.mn} 人的平均，各研究 ${Math.round(w.lo)}–${Math.round(w.hi)}%。`:`最高點只有一份研究、${w.mn} 人，當參考。`;
  if(k==='tiny')t+=`論文只有微伏：最高約 ${Math.round(w.uv)} 微伏，遠低於用力時，所以放在最低一級。`;
  if(k==='beat')t+='沒有可靠的「佔全力幾 %」，只知道什麼時候用力，所以不上色。';
  return`<b>${kind} · ${w.n} 人</b><span>${t}</span>`}
// the same muscle in both movements, on the same 0-100% ruler
function cmpText(g){return[['walk','走路',g.walk],['squat','深蹲',g.squat]].map(([m,zh,d])=>{const k=amp(d),v=k==='pct'?Math.round(d.m):k==='tiny'?5:0,s=k==='pct'?v+'%':k==='tiny'?'很低':k==='beat'?'大小不明':'沒資料';
  return`<div class="${m===mode?'on':''}"><span>${zh}</span><u class="${k}"><i style="width:${v}%;background:${band(v)[2]}"></i></u><em>${s}</em></div>`}).join('')}
"""+a[j:]
r("$('src').innerHTML=srcText(dat(g,S),S);","$('src').innerHTML=srcText(dat(g,S),S);$('cmp').innerHTML=cmpText(g);")
i=a.index("function ui(){");j=a.index("  $('now').innerHTML=S?say")
a=a[:i]+"""function ui(){const S=mode==='squat',p=myPhase(),w=dat(D.groups[sel],S),K=amp(w),a=w?at(w.c,p):0;if(dot){const x=p*W,y=H-2-a*relY(w)*(H-10);dot.setAttribute('cx',x);dot.setAttribute('cy',y);line.setAttribute('d',`M${x} ${H}V${y}`)}
  const s=K==='pct'?Math.round(a*w.m):Math.round(a*20);const say=S?SPH.find(z=>sq<z[0])[1]:PH.find(z=>mod(phase)<z[0])[1],k=say+s+selSide+mode+sel;if(k===last)return;last=k;const b=band(s);
  $('pct').innerHTML=K==='pct'?s+'<small> %</small>':K==='tiny'?'很低':K==='beat'?'只知道時機':'沒有資料';$('pct').className=K==='pct'?'':K==='tiny'?'txt':'txt no';
  $('side').textContent=(S?'兩側一起':selSide?'右側':'左側')+(K==='pct'?`，佔全力 · ${b[1]}`:K==='tiny'?'，遠低於 20%':K==='beat'?(w.flat?'，幾乎不變':'，大小不明'):'');
"""+a[j:]
# ---- about
i=a.index("<p>每塊肌肉跟自己在這個動作裡的最高點比");j=a.index("<h2>走路</h2>")
a=a[:i]+"""<p>走路、深蹲和每一塊肌肉都用同一把尺：現在用了這塊肌肉全力的幾 %。所以兩個動作可以直接比，兩塊肌肉也可以比誰比較接近自己的極限。</p>
<p>分級照研究常用的切法：20% 以下是低（綠），21–40% 中（黃），41–60% 高（橘），超過 60% 很高（紅）。${L_('https://doi.org/10.3390/jfmk9010022','分級出處')}</p>
<p>這是肌肉有多活躍，不是出了幾公斤的力。不同研究的量法不同，差幾個百分點不代表真的有差。</p>
<p>斜線會跟著變亮的，是只知道什麼時候用力、沒有可靠大小的肌肉。斜線不動的是完全沒有資料。</p>
"""+a[j:]
r("已精簡網格、彎曲手指並綁定骨架；","已精簡網格、彎曲手指並綁定骨架。皮膚用的是現成的人體模型 MakeHuman（CC0，可商用），我們調整姿勢和比例來對上這副骨架；它和裡面的肌肉是兩份不同的模型，胖瘦不會完全吻合。皮膚的毛孔、細紋和膚色是程式畫的；關節的皺摺跟著當下的動作變深變淺，位置和深淺是推估。衣服的垂墜和皺摺是用布料模擬算出來的：把一件棉質上衣和短褲穿在這個人體上，照這兩個動作一格一格算重力、拉扯和摩擦；版型和布料軟硬是我們設定的，不是量某一件真的衣服。皮膚模式只看動作，不顯示用力；")
r("最高點還不到","",0)
# ---- html
rh("<div id=\"side\"></div></div>","<div id=\"side\"></div></div>")
rh('<p id="src"></p></section>','<div id="cmp" aria-label="同一塊肌肉在兩個動作的最高點"></div><p id="src"></p></section>')
i=h.index('<div id="leg">');j=h.index('<div class="seg" id="look"')
h=h[:i]+'<div id="leg"><p>用了全力的幾 %</p><i></i><s><span>0</span><span>20</span><span>40</span><span>60</span><span>100%</span></s><b><em class="b"></em>只知道時機</b><b><em></em>沒有資料</b></div>\n'+h[j:]
rh('#card h2{margin:0;','#card,#leg{transition:background .5s,opacity .35s,visibility .35s}.dressed #card,.dressed #leg{opacity:0;visibility:hidden;pointer-events:none}#card h2{margin:0;')
rh('<button data-v="all">肌肉</button>','<button data-v="skin">皮膚</button><button data-v="all">肌肉</button>')
i=h.index('#leg{display:none');j=h.index('#card{position:fixed')
h=h[:i]+"""#leg{display:none;position:fixed;right:calc(var(--x) + 20px);bottom:calc(92px + env(safe-area-inset-bottom));width:260px;font-size:13px;color:var(--dim);grid-template-columns:1fr 1fr;gap:5px 0}.toon #leg{display:grid}#leg p,#leg i,#leg s{grid-column:1/3;margin:0}#leg i{height:8px;border-radius:4px;background:linear-gradient(90deg,#4a6ca0 0 1%,#2fae97 7% 16%,#ffbe5c 25% 36%,#ff8a30 45% 55%,#df3b22 66%)}
#leg s{position:relative;height:16px;text-decoration:none;font-size:12px;line-height:16px}#leg s span{position:absolute;transform:translateX(-50%)}#leg s span:nth-child(1){left:0;transform:none}#leg s span:nth-child(2){left:20%}#leg s span:nth-child(3){left:40%}#leg s span:nth-child(4){left:60%}#leg s span:nth-child(5){right:0;transform:none}
#leg b{font-weight:400;display:flex;align-items:center;gap:7px;white-space:nowrap}#leg em{flex:none;width:14px;height:14px;border-radius:3px;background:repeating-linear-gradient(135deg,#8f8d88 0 3px,#68665f 3px 4px)}#leg em.b{background:repeating-linear-gradient(135deg,#98a4b4 0 3px,#6b7685 3px 4px)}
#cmp{margin-top:12px;font-size:13px;color:var(--dim)}#cmp div{display:grid;grid-template-columns:30px 1fr 56px;gap:8px;align-items:center;line-height:1.7}#cmp .on{color:var(--ink)}#cmp em{font-style:normal;text-align:right;font-variant-numeric:tabular-nums}
#cmp u{display:block;height:8px;border-radius:4px;background:linear-gradient(90deg,transparent 20%,var(--rail) 20% calc(20% + 1px),transparent calc(20% + 1px) 40%,var(--rail) 40% calc(40% + 1px),transparent calc(40% + 1px) 60%,var(--rail) 60% calc(60% + 1px),transparent calc(60% + 1px)),var(--well);overflow:hidden}#cmp i{display:block;height:100%;border-radius:4px;transition:width .5s cubic-bezier(.3,1.3,.5,1)}
"""+h[j:]
i=h.index('#leg{right:auto');j=h.index('\n h1{font-size:19px}')
h=h[:i]+"#leg{right:auto;bottom:auto;width:auto;left:50%;top:calc(132px + env(safe-area-inset-top));transform:translateX(-50%);white-space:nowrap;font-size:12px;gap:1px 14px;grid-template-columns:150px auto}#leg p{display:none}#leg i{grid-column:1;grid-row:1;align-self:center}#leg s{grid-column:1;grid-row:2}#leg b{grid-column:2;gap:5px}#leg em{width:12px;height:12px}"+h[j:]
rh("#src{grid-column:2;margin:2px 0 0;","#cmp{grid-column:1/3;display:flex;gap:16px;margin:4px 0 0;font-size:12px}#cmp div{flex:1;grid-template-columns:26px 1fr auto;gap:6px}#src{grid-column:1/3;margin:2px 0 0;")
rh("#pct.txt{font-size:24px;line-height:1.5}","#pct.txt{font-size:21px;line-height:1.7}")
rh("可以旋轉、剝開肌肉看骨骼","可以旋轉、蓋上皮膚、剝開肌肉看骨骼")
L=L.replace("walk.json: joint angles","skin.bin (body outline), CC0 1.0: MakeHuman base mesh, targets, rig and weights from\ngithub.com/makehumancommunity/mpfb2, commit a83311234c1831abb8909d4b1f47672d760f1f0b.\nChanges: head removed, posed and scaled to our rig, weights mapped to 21 bones, smoothed, simplified, repacked.\n\nwalk.json: joint angles",1)
L=L.rstrip()+'\n\nSkin colour ratios (blood, melanin) were computed with the skin model in "Nobody" by Ediz Ege Mercan, MIT License,\nCopyright (c) 2026 Ediz Ege Mercan, https://github.com/EddizEge/nobody . The rounded pore pattern follows its idea; the code here is our own.\nSkin relief and creases are drawn by us and estimated from the joint angles of the moment.\n\ncloth.bin (tee and shorts): our own garments, simulated on this body with our own cloth solver, stored as\nthe shapes of one walking stride and one squat. Fit, weight and stiffness of the cloth are our settings.\n'
open(S+'/app.js','w').write(a);open(S+'/index.html','w').write(h);open(S+'/LICENSE.txt','w').write(L)
