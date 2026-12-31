import json,re,shutil,os,sys
O=sys.argv[1]+'/';B='v11/before/';s=open(B+'app.js').read();h=open(B+'index.html').read();mt=json.load(open('v11/meta.json'))
def r(a,b,n=1):
    global s;c=s.count(a);assert c==n,(c,a[:120]);s=s.replace(a,b)
# files re-encoded with collar bones and blades
i=s.index('const META=');j=s.index(',bin=',i);s=s[:i]+'const META='+json.dumps(mt['skin'],separators=(',',':'))+s[j:]
i=s.index('const CLO=');j=s.index(';\n',i);s=s[:i]+'const CLO='+json.dumps(mt['cloth'],separators=(',',':'))+s[j:]
# ---- 25 bones: older movements carry 21 tracks, their blades simply ride on the chest
r("for(let b=0;b<NB;b++){const A=F[b][i],Z=F[b][j],o=out[b];","for(let b=0;b<F.length;b++){const A=F[b][i],Z=F[b][j],o=out[b];")
r("o.p.set(A[4]+(Z[4]-A[4])*f,A[5]+(Z[5]-A[5])*f+lift,A[6]+(Z[6]-A[6])*f)}return out}","o.p.set(A[4]+(Z[4]-A[4])*f,A[5]+(Z[5]-A[5])*f+lift,A[6]+(Z[6]-A[6])*f)}for(let b=F.length;b<NB;b++){out[b].q.copy(out[1].q);child(out,b,1)}return out}")
r("for(const s of 'LR'){child(out,B['hum'+s],B.thorax);","for(const s of 'LR'){child(out,B['clav'+s],B.thorax);child(out,B['scap'+s],B['clav'+s]);child(out,B['hum'+s],B['scap'+s]);")
# ---- raised arms and folded elbows keep their thickness
r("uGrip:{value:0},uCa","uGrip:{value:0},uKeep:{value:0},uCa")
# forearm: the turn of the palm is spread along the forearm as a turn, not as an average of two far-apart bones
r("return uB[int(aJ.x+.5)]*aW.x+uB[int(aJ.y+.5)]*aW.y+uB[int(aJ.z+.5)]*aW.z+uB[int(aJ.w+.5)]*aW.w;}","""mat4 m=uB[int(aJ.x+.5)]*aW.x+uB[int(aJ.y+.5)]*aW.y+uB[int(aJ.z+.5)]*aW.z+uB[int(aJ.w+.5)]*aW.w;
 int k=position.x>0.?9:18;ivec4 J=ivec4(aJ+.5);float a=dot(aW,vec4(equal(J,ivec4(k)))),b=dot(aW,vec4(equal(J,ivec4(k+1))));if(a<.004||b<.004)return m;
 float s=b/(a+b),t=uTw[k==9?0:1];vec3 c=vec3(${D.c0[9].join()}),x=${FAX};if(k>9){c.x*=-1.;x.x*=-1.;}mat4 A=uB[k],B=uB[k+1];
 return m-A*a-B*b+(a+b)*((1.-s)*A*twist(c,x,s*t)+s*B*twist(c,x,(s-1.)*t));}""")
