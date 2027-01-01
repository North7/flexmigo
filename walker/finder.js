// 從身體找動作：點一個部位，得到一整套（鬆開、練穩、練強），每個動作都能切換錯和對。現在只有腰。
// 第一次點「從身體找」才載入。打開時是 FX.guest：ui.js 的外殼讓開，鏡頭框用這裡的 box()；關掉就把原本的動作、畫面、速度還回去。
// 只看肌肉、不穿衣服：錯的姿勢是當場改骨架（finder-pose.js），衣服是照正確姿勢預先算好的，不會跟著變。
import{lumbar,hips,swing,arch,kneel}from './finder-pose.js';
await new Promise((ok,no)=>{const l=document.createElement('link');l.rel='stylesheet';l.href=new URL('finder.css',import.meta.url).href;l.onload=ok;l.onerror=()=>{l.remove();no(Error('finder.css'))};document.head.append(l)});
const FX=window.FX,{T,B,U,cam,ctl,mv}=FX,BODY=document.body,V=(x,y,z)=>new T.Vector3(x,y,z),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const I=d=>`<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`,IC={list:I('<path d="M9.5 6.5H20M9.5 12H20M9.5 17.5H20"/><path d="M4.8 6.5h.01M4.8 12h.01M4.8 17.5h.01" stroke-width="2.8"/>'),next:I('<path d="M9.5 5.5L16 12l-6.5 6.5"/>'),back:I('<path d="M14.5 5.5L8 12l6.5 6.5"/>'),x:I('<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>'),ok:I('<path d="M5 12.5l4.6 4.6L19 7.5"/>'),
 play:I('<path class="f" d="M8.5 5.8v12.4a.6.6 0 0 0 .9.5l9.8-6.2a.6.6 0 0 0 0-1L9.4 5.3a.6.6 0 0 0-.9.5z"/>'),pause:I('<path d="M9 6.5v11M15 6.5v11" stroke-width="2.6"/>'),turn:I('<path d="M4.5 12c0-2 3.4-3.6 7.5-3.6s7.5 1.6 7.5 3.6-3.4 3.6-7.5 3.6"/><path d="M14.5 12.9L11.8 15.6l2.7 2.7"/>')};

