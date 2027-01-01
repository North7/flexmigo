// 從身體找動作：點一個部位，得到一整套（鬆開、練穩、練強），每個動作都能切換錯和對。每個部位的內容在 finder-parts.js。
// 第一次點「從身體找」才載入。打開時是 FX.guest：ui.js 的外殼讓開，鏡頭框用這裡的 box()；關掉就把原本的動作、畫面、速度還回去。
// 只看肌肉、不穿衣服：錯的姿勢是當場改骨架（finder-pose.js），衣服是照正確姿勢預先算好的，不會跟著變。
import{PARTS,A}from './finder-parts.js';
await new Promise((ok,no)=>{const l=document.createElement('link');l.rel='stylesheet';l.href=new URL('finder.css',import.meta.url).href;l.onload=ok;l.onerror=()=>{l.remove();no(Error('finder.css'))};document.head.append(l)});
const FX=window.FX,{T,B,U,cam,ctl,mv}=FX,BODY=document.body,V=(x,y,z)=>new T.Vector3(x,y,z),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const I=d=>`<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`,IC={list:I('<path d="M9.5 6.5H20M9.5 12H20M9.5 17.5H20"/><path d="M4.8 6.5h.01M4.8 12h.01M4.8 17.5h.01" stroke-width="2.8"/>'),next:I('<path d="M9.5 5.5L16 12l-6.5 6.5"/>'),back:I('<path d="M14.5 5.5L8 12l6.5 6.5"/>'),x:I('<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>'),ok:I('<path d="M5 12.5l4.6 4.6L19 7.5"/>'),
 play:I('<path class="f" d="M8.5 5.8v12.4a.6.6 0 0 0 .9.5l9.8-6.2a.6.6 0 0 0 0-1L9.4 5.3a.6.6 0 0 0-.9.5z"/>'),pause:I('<path d="M9 6.5v11M15 6.5v11" stroke-width="2.6"/>'),turn:I('<path d="M4.5 12c0-2 3.4-3.6 7.5-3.6s7.5 1.6 7.5 3.6-3.4 3.6-7.5 3.6"/><path d="M14.5 12.9L11.8 15.6l2.7 2.7"/>')};

// ---------- 現在是哪個部位（內容都在 finder-parts.js），今天痠不痠每個部位各記各的
let PT=PARTS[2];PARTS.forEach(p=>p.sore=p.asked=false);
const SET=()=>PT.set(home,PT.sore),SEQ=()=>SET().flatMap(x=>x[1]);

// ---------- 只存在這台裝置：練強的日子、上次選健身房還是在家
const dkey=d=>`${d.getFullYear()}-${d.getMonth()+1}-${d.getDate()}`,today=()=>dkey(new Date());const mem={};
const days=()=>{const K=PT.days;try{mem[K]=JSON.parse(localStorage.getItem(K))||mem[K]}catch{}return mem[K]||[]},done=()=>days().includes(today());
const mark=()=>{if(done())return;const K=PT.days;mem[K]=[...days(),today()].slice(-60);try{localStorage.setItem(K,JSON.stringify(mem[K]))}catch{}};
const week=()=>{const d=new Date(),n=(d.getDay()+6)%7,L=days();return Array.from({length:n+1},(_,i)=>dkey(new Date(d.getFullYear(),d.getMonth(),d.getDate()-i))).filter(x=>L.includes(x)).length};
let home=false;try{home=localStorage.fxBackHome==='1'}catch{}