r("mat4 skinM(){","""uniform float uTw[2];
mat4 twist(vec3 c,vec3 a,float t){float s=sin(t),k=cos(t),q=1.-k;mat3 R=mat3(k+a.x*a.x*q,a.y*a.x*q+a.z*s,a.z*a.x*q-a.y*s,a.x*a.y*q-a.z*s,k+a.y*a.y*q,a.z*a.y*q+a.x*s,a.x*a.z*q+a.y*s,a.y*a.z*q-a.x*s,k+a.z*a.z*q);return mat4(vec4(R[0],0.),vec4(R[1],0.),vec4(R[2],0.),vec4(c-R*c,1.));}
mat4 skinM(){""")
r("const NB=D.bones.length,","const FA=(w=>{const l=Math.hypot(...w);return w.map(v=>v/l)})(D.c0[11].map((v,i)=>v-D.c0[9][i])),FAX=`vec3(${FA.map(v=>v.toFixed(5)).join()})`,NB=D.bones.length,")
r("uGrip:{value:0},uKeep","uGrip:{value:0},uTw:{value:[0,0]},uKeep")
r("U.uB.value[b].compose(P[b].p,P[b].q,one).multiply(m4.makeTranslation(-c.x,-c.y,-c.z))}","U.uB.value[b].compose(P[b].p,P[b].q,one).multiply(m4.makeTranslation(-c.x,-c.y,-c.z))}for(const i of[0,1]){const q=dq.copy(P[i?18:9].q).invert().multiply(P[i?19:10].q);let a=2*Math.atan2((i?-FA[0]:FA[0])*q.x+FA[1]*q.y+FA[2]*q.z,q.w);const g=i?-1:1;a*=g;while(a<-1.6)a+=2*Math.PI;while(a>4.68)a-=2*Math.PI;U.uTw.value[i]=a*g}")
r("mat4 skinM(){","""uniform float uKeep;
// blending bones shrinks a joint that turns far; here each point keeps the distance to the joint that its bones, taken one by one, would give it
vec3 keep(vec3 p,vec3 q){if(uKeep<=0.||p.y<.98)return q;int s=p.x>0.?0:9;bool up=p.y>1.262;ivec4 J=ivec4(aJ+.5);vec4 h=vec4(equal(J,ivec4(8+s))),u=vec4(greaterThanEqual(J,ivec4(9+s)))*vec4(lessThanEqual(J,ivec4(11+s)));float w=dot(aW,up?h+u:u);if(w<.004||w>.996)return q;
 vec3 c0=up?vec3(${D.c0[8].join()}):vec3(${D.c0[9].join()});c0.x*=s>0?-1.:1.;vec3 C=(uB[up?8+s:9+s]*vec4(c0,1.)).xyz,v=q-C;float d=0.;for(int i=0;i<4;i++)if(aW[i]>0.)d+=aW[i]*distance((uB[J[i]]*vec4(p,1.)).xyz,C);float hold=1.-smoothstep(.02,.40,dot(aW,vec4(lessThan(J,ivec4(2)))));return C+v*mix(1.,clamp(d/max(length(v),1e-4),1.,1.9),uKeep*hold);}
mat4 skinM(){""")
r("*.0032,1.)).xyz;\nvWin","*.0032,1.)).xyz;transformed=keep(gP,transformed);\nvWin")
r("form(vRest,normal,aC.g/255.,be),1.)).xyz;}`","form(vRest,normal,aC.g/255.,be),1.)).xyz;if(vRest.y>=.60)transformed=keep(vRest,transformed);}`")
r("if(!Z)U.uGrip.value=A.grip||0;","if(!Z)U.uGrip.value=A.grip||0;U.uKeep.value=(A.arm||0)*(1-e)+(Z?.arm||0)*e;")
# an open hand for the push-up: the slightly bent fingers of the model lie flat
r("if(g<=0.||x<.200","if(g==0.||x<.200");r("flex(p,n,c,-g*w3*.35);","if(g<0.){flex(p,n,c,g*w3*.24);flex(p,n,b,g*w2*.68);flex(p,n,a,g*w1*.92);return;}\n flex(p,n,c,-g*w3*.35);");r("own=step(${D.names.length}.5,aId+.6);\n if(x>.285","own=step(${D.names.length}.5,aId+.6);\n if(g>0.&&x>.285")
# the skin of the palm is thicker than its muscles: the covered hand stands back by that much and its fingers go round the bar
r("void grip(inout vec3 p,inout vec3 n){","void grip_(inout vec3 p,inout vec3 n){")
r("flex(p,n,b,-g*w2*mix(1.17,.95,own));flex(p,n,a,g*w1*mix(.59,.05,own));return;}","flex(p,n,b,-g*w2*mix(1.17,.75,own));flex(p,n,a,g*w1*mix(.59,-.12,own));return;}")
r("flex(p,n,c,-g*w3*.35);","if(own>.5){flex(p,n,c,g*w3*f4(x,vec4(1.,1.2,1.2,1.2)));flex(p,n,b,g*w2*f4(x,vec4(1.,.8,.8,.85)));return;}\n flex(p,n,c,-g*w3*.35);")
r("uniform float uTw[2];","""void grip(inout vec3 p,inout vec3 n){float y=p.y;grip_(p,n);if(uGrip>0.&&aId>${D.names.length}.-.2&&y<1.1){ivec4 J=ivec4(aJ+.5);int k=p.x>0.?9:18;float w=dot(aW,vec4(greaterThanEqual(J,ivec4(k)))*vec4(lessThanEqual(J,ivec4(k+2))));p+=vec3(0.,.015,-.0163)*uGrip*w*(1.-smoothstep(.88,1.09,y));}}
uniform float uTw[2];""")
r("transformed=(skinM()*vec4(vRest+normal*form(vRest,normal,aC.g/255.,be),1.)).xyz;if(vRest.y>=.60)","transformed=(skinM()*vec4((vRest.y<.60?vRest:gP)+normal*form(vRest,normal,aC.g/255.,be),1.)).xyz;if(vRest.y>=.60)")
# one bit a movement no longer fits in 16
r("int h=int(aHid+.5);","int h=int(aHid);");r("const hid=new Uint16Array(n)","const hid=new Float32Array(n)")
# ---- movements
r("w:2.2,z:-.2,y:.62,az:.22,el:.42,k:.85}];","""w:2.2,z:-.2,y:.62,az:.22,el:.42,k:.85},
 {id:'bench',zh:'臥推',T:4,file:1,grip:1,arm:1,w:2.3,z:-.22,y:.62,az:.95,el:.30,k:.85},{id:'pushup',zh:'伏地挺身',T:3.4,file:1,grip:-1,arm:1,w:2.2,z:.55,y:.34,az:1.15,el:.20,k:.62},{id:'fly',zh:'啞鈴飛鳥',T:4.4,file:1,grip:1,arm:1,w:2.1,z:-.22,y:.62,az:.70,el:.42,k:.85},
 {id:'pullup',zh:'引體向上',T:4,file:1,grip:1,arm:1,w:1.7,z:0,y:1.15,az:2.6,el:.02,k:1.36},{id:'pulldown',zh:'滑輪下拉',T:4,file:1,grip:1,arm:1,w:1.9,z:.25,y:1.10,az:2.45,el:.06,k:1.30},{id:'row',zh:'坐姿划船',T:3.8,file:1,grip:1,arm:1,w:2.3,z:.42,y:.82,az:2.10,el:.12,k:.98},{id:'bentrow',zh:'俯身划船',T:3.6,file:1,grip:1,arm:1,w:1.75,z:.08,y:.75,az:2.30,el:.18,k:.95},{id:'shrug',zh:'聳肩',T:3,file:1,grip:1,arm:1,w:1.3,z:0,y:.90,az:2.70,k:1.02},
 {id:'ohp',zh:'肩推',T:4,file:1,grip:1,arm:1,w:1.75,z:.02,y:1.08,az:.62,el:.06,k:1.28},{id:'latraise',zh:'側平舉',T:3.6,file:1,grip:1,arm:1,w:1.9,z:0,y:.90,az:.45,k:1.02},
 {id:'curl',zh:'二頭彎舉',T:3.6,file:1,grip:1,arm:1,w:1.3,z:.05,y:.90,az:.60,k:1.02},{id:'pushdown',zh:'三頭下壓',T:3.4,file:1,grip:1,arm:1,w:1.9,z:.22,y:1.06,az:2.20,el:.08,k:1.26}];""")