// ---------- 每個動作：key 最看得清楚的時刻；env 一次動作裡哪一段錯得最多；bad 怎麼錯；no／ok 一句話；src 這個錯法的出處；其餘是鏡頭
// 出處的細節在 research/健身動作標準要點.md、research/拉伸標準要點.md
const NASM='https://www.nasm.org/resource-center/exercise-library/',ACE='https://www.acefitness.org/resources/everyone/exercise-library/',NSCA=['NSCA','https://wiu.edu/coehs/healthwellness/documents/exercise_science/lift.pdf'];
const M={
 catcow:{key:.35,env:t=>sm(.06,.3,t)*(1-sm(.82,.98,t)),bad(P,k){kneel(P,.42*k);lumbar(P,.16*k)},no:'整個人往後坐，只有屁股在動',ok:'手和膝蓋不動，只讓背拱起、塌下',src:['UMass','https://www.ummhealth.org/health-library/back-exercises-cat-and-cow'],az:1.5,el:.08,w:1.7,z:.2},
 cobra:{key:.5,env:t=>sm(.08,.32,t)*(1-sm(.7,.93,t)),bad(P,k){arch(P,.42*k,1)},no:'手硬撐太高，腰被擠住',ok:'用背把胸口抬起來，手輕輕扶',src:['Yoga Journal','https://www.yogajournal.com/poses/cobra-pose-2/'],az:1.45,el:.1,w:1.9,z:0},
 child:{key:.5,env:t=>sm(.12,.4,t)*(1-sm(.66,.9,t)),dim:.8,bad(P,k){kneel(P,-.5*k,.2*k)},no:'屁股沒坐到腳跟，腰沒拉開',ok:'屁股往後坐到腳跟，背放鬆拉長',src:['Cleveland Clinic','https://health.clevelandclinic.org/childs-pose'],az:1.5,el:.1,w:1.8,z:.15},
 birddog:{key:.25,env:t=>Math.sin(2*Math.PI*t)**2,bad(P,k,t){lumbar(P,.36*k);const r=t<.5;swing(P,r?'R':'L',.34*k);swing(P,r?'L':'R',-.3*k,0)},no:'手腳抬太高，腰塌下去',ok:'手腳抬到和背一樣高，腰不動',src:['ACE',ACE+'14/bird-dog/'],az:1.5,el:.1,w:2.5,z:.14},
 deadbug:{key:.25,env:t=>Math.sin(2*Math.PI*t)**2,bad(P,k){lumbar(P,.6*k)},no:'腰離開地面，拱起來',ok:'腰貼著地，貼不住就別再放低',src:['NASM',NASM+'dead-bug'],az:1.55,el:.03,w:1.45,z:-.3},
 bsquat:{key:.5,env:t=>sm(.22,.48,t)*(1-sm(.52,.78,t)),bad(P,k){lumbar(P,-.46*k)},no:'蹲到底時，腰圓掉了',ok:'背打直；腰快圓就停，不用蹲更低',src:['Stronger by Science','https://www.strongerbyscience.com/how-to-squat/'],az:2.15,el:.06,w:1.5,h:1.95},
 deadlift:{key:.5,env:t=>sm(.12,.44,t)*(1-sm(.56,.85,t)),bad(P,k){lumbar(P,-.46*k)},no:'拉起來前，腰就圓了',ok:'先把背打直，再用腳踩地拉起來',src:['Stronger by Science','https://www.strongerbyscience.com/how-to-deadlift/'],az:1.5,el:.06,w:1.5,h:1.95,y:.7},
 rdl:{key:.5,env:t=>sm(.12,.44,t)*(1-sm(.56,.85,t)),bad(P,k){lumbar(P,-.42*k)},no:'彎下去時，腰圓掉了',ok:'背打直，屁股往後推；腰快圓就停',src:['ACE','https://www.acefitness.org/continuing-education/certified/may-2025/8865/the-ace-do-it-better-series-the-romanian-deadlift/'],az:1.5,el:.06,w:1.5,h:1.95,y:.7},
 backext:{key:.985,env:t=>sm(.72,.97,t)+1-sm(0,.2,t),bad(P,k){arch(P,.48*k)},no:'抬過頭，腰往後折',ok:'身體成一直線就停',src:['UNMC','https://www.unmc.edu/cfhl/_documents/back_extensions_transcript.txt'],az:1.5,el:.08,w:2,h:1.85,y:.84},
 press:{key:.5,env:t=>sm(.2,.48,t)*(1-sm(.54,.8,t)),bad(P,k){hips(P,V(0,.06*k,.045*k));lumbar(P,-.5*k)},no:'放太低，屁股離開椅墊，腰圓掉',ok:'腰和屁股貼著椅墊，貼不住就停',src:NSCA,az:1.45,el:.08,w:1.75,z:-.35},
 bridge:{key:.5,env:t=>sm(.1,.45,t)*(1-sm(.6,.9,t)),bad(P,k){hips(P,V(0,.055*k,0));lumbar(P,.34*k)},no:'屁股頂太高，腰往後折',ok:'肩、髖、膝成一直線就停',src:['NASM',NASM+'floor-bridge'],az:1.45,el:.1,w:1.75,z:-.62},
 lunge:{key:.25,env:t=>Math.sin(2*Math.PI*t)**2,bad(P,k){arch(P,-.5*k)},no:'蹲下去時，上身往前倒',ok:'上身直直往下，不往前倒',src:NSCA,az:1.5,el:.06,w:1.7,h:1.95},
 sideplank:{key:.5,env:()=>1,bad(P,k){hips(P,V(0,-.11*k,0))},no:'腰沒撐住，屁股往下掉',ok:'頭到腳一直線，撐不住就休息',src:['NASM',NASM+'side-plank'],az:0,el:.1,w:2.1}};
