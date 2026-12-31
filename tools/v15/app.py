import sys,os,shutil
H=os.path.dirname(os.path.abspath(__file__))+'/';O=sys.argv[1].rstrip('/')+'/'
s=open(H+'before/app.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
# ---- a clear body shell around the muscles: only its edge catches light
r("  if(kind==='ink'){s.vertexShader=","""  if(kind==='shell'){s.vertexShader='varying vec3 vN2;varying vec3 vP2;\\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\nvN2=normalize(mat3(viewMatrix)*(mat3(skinM())*nor()));vP2=-mvPosition.xyz;');
   f='varying vec3 vN2;varying vec3 vP2;\\n'+f.replace('#include <opaque_fragment>',`{float e=1.-abs(dot(normalize(vN2),normalize(vP2)));outgoingLight=mix(vec3(.74,.84,.96),vec3(.34,.33,.34),uDay);diffuseColor.a=(mix(.045,.040,uDay)+smoothstep(.25,.95,e)*mix(.30,.26,uDay)+pow(e,4.)*mix(.60,.55,uDay))*(1.-uSkin)*mix(1.,.6,uToon);}
#include <opaque_fragment>`);}
  if(kind==='ink'){s.vertexShader=""")
r("out.mesh.forEach((q,i)=>{q.customDepthMaterial","out.shell=[add(patch(new T.MeshBasicMaterial({colorWrite:false,transparent:true}),cut,'pick'),10,0),add(patch(new T.MeshBasicMaterial({transparent:true,depthWrite:false}),cut,'shell'),11,0)];out.mesh.forEach((q,i)=>{q.customDepthMaterial")
r("for(const q of SKIN.pre)q.visible=sk>.002;const only","for(const q of SKIN.pre)q.visible=sk>.002;for(const q of SKIN.shell)q.visible=sk<.998;const only")
# ---- squat: computed values fill what nobody measured, and always say so
r('"squat":{"ta":[3,56],"rf":[2,46],"vl":[1,35],"vm":[1,43],"gm":[3,0],"add":[2,0],"vi":[1,0]}','"squat":{"ta":[3,56],"rf":[2,46],"vl":[1,35],"vm":[1,43],"gx":[2,14],"gm":[3,19],"ers":[3,40],"add":[2,0],"vi":[1,0]}')
r("if(d?.m>v&&(!d.tier","if(d?.m>v&&!d.calc&&(!d.tier")
r("`，佔全力 · ${b[1]}`:K==='tiny'?'，遠低於 20%'","(w.calc?`，推算 · ${b[1]}`:`，佔全力 · ${b[1]}`):K==='tiny'?(w.calc?'，推算幾乎不出力':'，遠低於 20%')")
r("s=k==='pct'?v+'%':k==='tiny'?'很低'","s=k==='pct'?(d.calc?'約':'')+v+'%':k==='tiny'?'很低'")
# ---- contact: skin, fat and muscle flatten against mats, benches and pads instead of going through them. Depth order is kept, so nothing crosses
r("uCut:cut});\n","uCut:cut,uPi:PADS.uPi,uPh:PADS.uPh,uPn:PADS.uPn});\n")
r("function patch(m,cut,kind){","const PADS={uPi:{value:Array.from({length:10},()=>new T.Matrix4)},uPh:{value:Array.from({length:10},()=>new T.Vector4)},uPn:{value:0}};\nfunction patch(m,cut,kind){")
r("vec3 nor(){vec3 p=position*1e-4,n=normal;grip(p,n);return n;}\\n`;","""vec3 nor(){vec3 p=position*1e-4,n=normal;grip(p,n);return n;}
uniform mat4 uPi[10];uniform vec4 uPh[10];uniform int uPn;
float rest_(float h){float b=.03*h+.001,k=max(.010-abs(h-b),0.);return max(h,b)+k*k*25.;}
vec3 squash(vec3 p){for(int i=0;i<10;i++){if(i>=uPn)break;vec4 h=uPh[i];vec3 q=(uPi[i]*vec4(p,1.)).xyz,o=q;vec2 s=h.xy-abs(q.xz);float e=min(s.x,s.y);if(q.y>.012||q.y<-h.z||e<-.012)continue;
 float a=smoothstep(-.010,.010,e+q.y),d=(1.-a)*smoothstep(0.,-.006,q.y);q.y=mix(q.y,rest_(q.y),a*smoothstep(-.012,0.,e));
 if(s.x<s.y)q.x+=sign(q.x)*(rest_(-s.x)+s.x)*d;else q.z+=sign(q.z)*(rest_(-s.y)+s.y)*d;p+=transpose(mat3(uPi[i]))*(q-o)*h.w;}return p;}\\n`;""")
r("  if(kind==='bone')f=f.replace('#include <opaque_fragment>',TBONE);","  s.vertexShader=s.vertexShader.replace('#include <project_vertex>','transformed=squash(transformed);\\n#include <project_vertex>');\n  if(kind==='bone')f=f.replace('#include <opaque_fragment>',TBONE);")
r("  const c=key.shadow.camera,w=any>.01","  pads();\n  const c=key.shadow.camera,w=any>.01")
r("function equip(){","""// flat faces the body can rest on, as boxes facing the nearest joint
const PJ=D.c0.map(c=>new T.Vector3(...c)),pads=(()=>{const L={},a=new T.Vector3,b=new T.Vector3,X=[0,1,2].map(()=>new T.Vector3),N=new T.Vector3,O=new T.Vector3,M=new T.Matrix4,I=Array.from({length:14},()=>new T.Matrix4);
  const list=k=>L[k]||=(()=>{const o=[];EQ.G[k].traverse(m=>{if(!m.isMesh||!(m.geometry.type==='ExtrudeGeometry'||m.geometry.type==='BoxGeometry'&&m.geometry.parameters.height===.012))return;m.geometry.computeBoundingBox();const q=m.geometry.boundingBox,c=q.getCenter(new T.Vector3),h=q.getSize(new T.Vector3).multiplyScalar(.5).toArray();o.push({m,c,h})});return o})();
  return()=>{const C=[];for(const k of EQ.KEYS){const g=EQ.G[k];if(!g.visible)continue;g.updateMatrixWorld(true);const s=share(mv[k]),w=clamp((s-.35)/.6);
      for(const{m,c,h}of list(k)){m.matrixWorld.extractBasis(...X);const z=X.map(x=>x.length()),H=h.map((v,i)=>v*z[i]);X.forEach((x,i)=>x.multiplyScalar(1/z[i]));const t=H.indexOf(Math.min(...H)),u=(t+1)%3,v=(t+2)%3;O.copy(c).applyMatrix4(m.matrixWorld);let bd=9,sg=1;
        for(let i=0;i<Math.min(PJ.length,NB);i++){a.copy(PJ[i]).applyMatrix4(U.uB.value[i]).sub(O);const e=[0,1,2].map(j=>a.dot(X[j])),d=Math.hypot(...e.map((q,j)=>Math.max(Math.abs(q)-H[j],0)));if(d<bd){bd=d;sg=e[t]<0?-1:1}}
        if(bd<.26)C.push([bd,X[u].clone(),X[t].clone().multiplyScalar(sg),O.clone().addScaledVector(X[t],sg*H[t]),H[u],H[v],H[t]*2+.012,w])}}
    C.sort((p,q)=>p[0]-q[0]);const n=PADS.uPn.value=Math.min(C.length,10);for(let i=0;i<n;i++){const[,x,y,o,hx,hz,d,w]=C[i];N.crossVectors(x,y);PADS.uPi.value[i].makeBasis(x,y,N).setPosition(o).invert();PADS.uPh.value[i].set(hx,hz,d,w)}}})();
function equip(){""")
# the forearm is never under the sleeve
r("if(vHid>.5&&uLook<.5)discard;","if(vHid>.5&&uLook<.5&&!(abs(vRest.x)>.20&&vRest.y<1.16))discard;")
CK=open(H+'ck.txt').read()
r("<p>肌電是實測平均，但臀大肌、臀中肌只有 12 人，比目魚肌只有 9 人。軀幹和手臂沒找到可用的深蹲曲線。</p>","<p>有量測的肌肉用肌電實測平均。臀大肌、臀中肌、下背和腹直肌的大小另外取自徒手深蹲的研究：${L_('https://doi.org/10.1589/jpts.30.642','Khaiyat 與 Norris（2018）')}、${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC3109897/','Lubahn 等人（2011）')}、${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC6350668/','Macadam 與 Feser（2019）')}、${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC7727410/','Moore 等人（2020）')}；這幾塊寫的是平均值，其他寫最高點，所以會略低。</p>\n<p>寫「推算」的沒有人量過，是我們用力學算的標準動作：照這個姿勢，75 公斤的人徒手，算出每個關節要撐住多少，再分給拉得動它的肌肉，取最省力的分法。"+CK+"真人會多用一點力穩住關節，所以算出來幾乎是 0 的肌肉，實際上可能有一點。上半身沒有實測可以核對，只能當參考。</p>\n<p>肌肉力量和膝踝的力臂取自 OpenSim 的 Gait2392 模型（Delp、Loan、Thelen、Seth 等人，${L_('https://creativecommons.org/licenses/by/3.0/','CC BY 3.0')}，我們縮放到這個人體的比例），上肢取自 ${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC4282829/','Saul 等人（2015）')}，肩胛取自 ${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC6856649/','Seth 等人（2019）')}；其他肌肉的走向量自這個人體本身。</p>\n<p>肌肉外面那層透明的殼是皮膚的外輪廓，方便看出體型。中間的空隙不是量到的脂肪厚度。</p>")
open(O+'app.js','w').write(s);print(len(s))