i=s.index("const KIND=");j=s.index("\n",i);s=s[:i]+"""const TOOL={walk:'徒手',squat:'徒手',lunge:'徒手',calf:'徒手',bsquat:'槓鈴',rdl:'槓鈴',thrust:'槓鈴',press:'機械',legext:'機械',legcurl:'機械',hipabd:'機械',hipadd:'機械',pushup:'徒手',bench:'槓鈴',fly:'啞鈴',pullup:'單槓',pulldown:'機械',row:'機械',bentrow:'槓鈴',shrug:'啞鈴',ohp:'槓鈴',latraise:'啞鈴',curl:'啞鈴',pushdown:'機械'};
const PART=[['腿',['walk','squat','lunge','calf','bsquat','rdl','thrust','press','legext','legcurl','hipabd','hipadd']],['胸',['pushup','bench','fly']],['背',['pullup','pulldown','row','bentrow','shrug']],['肩',['ohp','latraise']],['手臂',['curl','pushdown']]],partOf=v=>PART.findIndex(p=>p[1].includes(v));
const AIM={walk:'整條腿',squat:'大腿前側',lunge:'大腿前側、臀',calf:'小腿',bsquat:'大腿前側、臀',rdl:'大腿後側、臀',thrust:'臀',press:'大腿前側、臀',legext:'大腿前側',legcurl:'大腿後側',hipabd:'臀側面',hipadd:'大腿內側',pushup:'胸、肩前側',bench:'胸、三頭',fly:'胸',pullup:'背闊、二頭',pulldown:'背闊',row:'背闊、中背',bentrow:'背闊、中背',shrug:'上斜方',ohp:'肩、三頭',latraise:'肩側面',curl:'上臂前側',pushdown:'上臂後側'};"""+s[j:]
# ---- sheet: pick a body part, then a movement
r("$('moves').innerHTML=KIND.map(([k,l])=>`<h3>${k}</h3><div>${l.map(i=>`<button data-v=\"${i}\"><b>${mv[i].zh}</b><span>${AIM[i]}</span></button>`).join('')}</div>`).join('');",
"$('moves').innerHTML=PART.map(([k,l])=>`<div>${l.map(i=>`<button data-v=\"${i}\"><b>${mv[i].zh}</b><span>${TOOL[i]} · ${AIM[i]}</span></button>`).join('')}</div>`).join('')+`<nav class=\"seg\" id=\"part\" aria-label=\"部位\">${PART.map(([k],i)=>`<button data-v=\"${i}\">${k}</button>`).join('')}</nav>`;\nconst partTab=v=>document.querySelectorAll('#moves>div').forEach((d,i)=>d.hidden=i!=v);let setPart;")
r("s.classList.toggle('on',o);s.inert=!o;","if(o){const p=partOf(want.id);partTab(p);setPart(p+'')}s.classList.toggle('on',o);s.inert=!o;")
r("document.querySelectorAll('#moves button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===v))}","document.querySelectorAll('#moves>div button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===v))}")
r("$('moves').onclick=e=>{const b=e.target.closest('button');if(b){","setPart=seg('part','0',partTab);partTab(0);\n$('moves').onclick=e=>{const b=e.target.closest('#moves>div button');if(b){")
# ---- close-up view follows the part being trained
r("l:[1.15,.05,.56,.44]};","l:[1.15,.05,.56,.44]},upper=m=>partOf(m.id)>0;")
r("if(k==='q'){az=mode.az||az;","if(k==='l'&&upper(mode)){const T_=sample(mode.frames,.25,PV)[B.thorax],lie=Math.abs(T_.q.x)>.45;az=mode.az;el=lie?mode.el:.10;zoom=.60;ty=T_.p.y+(lie?0:.10)}if(k==='q'){az=mode.az||az;")
r("to=new T.Vector3(0,ty,m.z)","to=new T.Vector3(0,ty,k==='l'&&upper(m)?PV[B.thorax].p.z:m.z)");r("PM=newPose(),C0=","PM=newPose(),PV=newPose(),C0=")
r("$('zh').textContent=g.zh;","document.querySelector('#view button[data-v=l]').textContent=upper(m)?'上身':'腿';$('zh').textContent=g.zh;")
r("hipadd:['打開','夾到最緊','打開']}","hipadd:['打開','夾到最緊','打開'],bench:['手伸直','槓鈴到胸口','手伸直'],pushup:['撐直','最低點','撐直'],fly:['合在胸前','開到最大','合在胸前'],pullup:['吊著','下巴過槓','吊著'],pulldown:['手伸直','拉到胸口','手伸直'],row:['手伸直','拉到肚子','手伸直'],bentrow:['手伸直','拉到肚子','手伸直'],shrug:['放鬆','提到最高','放鬆'],ohp:['在肩膀前','推到頭頂','在肩膀前'],latraise:['在身體旁','舉到肩高','在身體旁'],curl:['手伸直','彎到最多','手伸直'],pushdown:['手彎著','手伸直','手彎著']}")
r("walk:[[.10,'腳跟著地","""bench:[[.05,'手伸直，槓鈴在肩膀上方'],[.42,'慢慢放到胸口'],[.51,'槓鈴碰到胸口'],[.90,'往上推，胸和三頭一起用力'],[1.01,'手伸直，準備再放']],
pushup:[[.05,'手撐直，身體成一直線'],[.44,'身體往下，手肘往斜後方彎'],[.51,'最低點，胸口快碰到地'],[.90,'往上推，胸和三頭一起用力'],[1.01,'手撐直，準備再下']],
fly:[[.05,'啞鈴合在胸口上方'],[.44,'手往兩邊打開，手肘微彎'],[.53,'開到最大，胸口被拉長'],[.92,'像抱大樹一樣合起來'],[1.01,'合在胸口上方，準備再開']],
pullup:[[.05,'手伸直，吊在單槓上'],[.42,'把手肘往下拉，身體上升'],[.52,'最高點，下巴過槓'],[.94,'慢慢放下'],[1.01,'手伸直，準備再拉']],
pulldown:[[.05,'手伸直，肩膀往上放鬆'],[.42,'把手肘往下拉'],[.50,'拉到胸口上方'],[.94,'慢慢放回去'],[1.01,'手伸直，準備再拉']],
row:[[.05,'手伸直，肩膀往前放鬆'],[.40,'手肘往後拉，肩胛骨往中間夾'],[.50,'把手到肚子，背夾緊'],[.93,'慢慢放回去'],[1.01,'手伸直，準備再拉']],
bentrow:[[.05,'身體往前傾，手伸直'],[.40,'手肘往上往後拉'],[.48,'槓鈴碰到肚子，背夾緊'],[.92,'慢慢放下，背保持不動'],[1.01,'手伸直，準備再拉']],
shrug:[[.06,'手自然垂下，拿著啞鈴'],[.38,'肩膀往耳朵的方向提'],[.52,'提到最高，上斜方最用力'],[.90,'慢慢放下'],[1.01,'肩膀放鬆，準備再提']],
ohp:[[.05,'槓鈴在肩膀前面'],[.44,'往頭頂上推'],[.54,'手伸直，槓鈴在頭的正上方'],[.94,'慢慢放回肩膀前'],[1.01,'槓鈴在肩膀前，準備再推']],
latraise:[[.05,'啞鈴在身體兩旁'],[.42,'手往兩側抬高'],[.50,'到肩膀的高度，肩側面最用力'],[.92,'慢慢放下'],[1.01,'啞鈴在身體兩旁，準備再抬']],
curl:[[.05,'手伸直，上臂貼著身體'],[.42,'彎手肘，手心轉向上'],[.50,'彎到最多'],[.93,'慢慢放下'],[1.01,'手伸直，準備再彎']],
pushdown:[[.05,'手肘彎著，貼在身體旁邊'],[.38,'上臂不動，把手往下壓直'],[.48,'手伸直，三頭最用力'],[.92,'慢慢放回去'],[1.01,'手肘彎著，準備再壓']],
walk:[[.10,'腳跟著地""")
# the scale of the curve grows for muscles that go past 60 %
r("const TOP=60,relY=d=>amp(d)==='pct'?d.m/TOP:","let TOP=60;const relY=d=>amp(d)==='pct'?d.m/TOP:");r("const w=dat(D.groups[sel],mode),k=amp(w),y=a=>","const w=dat(D.groups[sel],mode),k=amp(w);TOP=Math.max(60,(w?.m||0)*1.03);const y=a=>")
r("for(const v of[20,40,60]){mk(","for(const v of TOP>85?[50,100]:[20,40,60])if(v<=TOP){mk(")
r("let b=-1,v=0;D.groups.forEach((g,i)=>{const d=g[m.id];if(d?.m>v&&d.tier!=='穩定'){v=d.m;b=i}});","let v=0,b=D.groups.findIndex(g=>g.key==={pullup:'ld',bentrow:'ld'}[m.id]);if(b<0)D.groups.forEach((g,i)=>{const d=g[m.id];if(d?.m>v&&(!d.tier||d.tier==='主力')){v=d.m;b=i}});")
# ---- equipment
r("  const KEYS=['rdl',",open('v11/equip2.js').read()+"  const KEYS=['rdl',");r("'hipabd','hipadd'];for(const k of KEYS)","'hipabd','hipadd','bench','fly','pullup','pulldown','row','bentrow','shrug','ohp','latraise','curl','pushdown'];for(const k of KEYS)")
r("const RIDE={\n","const RIDE={\n"+open('v11/ride2.js').read())
r("if(k!=='calf')wide=1;","if(k!=='calf')wide=Math.max(wide,['pullup','pulldown','row','pushdown','ohp'].includes(k)?2:1);");r("w=any>.01&&wide?1.75:1.1;","w=any>.01&&wide?(wide>1?2.3:1.75):1.1;")
r("near:.5,far:8}","near:.5,far:9}")
# ---- about
r("<h2>走路、深蹲以外的十個動作</h2>","<h2>走路、深蹲以外的動作</h2>");r("所以這十個動作的數字會偏低","所以這些動作的數字會偏低")
r("提踵是徒手站在踏階上。</p>","提踵是徒手站在踏階上。上半身的動作裡，肩胛骨會貼著肋骨滑動：手臂抬得越高，它轉得越多，大約是手臂角度的三分之一。</p>")
r("不是夾腿機。</li></ol></details>","""不是夾腿機。</li>
<li>臥推：${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC5295722/','Stastny 等人的回顧（2017）')}、${L_('https://doi.org/10.1038/s41598-025-98354-9','Fischer 等人（2025）')}、${L_('https://doi.org/10.3390/ijerph17197339','Rodríguez-Ridao 等人（2020）')}等 9 份，各研究差距很大。</li>
<li>伏地挺身：${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC9121296/','Kowalski 等人的回顧（2022）')}、${L_('https://doi.org/10.2478/hukin-2013-0070','Snarr 與 Esco（2013）')}、${L_('https://pmc.ncbi.nlm.nih.gov/articles/PMC4126284/','Calatayud 等人（2014）')}。</li>
<li>啞鈴飛鳥：${L_('https://doi.org/10.2478/hukin-2014-0127','Soncin 等人（2014）')}、${L_('https://doi.org/10.2478/hukin-2020-0033','Campos 等人（2020）')}。</li>
<li>引體向上：${L_('https://doi.org/10.1515/hukin-2017-0068','Snarr 等人（2017）')}、${L_('https://doi.org/10.1519/jsc.0b013e3181f1598c','Youdas 等人（2010）')}。</li>
<li>滑輪下拉：${L_('https://doi.org/10.52082/jssm.2026.934','Lu 等人（2026）')}、${L_('https://doi.org/10.1186/1476-5918-3-4','Lehman 等人（2004）')}、${L_('https://doi.org/10.3390/jfmk10030345','Buonsenso 等人（2025）')}。</li>
<li>坐姿划船：Lehman 等人（2004），量的是拉住不動 10 秒。</li>
<li>俯身划船：主力肌肉只有${L_('https://www.acefitness.org/continuing-education/certified/april-2018/6959/ace-sponsored-research-what-is-the-best-back-exercise/','ACE 的研究（2018）')}，數值只畫在圖上，所以這裡不寫 %。腹外斜肌取自核心肌群回顧。</li>
<li>聳肩：${L_('https://doi.org/10.4085/545-20','Henderson 等人（2021）')}、${L_('https://doi.org/10.2522/ptj.20070304','Andersen 等人（2008）')}。</li>
<li>肩推：Soncin 等人（2014）、Campos 等人（2020）、${L_('https://doi.org/10.70252/CUDK5288','Dicus 等人（2018）')}、${L_('https://doi.org/10.3390/jcm15103925','Kim 等人（2026）')}、${L_('https://www.acefitness.org/continuing-education/prosource/september-2014/4972/dynamite-delts-ace-research-identifies-top-shoulder-exercises/','ACE 的肩部研究（2014）')}。</li>
<li>側平舉：Campos 等人（2020）、Soncin 等人（2014）、ACE 的肩部研究（2014）；上斜方取自 ${L_('https://doi.org/10.1519/jsc.0b013e318239c38e','Sundstrup 等人（2012）')}。</li>
<li>二頭彎舉：${L_('https://doi.org/10.1186/s13102-026-01867-7','Uysal 等人（2026）')}、${L_('https://doi.org/10.3390/muscles4040045','Parpa 等人（2025）')}。</li>
<li>三頭下壓：${L_('https://doi.org/10.1589/jpts.34.335','Goto 等人（2022）')}。</li>
<li>沒有數字的上半身肌肉，作用照 ${L_('https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs','OpenStax 解剖生理學')}判斷。</li></ol></details>""")
open(O+'app.js','w').write(s)
# ---- page
def H(a,b):
    global h;assert h.count(a)==1,(h.count(a),a[:80]);h=h.replace(a,b)