// 一整套的順序：鬆開 → 練穩 → 練強。會痠：背蹲換腿推、傳統硬舉換橋式（下背出力小很多）。在家：都是徒手，會痠不痠同一組
const SET=()=>[['鬆開',['catcow','cobra','child']],['練穩',['birddog','deadbug']],['練強',home?['lunge','bridge','sideplank']:sore?['press','bridge']:['bsquat','deadlift','rdl','backext']]],SEQ=()=>SET().flatMap(x=>x[1]);
// 點掛在骨頭上（靜止時的位置），z 的正負就是它在背面還是正面。只放有內容的部位
const DOT=[['腰','thorax',0,1.06,-.11]],WAIST=['thorax',0,1.06,-.06];
// 下背：被拉長的只寫「拉長背」，出力的寫產品裡的數字
const back=id=>{const d=FX.D.groups.find(g=>g.key==='ers')[id];return FX.STX[id]?.ers?'<em>拉長背</em>':!d?'':d.lv?`下背${d.lv}`:d.uv?'下背很低':d.m?`下背 ${Math.round(d.m)}%`:''};

// ---------- 只存在這台裝置：練強的日子、上次選健身房還是在家
const KEY='fxBackDays',dkey=d=>`${d.getFullYear()}-${d.getMonth()+1}-${d.getDate()}`,today=()=>dkey(new Date());let mem=[];
const days=()=>{try{mem=JSON.parse(localStorage.getItem(KEY))||mem}catch{}return mem},done=()=>days().includes(today());
const mark=()=>{if(done())return;mem=[...days(),today()].slice(-60);try{localStorage.setItem(KEY,JSON.stringify(mem))}catch{}};
const week=()=>{const d=new Date(),n=(d.getDay()+6)%7,L=days();return Array.from({length:n+1},(_,i)=>dkey(new Date(d.getFullYear(),d.getMonth(),d.getDate()-i))).filter(x=>L.includes(x)).length};
let home=false;try{home=localStorage.fxBackHome==='1'}catch{}