// ---------- 畫面
const b=document.createElement('section'),mk=document.createElement('div');b.id='fd';b.className='mist';b.setAttribute('aria-label','從身體找動作');mk.id='fdots';mk.className='off';
mk.innerHTML=PARTS.map((p,i)=>`<button data-i="${i}"><span>${p.name}</span></button>`).join('');BODY.append(mk,b);
const ring=[0,1].map(()=>{BODY.insertAdjacentHTML('beforeend','<svg class="fring" viewBox="0 0 108 108" aria-hidden="true"><circle cx="54" cy="54" r="50"/></svg>');return BODY.lastElementChild});   // 膝蓋有兩個，所以圈備兩個
const wide=()=>innerWidth>760,fit=()=>{tall=Math.min(b.firstChild.offsetHeight,innerHeight-(wide()?86:118));BODY.classList.toggle('fsolo',st!=='move'&&!wide()&&innerHeight-tall<250)};   // fsolo：手機上清單太高、放不下人，就只留清單
const box=()=>{const top=wide()?72:66,w=wide()?innerWidth-450:innerWidth,bot=wide()?innerHeight-30:innerHeight-tall-20,h=Math.max(wide()?180:120,bot-top);return{x:0,w,top,h,bot:top+h}};
let on=false,was=null,tall=200,st='',moved='',front=false,hist=[],cur=null,bad=1,k=0,kv=0,out=null,phase='',tau=0,anim=null,last=-1,fail=false;
const head=(t,s='',x='')=>`<div class="hd">${hist.length?`<button class="bk" data-a="back" aria-label="上一步">${IC.back}</button>`:''}<h2 tabindex="-1">${t}${s?`<small>${s}</small>`:''}</h2>${x}</div>`;
const cell=id=>{const i=FX.MV.findIndex(m=>m.id===id);return`<button class="mv" data-m="${id}"><i class="th" style="--c:${i%8};--r:${i>>3}"></i><b>${(mv[id].zh.length>5?mv[id].sn||mv[id].zh:mv[id].zh).replace('拉伸','')}</b><span>${PT.num(id)}</span></button>`};
const ask=n=>head(n===1?PT.askT:'那這些呢？',`${n} / 2 · 有就點一下`)+`<div class="qs">${PT.ask[n-1].map(([q,r])=>`<button data-q="${r}"><i></i>${q}</button>`).join('')}</div><button class="pill" data-a="none${n}">都沒有</button>`,src=()=>`<p class="ft">依據：${PT.nhs}</p>`;
const S={
 home:()=>head('哪裡想練，或哪裡痠？','<span class="hint"></span>',`<button class="pp" data-a="turn" aria-label="轉到另一面">${IC.turn}</button>`),
 sore:()=>head(`今天${PT.name}會痠嗎？`)+`<div class="two"><button class="pill q" data-a="sno">不會</button><button class="pill q" data-a="syes">會</button></div>`,
 ask1:()=>ask(1),ask2:()=>ask(2),
 er:()=>head('先別練，現在去急診')+`<p>${PT.er}</p>${src()}`,
 now:()=>head('先別練，今天就去看醫生')+src(),
 doc:()=>head('先看醫生，再回來練')+src(),
 list:()=>{const w=week(),n=SET(),{sore}=PT,z=n.length-1,both=''+PT.set(true,sore)!==''+PT.set(false,sore);return head(PT.name+'的一套',[PT.sub?.(sore),done()?'今天練過了':''].filter(Boolean).join(' · '),`<button class="pill go" data-a="start">${IC.play}開始</button>`)+`<div class="sw day${sore?' ok':''}"><i></i><button data-a="sno" aria-pressed="${!sore}">今天不痠</button><button data-a="syes" aria-pressed="${sore}">今天會痠</button></div>
<div class="ls">${n.map(([t,L],i)=>`<h3>${z?`<b>${i+1}</b>`:''}${t}${i<z?'':`${both?`<span class="sg"><button data-a="gym" aria-pressed="${!home}">健身房</button><button data-a="house" aria-pressed="${home}">在家</button></span>`:''}<em class="wk" aria-label="這週練了 ${w} 天，至少 2 天">這週 <i class="${w>0?'on':''}"></i><i class="${w>1?'on':''}"></i></em>`}</h3><div class="g${i<z?'':moved}">${L.map(cell).join('')}</div>`).join('')}</div>
<p class="ft">${PT.foot(home,sore)} <button data-a="why">依據與限制</button></p>`},
 why:()=>head('依據與限制')+`<div class="wy"><p>這是練習，不是治療。內容還沒有物理治療師看過。</p>${PT.why}<p>先看醫生的情況：${PT.nhs}。</p></div>`,
 move:()=>{const m=PT.M[cur],L=SEQ(),G=SET(),n=L.indexOf(cur),nx=L[n+1],g=G.find(x=>x[1].includes(cur));
  return head(mv[cur].zh,`${g[0]} · 第 ${n+1} 個，共 ${L.length} 個`,`<button class="pp" data-a="pp" aria-label="播放或暫停">${IC.pause}</button>`).replace('aria-label="上一步">'+IC.back,'aria-label="回清單">'+IC.list)
  +`<div class="br" aria-hidden="true">${G.map(x=>`<span style="flex:${x[1].length}">${x[1].map(y=>`<i class="${L.indexOf(y)<n?'on':y===cur?'on now':''}"></i>`).join('')}</span>`).join('')}</div>
  <div class="sw"><i></i><button data-k="1">${IC.x}錯</button><button data-k="0">${IC.ok}對</button></div><p class="say" aria-live="polite"></p>
  <div class="nv">${n?`<button class="pp" data-m="${L[n-1]}" aria-label="上一個：${mv[L[n-1]].zh}">${IC.back}</button>`:''}<button class="pill" ${nx?`data-m="${nx}"`:'data-a="end"'}>${nx?`下一個：${mv[nx].zh}${IC.next}`:`${IC.ok}今天練完了`}</button></div>
  <p class="ft">依據：${A(m.src[1],m.src[0])}</p>`}};