H('十二個腿部動作可以切換','二十四個健身動作照部位選')
i=h.index('#moves h3{margin:14px');j=h.index('#moves div{display:grid');h=h[:i]+h[j:]
H('#moves div{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}','#moves>div{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}#moves>div[hidden]{display:none}#part{margin:14px auto 0;width:max-content;background:var(--well);box-shadow:none}#moves #part button{display:block;padding:0 20px;border-radius:99px;text-align:center;background:none}')
i=h.index('#moves h3{margin:10px');j=h.index('#moves div{grid-template-columns:repeat(3,1fr);gap:2px}');h=h[:i]+h[j:]
H('#moves div{grid-template-columns:repeat(3,1fr);gap:2px}','#moves>div{grid-template-columns:repeat(2,1fr);gap:2px}#moves #part button{padding:0 16px}')
open(O+'index.html','w').write(h)
for f in('body.bin','skin.bin','cloth.bin','walk.json'):shutil.copy('v11/web/'+f,O+f)
q=json.load(open(B+'rdl.json'));a=q['act'];a['tzm']=a['tz'];a['tzl']=a['tz'];json.dump(q,open(O+'rdl.json','w'),separators=(',',':'),ensure_ascii=False)
for m in'bench pushup fly pullup pulldown row bentrow shrug ohp latraise curl pushdown'.split():
    j=json.load(open('v11/mov/%s.json'%m));j['act']=json.load(open('v11/mov/%s.act.json'%m))
    if os.path.exists('v11/mov/%s.cloth.json'%m):j['cloth']=json.load(open('v11/mov/%s.cloth.json'%m));shutil.copy('v11/mov/%s.bin'%m,O+m+'.bin')
    json.dump(j,open(O+m+'.json','w'),separators=(',',':'),ensure_ascii=False)