// ---------- 畫面
const b=document.createElement('section'),mk=document.createElement('div');b.id='fd';b.className='mist';b.setAttribute('aria-label','從身體找動作');mk.id='fdots';mk.className='off';
mk.innerHTML=DOT.map((d,i)=>`<button data-i="${i}"><span>${d[0]}</span></button>`).join('');BODY.append(mk,b);
BODY.insertAdjacentHTML('beforeend','<svg id="fring" viewBox="0 0 108 108" aria-hidden="true"><circle cx="54" cy="54" r="50"/></svg>');const ring=document.getElementById('fring');
const wide=()=>innerWidth>760,fit=()=>{tall=Math.min(b.firstChild.offsetHeight,innerHeight-(wide()?86:118));BODY.classList.toggle('fsolo',st!=='move'&&!wide()&&innerHeight-tall<250)};   // fsolo：手機上清單太高、放不下人，就只留清單
const box=()=>{const top=wide()?72:66,w=wide()?innerWidth-450:innerWidth,bot=wide()?innerHeight-30:innerHeight-tall-20,h=Math.max(wide()?180:120,bot-top);return{x:0,w,top,h,bot:top+h}};
let on=false,was=null,tall=200,st='',sore=false,asked=false,moved='',front=false,hist=[],cur=null,bad=1,k=0,kv=0,out=null,phase='',anim=null,last=-1,fail=false;
const head=(t,s='',x='')=>`<div class="hd">${hist.length?`<button class="bk" data-a="back" aria-label="上一步">${IC.back}</button>`:''}<h2 tabindex="-1">${t}${s?`<small>${s}</small>`:''}</h2>${x}</div>`;
const cell=id=>{const i=FX.MV.findIndex(m=>m.id===id);return`<button class="mv" data-m="${id}"><i class="th" style="--c:${i%8};--r:${i>>3}"></i><b>${mv[id].zh}</b><span>${back(id)}</span></button>`};
const Q1=['兩腿都痛、麻，或沒力','下體或肛門周圍沒感覺','大小便或性功能突然變了','胸口也痛','剛出過嚴重意外，例如車禍'],Q2=['發冷發熱，整個人不舒服','突然很痛，或很快變嚴重','晚上更痛，休息也沒比較好','咳嗽、打噴嚏、上大號時更痛','體重莫名變輕','背上有腫塊，或背的形狀變了','痛了幾週沒好，或影響日常生活'];
const ask=(n,L)=>head(n===1?'腰痠的同時，有這些嗎？':'那這些呢？',`${n} / 2 · 有就點一下`)+`<div class="qs">${L.map((q,i)=>`<button data-q="${n}${i}"><i></i>${q}</button>`).join('')}</div><button class="pill" data-a="none${n}">都沒有</button>`;
const A=(u,t)=>`<a href="${u}" target="_blank" rel="noopener">${t}</a>`,NHS=A('https://www.nhs.uk/conditions/back-pain/','英國 NHS 背痛頁'),NHS2=A('https://www.nhs.uk/live-well/exercise/physical-activity-guidelines-for-adults-aged-19-to-64/','NHS'),src=`<p class="ft">依據：${NHS}</p>`;
const S={
 home:()=>head('哪裡想練，或哪裡痠？','<span class="hint"></span>',`<button class="pp" data-a="turn" aria-label="轉到另一面">${IC.turn}</button>`),
 sore:()=>head('今天腰會痠嗎？')+`<div class="two"><button class="pill q" data-a="sno">不會</button><button class="pill q" data-a="syes">會</button></div>`,
 ask1:()=>ask(1,Q1),ask2:()=>ask(2,Q2),
 er:()=>head('先別練，現在去急診')+`<p>別自己開車，請人載你，或打 119。</p>${src}`,
 now:()=>head('先別練，今天就去看醫生')+src,
 doc:()=>head('先看醫生，再回來練')+src,
 list:()=>{const w=week(),n=SET();return head('腰的一套',done()?'今天練過了':'',`<button class="pill go" data-a="start">${IC.play}開始</button>`)+`<div class="sw day${sore?' ok':''}"><i></i><button data-a="sno" aria-pressed="${!sore}">今天不痠</button><button data-a="syes" aria-pressed="${sore}">今天會痠</button></div>
<div class="ls">${n.map(([t,L],i)=>`<h3><b>${i+1}</b>${t}${i<2?'':`<span class="sg"><button data-a="gym" aria-pressed="${!home}">健身房</button><button data-a="house" aria-pressed="${home}">在家</button></span><em class="wk" aria-label="這週練了 ${w} 天，至少 2 天">這週 <i class="${w>0?'on':''}"></i><i class="${w>1?'on':''}"></i></em>`}</h3><div class="g${i<2?'':moved}">${L.map(cell).join('')}</div>`).join('')}</div>
<p class="ft">${sore?'更痛就停，去看醫生。':home?'在家這組比較輕：下背最多 29%，傳統硬舉 80%。':'練強每週至少 2 天。'} <button data-a="why">依據與限制</button></p>`},
 why:()=>head('依據與限制')+`<div class="wy"><p>這是練習，不是治療。內容還沒有物理治療師看過。</p><p>下背的數字是肌肉出力佔全力多少，不是腰椎受的壓力。「拉長背」是照骨架算的，不寫數字。</p><p>每週至少練強 2 天，徒手也算：${NHS2}。在家這組下背最多 29%，傳統硬舉是 80%。</p><p>長期腰痛的人練背和臀，減痛比一般運動多一點，練滿 12–16 週的比較明顯：${A('https://pmc.ncbi.nlm.nih.gov/articles/PMC7940464/','8 個試驗、408 人')}。</p><p>先看醫生的情況：${NHS}。</p></div>`,
 move:()=>{const m=M[cur],L=SEQ(),G=SET(),n=L.indexOf(cur),nx=L[n+1],g=G.find(x=>x[1].includes(cur));
  return head(mv[cur].zh,`${g[0]} · 第 ${n+1} 個，共 ${L.length} 個`,`<button class="pp" data-a="pp" aria-label="播放或暫停">${IC.pause}</button>`).replace('aria-label="上一步">'+IC.back,'aria-label="回清單">'+IC.list)
  +`<div class="br" aria-hidden="true">${G.map(x=>`<span style="flex:${x[1].length}">${x[1].map(y=>`<i class="${L.indexOf(y)<n?'on':y===cur?'on now':''}"></i>`).join('')}</span>`).join('')}</div>
  <div class="sw"><i></i><button data-k="1">${IC.x}錯</button><button data-k="0">${IC.ok}對</button></div><p class="say" aria-live="polite"></p>
  <div class="nv">${n?`<button class="pp" data-m="${L[n-1]}" aria-label="上一個：${mv[L[n-1]].zh}">${IC.back}</button>`:''}<button class="pill" ${nx?`data-m="${nx}"`:'data-a="end"'}>${nx?`下一個：${mv[nx].zh}${IC.next}`:`${IC.ok}今天練完了`}</button></div>
  <p class="ft">依據：${A(m.src[1],m.src[0])}</p>`}};