function paint(s,noHist){if(st&&!noHist)hist.push(st);const from=b.offsetHeight,foc=b.contains(document.activeElement);st=s;last=-1;if(s==='home'){hist=[];front=false}
  b.innerHTML=`<div class="in">${S[s]()}</div>`;[...b.firstChild.children].forEach((e,i)=>e.style.setProperty('--n',i));b.scrollTop=0;if(foc)b.querySelector('h2').focus({preventScroll:true});
  fit();anim?.cancel();if(from&&!still)anim=b.animate([{height:from+'px'},{height:tall+'px'}],{duration:480,easing:'cubic-bezier(.25,1.15,.4,1)'});
  mk.classList.toggle('off',s!=='home');FX.refit();shot();if(s==='move')setBad(1)}
function setBad(v){bad=v;const w=b.querySelector('.sw');w.classList.toggle('ok',!v);w.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',+x.dataset.k===v));const p=b.querySelector('.say');p.textContent=fail?'這個動作沒載到，檢查網路後再點一次':PT.M[cur][v?'no':'ok'];if(!still)p.animate([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:300});ring.forEach(r=>r.classList.toggle('ok',!v))}

// ---------- 鏡頭
function aim(to,az,el,h,w){const f=box(),t=Math.tan(cam.fov*Math.PI/360),d=Math.max(h/(f.h/innerHeight)/2/t,w/(f.w/innerWidth)/2/t/cam.aspect);FX.flyTo(V(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)).multiplyScalar(d).add(to),to)}
function shot(){if(st==='home')aim(V(0,.88,0),front?-.42:2.72,.06,1.95,1);else if(st==='move'){const m=PT.M[cur],o=mv[cur];aim(V(0,m.y||m.h?m.y||.85:Math.max(.34,(o.y||.5)*.95),m.z??o.z??0),m.az,m.el,m.h||.9,m.w)}else{const[y,az,h,w]=PT.cam;aim(V(0,y,0),az,.05,h,w)}}
addEventListener('resize',()=>{if(on)setTimeout(()=>{fit();FX.refit();shot()},60)});

// ---------- 走動作：走到看得最清楚的那一刻停住，錯和對之間用彈簧變形
const settled=()=>FX.settled&&FX.mode===FX.want,leave=()=>{if(cur&&Math.abs(k)>.01&&FX.mode.id===cur)out={m:PT.M[cur],k,t:FX.phase};k=kv=0};
function open(id){leave();fail=false;cur=id;phase='go';paint('move',st==='move');FX.speed=1;FX.go(id);if(FX.mode.id===id&&settled()){phase='run';FX.seek(0);if(!FX.playing)FX.toggle()}}
function stand(){leave();cur=null;phase='stand';if(FX.want.id!=='squat')FX.go('squat')}
// 每一格畫之前，把錯的樣子加到骨架上；換下一個動作時，上一個的錯很快收掉，不會一格就跳直
function bend(P){if(out){out.k*=still?0:.86;if(Math.abs(out.k)<.004)out=null;else out.m.bad(P,out.k*out.m.env(out.t),out.t)}
  if(!cur||Math.abs(k)<.001||!settled()||FX.mode.id!==cur)return;const t=FX.phase,m=PT.M[cur];m.bad(P,k*m.env(t),t)}
const p3=V(0,0,0),nv=V(0,0,0),cv3=V(0,0,0),bone=n=>U.uB.value[B[n]],at=([n,x,y,z])=>{p3.set(x,y,z).applyMatrix4(bone(n)).project(cam);return[(p3.x+1)/2*innerWidth,(1-p3.y)/2*innerHeight]};
// 這個點朝不朝向鏡頭：1 正對、0 側面、-1 在背後
const face=([n,x,y,z])=>{const m=bone(n);p3.set(x,y,z).applyMatrix4(m);nv.set(0,0,Math.sign(z)).transformDirection(m);return nv.dot(cv3.copy(cam.position).sub(p3).normalize())};
let tp=0,rest=0;   // rest：沒在做動作的畫面（人體、問題、清單），全身退成灰色，只留那個部位的圈
function tick(){const m=cur&&PT.M[cur],now=performance.now(),dt=Math.min(.04,(now-tp)/1000);tp=now;U.uSel.value=-1;
  if(phase==='stand'&&FX.mode.id==='squat'&&settled()){FX.halt();FX.seek(0);phase=''}
  if(phase==='go'&&FX.mode.id===cur&&settled()){phase='run';FX.seek(0);if(!FX.playing)FX.toggle();FX.speed=Math.max(1,m.key*FX.mode.T/2.2)}
  const end=m?.half&&bad?m.half[0]:m?.key;if(phase==='run'&&FX.phase>=end){FX.halt();FX.seek(end);phase='hold';FX.speed=1;tau=.5}
  // 蹲淺：只在前面這一段來回，不走到最低
  if(m?.lo&&phase==='free'&&FX.playing&&FX.mode.id===cur){tau+=dt/FX.mode.T;FX.seek(m.lo*(1-Math.cos(2*Math.PI*tau))/2)}
  // 只做到一半：錯的時候停在一半的高度，播放時也只到一半；上去和下來各有自己的那一格，切換時不會繞過最高點
  if(m?.half&&FX.mode.id===cur&&settled()){const h=m.half,w=cl(k);if(phase==='hold')FX.seek(m.key+(h[0]-m.key)*w);
    else if(phase==='free'&&FX.playing){tau=(tau+dt/FX.mode.T)%1;const c=(1-Math.cos(2*Math.PI*tau))/2,q=tau<.5?h[0]*c:1-(1-h[1])*c;FX.seek(tau+(q-tau)*w)}}
  const g=cur&&bad?1:0;if(still){k=g;kv=0}else{kv+=((g-k)*120-kv*17)*dt;k+=kv*dt}
  rest=cl(rest+(st==='move'?-1:1)*(still?1:dt/.6));if(rest){const a=U.uAct.value;U.uGy.value=Math.max(U.uGy.value,rest);for(let i=2;i<a.length;i++)if(a[i]<0){if(rest>.5)a[i]=0}else if(a[i]<1.5)a[i]*=1-rest}
  // 沒拉到位，被拉長的顏色也要跟著淡
  if(m?.dim&&FX.mode.id===cur&&settled()){const f=1-m.dim*cl(k)*m.env(FX.phase),a=U.uAct.value;for(let i=2;i<a.length;i++)if(a[i]>=4)a[i]=4+(a[i]-4)*f}
  if(st==='home'){PARTS.forEach((p,i)=>{const[x,y]=at(p.dot),e=mk.children[i],f=face(p.dot),h=e.classList.contains('hid');e.style.transform=`translate(${x}px,${y}px)`;if(h?f>.09:f<.03){e.classList.toggle('hid',!h);e.tabIndex=h?0:-1}});
    const hn=b.querySelector('.hint'),hid=PARTS.filter((p,i)=>mk.children[i].classList.contains('hid')),s=(hid.length?'':'直接')+'點身體'+(hid.length?`，${hid[0].dot[3]<0?'背面':'正面'}還有${hid.map(p=>p.name).join('、')}`:'');if(hn.textContent!==s)hn.textContent=s}
  const rs=PT.ring(st==='move'?cur:'');ring.forEach((r,i)=>{const w=rs[i],f=w&&face(w),show=!!w&&(st==='move'?settled()&&FX.mode.id===cur&&phase!=='go'&&(PT.any||f>-.5):st!=='home'&&phase!=='stand'&&f>.1);r.classList.toggle('on',show);
    if(w){const[x,y]=at(w),u=innerHeight/2/Math.tan(cam.fov*Math.PI/360)/cam.position.distanceTo(ctl.target);r.style.transform=`translate(${x}px,${y}px) scale(${cl(PT.rad*u/54,.4,1.5).toFixed(3)})`;if(show&&st!=='move')r.classList.remove('ok')}});
  const pb=b.querySelector('[data-a=pp]');if(pb&&last!==FX.playing){last=FX.playing;pb.innerHTML=last?IC.pause:IC.play}}