function paint(s,noHist){if(st&&!noHist)hist.push(st);const from=b.offsetHeight,foc=b.contains(document.activeElement);st=s;last=-1;if(s==='home'){hist=[];front=false}
  b.innerHTML=`<div class="in">${S[s]()}</div>`;[...b.firstChild.children].forEach((e,i)=>e.style.setProperty('--n',i));b.scrollTop=0;if(foc)b.querySelector('h2').focus({preventScroll:true});
  fit();anim?.cancel();if(from&&!still)anim=b.animate([{height:from+'px'},{height:tall+'px'}],{duration:480,easing:'cubic-bezier(.25,1.15,.4,1)'});
  mk.classList.toggle('off',s!=='home');FX.refit();shot();if(s==='move')setBad(1)}
function setBad(v){bad=v;const w=b.querySelector('.sw');w.classList.toggle('ok',!v);w.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',+x.dataset.k===v));const p=b.querySelector('.say');p.textContent=fail?'這個動作沒載到，檢查網路後再點一次':M[cur][v?'no':'ok'];if(!still)p.animate([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:300});ring.classList.toggle('ok',!v)}

// ---------- 鏡頭
function aim(to,az,el,h,w){const f=box(),t=Math.tan(cam.fov*Math.PI/360),d=Math.max(h/(f.h/innerHeight)/2/t,w/(f.w/innerWidth)/2/t/cam.aspect);FX.flyTo(V(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)).multiplyScalar(d).add(to),to)}
function shot(){if(st==='home')aim(V(0,.88,0),front?-.42:2.72,.06,1.95,1);else if(st==='move'){const m=M[cur],o=mv[cur];aim(V(0,m.y||m.h?m.y||.85:Math.max(.34,(o.y||.5)*.95),m.z??o.z??0),m.az,m.el,m.h||.9,m.w)}else aim(V(0,1.06,0),2.72,.05,1.48,.6)}
addEventListener('resize',()=>{if(on)setTimeout(()=>{fit();FX.refit();shot()},60)});

// ---------- 走動作：走到看得最清楚的那一刻停住，錯和對之間用彈簧變形
const settled=()=>FX.settled&&FX.mode===FX.want,leave=()=>{if(cur&&Math.abs(k)>.01&&FX.mode.id===cur)out={id:cur,k,t:FX.phase};k=kv=0};
function open(id){leave();fail=false;cur=id;phase='go';paint('move',st==='move');FX.speed=1;FX.go(id);if(FX.mode.id===id&&settled()){phase='run';FX.seek(0);if(!FX.playing)FX.toggle()}}
function stand(){leave();cur=null;phase='stand';if(FX.want.id!=='squat')FX.go('squat')}
// 每一格畫之前，把錯的樣子加到骨架上；換下一個動作時，上一個的錯很快收掉，不會一格就跳直
function bend(P){if(out){out.k*=still?0:.86;if(Math.abs(out.k)<.004)out=null;else M[out.id].bad(P,out.k*M[out.id].env(out.t),out.t)}
  if(!cur||Math.abs(k)<.001||!settled()||FX.mode.id!==cur)return;const t=FX.phase;M[cur].bad(P,k*M[cur].env(t),t)}