// ---------- 操作
const pick=i=>{PT=PARTS[i];paint('sore');Promise.all(Object.keys(PT.M).map(id=>FX.load(mv[id]).catch(()=>{}))).then(()=>{if(on&&st==='list')paint('list',true)})};   // 清單要的數字；平常早就在背景載好了
mk.onclick=e=>{const x=e.target.closest('button');if(x)pick(+x.dataset.i)};
let dn=null;const cv=FX.R.domElement;cv.addEventListener('pointerdown',e=>dn=[e.clientX,e.clientY]);
// both 的部位從背後也點得到，但看得到點的優先
cv.addEventListener('pointerup',e=>{if(!on||st!=='home'||!dn||Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>6)return;const n=PARTS.map((p,i)=>[mk.children[i].classList.contains('hid')?(p.both?15:1e9):0,p,i]).map(([h,p,i])=>[h+Math.min(...[p.dot,...p.ring(''),...p.hit||[]].map(d=>{const[x,y]=at(d);return Math.hypot(x-e.clientX,y-e.clientY)})),i]).sort((a,b)=>a[0]-b[0])[0];if(n[0]<80)pick(n[1])});
const plan=v=>{const o=SEQ().join();PT.sore=v;moved=st==='list'&&SEQ().join()!==o?' new':'';hist=['home'];paint('list',true);moved=''};
b.onclick=e=>{const x=e.target.closest('button');if(!x)return;const{a,q,m,k:kk}=x.dataset;
  if(m)return open(m);if(kk!=null)return setBad(+kk);
  if(q){if(b.querySelector('.qs .on'))return;x.classList.add('on');const s=st;setTimeout(()=>{if(on&&st===s)paint(q)},260);return}
  if(a==='back'){const to=hist.pop();if(st==='move')stand();return paint(to,true)}
  if(a==='turn'){front=!mk.children[0].classList.contains('hid');return shot()}
  if(a==='pp'){const lo=PT.M[cur]?.lo;if(lo&&phase==='run')tau=Math.acos(cl(1-2*FX.phase/lo,-1))/2/Math.PI;const h=PT.M[cur]?.half;if(h&&phase==='run')tau=bad?Math.acos(cl(1-2*FX.phase/h[0],-1))/2/Math.PI:FX.phase;phase='free';return FX.toggle()}
  if(a==='why')return paint('why');
  // 一整套永遠是同一頁；上一步直接回到人體
  if(a==='gym'||a==='house'){const v=a==='house';if(v===home)return;home=v;try{localStorage.fxBackHome=v?'1':'0'}catch{}moved=' new';paint('list',true);moved='';return}
  if(a==='sno')return plan(false);if(a==='syes')return PT.asked?plan(true):paint('ask1');
  if(a==='none1')return paint('ask2');if(a==='none2'){PT.asked=true;return plan(true)}
  if(a==='start')return open(SEQ()[0]);if(a==='end'){mark();stand();return plan(PT.sore)}};
addEventListener('keydown',e=>{if(!on)return;if(e.key==='Escape'){e.preventDefault();toggle()}else if(e.key===' '&&st==='move'&&!e.target.closest?.('button,a')){e.preventDefault();phase='free';FX.toggle()}});

// ---------- 打開和關掉
const bf=document.getElementById('bf'),label=o=>{bf.setAttribute('aria-pressed',o);bf.setAttribute('aria-label',o?'關掉從身體找，回到原本的動作':'從身體找動作')};
export async function toggle(){
  if(on){on=false;out=null;FX.bend=null;FX.guest=null;Object.assign(FX.hooks,was.hooks);BODY.classList.remove('finder','fsolo');label(false);mk.classList.add('off');ring.forEach(r=>r.classList.remove('on'));cur=null;st='';hist=[];anim?.cancel();
    FX.speed=was.speed;FX.lay(was.lay);FX.look(was.look);U.uSel.value=FX.sel+1;if(FX.want.id!==was.id)FX.go(was.id);else if(FX.playing!==was.playing)FX.toggle();FX.hooks.change?.();FX.view('q');return}
  was={id:FX.want.id,playing:FX.playing,speed:FX.speed,look:FX.lookNow,lay:document.querySelector('#lay [aria-pressed=true]')?.dataset.v||'all',hooks:{frame:FX.hooks.frame,tap:FX.hooks.tap,fail:FX.hooks.fail}};
  on=true;tp=performance.now();k=kv=0;out=null;FX.guest={box};BODY.classList.add('finder');label(true);
  FX.hooks.tap=()=>{};FX.hooks.frame=()=>{was.hooks.frame?.();tick()};FX.hooks.fail=()=>{if(st!=='move')return;fail=true;setBad(bad);fail=false};FX.bend=bend;
  FX.lay('all');FX.look(2);stand();st='';paint('home');}
// 檢查用（和 window.__w 一樣）：直接跳到某個動作、某種情況
export const peek={get M(){return PT.M},get seq(){return SEQ()},part(i){PT=PARTS[i]},when(s,h){PT.sore=s;home=h},open,paint,setBad,get s(){return{st,cur,bad,k,phase,t:FX.phase,on}},jump(id){leave();cur=id;phase='hold';paint('move',true)}};