const p3=V(0,0,0),nv=V(0,0,0),cv3=V(0,0,0),bone=n=>U.uB.value[B[n]],at=([n,x,y,z])=>{p3.set(x,y,z).applyMatrix4(bone(n)).project(cam);return[(p3.x+1)/2*innerWidth,(1-p3.y)/2*innerHeight]};
// 這個點朝不朝向鏡頭：1 正對、0 側面、-1 在背後
const face=([n,x,y,z])=>{const m=bone(n);p3.set(x,y,z).applyMatrix4(m);nv.set(0,0,Math.sign(z)).transformDirection(m);return nv.dot(cv3.copy(cam.position).sub(p3).normalize())};
let tp=0,rest=0;   // rest：沒在做動作的畫面（人體、問題、清單），全身退成灰色，只留腰的標記
function tick(){const now=performance.now(),dt=Math.min(.04,(now-tp)/1000);tp=now;U.uSel.value=-1;
  if(phase==='stand'&&FX.mode.id==='squat'&&settled()){FX.halt();FX.seek(0);phase=''}
  if(phase==='go'&&FX.mode.id===cur&&settled()){phase='run';FX.seek(0);if(!FX.playing)FX.toggle();FX.speed=Math.max(1,M[cur].key*FX.mode.T/2.2)}
  if(phase==='run'&&FX.phase>=M[cur].key){FX.halt();FX.seek(M[cur].key);phase='hold';FX.speed=1}
  const g=cur&&bad?1:0;if(still){k=g;kv=0}else{kv+=((g-k)*120-kv*17)*dt;k+=kv*dt}
  rest=cl(rest+(st==='move'?-1:1)*(still?1:dt/.6));if(rest){const a=U.uAct.value;U.uGy.value=Math.max(U.uGy.value,rest);for(let i=2;i<a.length;i++)if(a[i]<0){if(rest>.5)a[i]=0}else if(a[i]<1.5)a[i]*=1-rest}
  // 沒拉到位，被拉長的顏色也要跟著淡
  if(cur&&M[cur].dim&&FX.mode.id===cur&&settled()){const f=1-M[cur].dim*cl(k)*M[cur].env(FX.phase),a=U.uAct.value;for(let i=2;i<a.length;i++)if(a[i]>=4)a[i]=4+(a[i]-4)*f}
  if(st==='home'){DOT.forEach((d,i)=>{const[x,y]=at(d.slice(1)),e=mk.children[i],f=face(d.slice(1)),h=e.classList.contains('hid');e.style.transform=`translate(${x}px,${y}px)`;if(h?f>.09:f<.03){e.classList.toggle('hid',!h);e.tabIndex=h?0:-1}});
    const hn=b.querySelector('.hint'),s=mk.children[0].classList.contains('hid')?'「腰」在背面，把人轉過去點':'現在有「腰」，直接點身體';if(hn.textContent!==s)hn.textContent=s}
  const f=face(WAIST),show=st==='move'?settled()&&FX.mode.id===cur&&phase!=='go'&&f>-.5:st!=='home'&&phase!=='stand'&&f>.1;ring.classList.toggle('on',show);
  if(show){const[x,y]=at(WAIST),u=innerHeight/2/Math.tan(cam.fov*Math.PI/360)/cam.position.distanceTo(ctl.target);ring.style.transform=`translate(${x}px,${y}px) scale(${cl(.18*u/54,.4,1.5).toFixed(3)})`;if(st!=='move')ring.classList.remove('ok')}
  const pb=b.querySelector('[data-a=pp]');if(pb&&last!==FX.playing){last=FX.playing;pb.innerHTML=last?IC.pause:IC.play}}

// ---------- 操作
mk.onclick=e=>{if(e.target.closest('button'))paint('sore')};
let dn=null;const cv=FX.R.domElement;cv.addEventListener('pointerdown',e=>dn=[e.clientX,e.clientY]);
cv.addEventListener('pointerup',e=>{if(!on||st!=='home'||!dn||Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>6||mk.children[0].classList.contains('hid'))return;const[x,y]=at(DOT[0].slice(1));if(Math.hypot(x-e.clientX,y-e.clientY)<80)paint('sore')});
const plan=v=>{moved=st==='list'&&v!==sore&&!home?' new':'';sore=v;hist=['home'];paint('list',true);moved=''};
b.onclick=e=>{const x=e.target.closest('button');if(!x)return;const{a,q,m,k:kk}=x.dataset;
  if(m)return open(m);if(kk!=null)return setBad(+kk);
  if(q){if(b.querySelector('.qs .on'))return;x.classList.add('on');const n=q[0],i=+q[1],s=st;setTimeout(()=>{if(on&&st===s)paint(n==='1'?'er':i<2?'now':'doc')},260);return}
  if(a==='back'){const to=hist.pop();if(st==='move')stand();return paint(to,true)}
  if(a==='turn'){front=!mk.children[0].classList.contains('hid');return shot()}
  if(a==='pp'){phase='free';return FX.toggle()}
  if(a==='why')return paint('why');
  // 腰的一套永遠是同一頁；上一步直接回到人體
  if(a==='gym'||a==='house'){const v=a==='house';if(v===home)return;home=v;try{localStorage.fxBackHome=v?'1':'0'}catch{}moved=' new';paint('list',true);moved='';return}
  if(a==='sno')return plan(false);if(a==='syes')return asked?plan(true):paint('ask1');
  if(a==='none1')return paint('ask2');if(a==='none2'){asked=true;return plan(true)}
  if(a==='start')return open(SEQ()[0]);if(a==='end'){mark();stand();return plan(sore)}};
addEventListener('keydown',e=>{if(!on)return;if(e.key==='Escape'){e.preventDefault();toggle()}else if(e.key===' '&&st==='move'&&!e.target.closest?.('button,a')){e.preventDefault();phase='free';FX.toggle()}});

// ---------- 打開和關掉
const bf=document.getElementById('bf'),label=o=>{bf.setAttribute('aria-pressed',o);bf.setAttribute('aria-label',o?'關掉從身體找，回到原本的動作':'從身體找動作')};
export async function toggle(){
  if(on){on=false;out=null;FX.bend=null;FX.guest=null;Object.assign(FX.hooks,was.hooks);BODY.classList.remove('finder','fsolo');label(false);mk.classList.add('off');ring.classList.remove('on');cur=null;st='';hist=[];anim?.cancel();
    FX.speed=was.speed;FX.lay(was.lay);FX.look(was.look);U.uSel.value=FX.sel+1;if(FX.want.id!==was.id)FX.go(was.id);else if(FX.playing!==was.playing)FX.toggle();FX.hooks.change?.();FX.view('q');return}
  was={id:FX.want.id,playing:FX.playing,speed:FX.speed,look:FX.lookNow,lay:document.querySelector('#lay [aria-pressed=true]')?.dataset.v||'all',hooks:{frame:FX.hooks.frame,tap:FX.hooks.tap,fail:FX.hooks.fail}};
  on=true;tp=performance.now();k=kv=0;out=null;FX.guest={box};BODY.classList.add('finder');label(true);
  FX.hooks.tap=()=>{};FX.hooks.frame=()=>{was.hooks.frame?.();tick()};FX.hooks.fail=()=>{if(st!=='move')return;fail=true;setBad(bad);fail=false};FX.bend=bend;
  FX.lay('all');FX.look(2);stand();st='';paint('home');
  // 清單要的數字；平常早就在背景載好了
  Promise.all(Object.keys(M).map(id=>FX.load(mv[id]).catch(()=>{}))).then(()=>{if(on&&st==='list')paint('list',true)})}
// 檢查用（和 window.__w 一樣）：直接跳到某個動作、某種情況
export const peek={M,when(s,h){sore=s;home=h},open,paint,setBad,get s(){return{st,cur,bad,k,phase,t:FX.phase,on}},jump(id){leave();cur=id;phase='hold';paint('move',true)}};
