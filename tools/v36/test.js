// the test page's own few buttons; the engine is app.js with the solver's skin and clothes added (see mkSolv there)
import './app.js';
const FX=window.FX,$=i=>document.getElementById(i),all=q=>document.querySelectorAll(q),press=(id,v)=>all('#'+id+' button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===String(v)));
const mb=re=>performance.getEntriesByType('resource').filter(e=>re.test(e.name)).reduce((a,e)=>a+(e.encodedBodySize||0),0)/1e6,q=new URLSearchParams(location.search);
const NAME={bsquat:'背蹲',frontsquat:'前蹲',goodmorning:'早安',ohp:'肩推',deadlift:'傳統硬舉',sumo:'相撲硬舉'},want={mv:NAME[q.get('mv')]?q.get('mv'):'bsquat',sex:q.has('m')?0:1,ver:1};let on=null,shown='',held=false,busy=false,opened=false,view='q';
await window.__w.show(want.mv,0);shown=want.mv;FX.view(view);   // dressed only once the clothes are unpacked (below)
// one movement, one body and one version at a time; what is not unpacked yet is waited for with the old picture still up
async function apply(){if(busy)return;busy=true;try{for(;;){const w={...want},same=()=>w.mv===want.mv&&w.sex===want.sex&&w.ver===want.ver;press('mv',w.mv);press('sex',w.sex);press('ver',w.ver);
  if(!on){await FX.body(!!w.sex)}
  let k=null;if(w.ver){$('fz').textContent='載入'+NAME[w.mv]+(w.sex?'（女生）':'（男生）');await window.__w.load(w.mv);k=await window.SOLVER(w.sex,w.mv);while(!k.ready()&&same())await new Promise(r=>setTimeout(r,30))}
  if(!same())continue;if(on){on.set(false);on=null}
  if(shown!==w.mv){const p=FX.playing;await window.__w.show(w.mv,0);shown=w.mv;FX.view(view);if(p&&!FX.playing)FX.toggle()}
  await FX.body(!!w.sex);if(!same())continue;if(k&&k.set(true))on=k;break}}finally{busy=false}say()}
for(const id of['mv','sex','ver'])all('#'+id+' button').forEach(b=>b.onclick=()=>{want[id]=id==='mv'?b.dataset.v:+b.dataset.v;apply()});
all('#vw button').forEach(b=>b.onclick=()=>{view=b.dataset.v;press('vw',view);FX.view(view)});press('vw',view);
$('pl').onclick=()=>{FX.toggle();$('pl').textContent=FX.playing?'暫停':'播放'};
$('ph').oninput=e=>{if(FX.playing){FX.toggle();$('pl').textContent='播放'}FX.seek(e.target.value/1000)};$('ph').onpointerdown=()=>held=true;addEventListener('pointerup',()=>held=false);
function say(){const d=(want.sex?'newf':'new')+'/'+want.mv+'/';$('fz').textContent=NAME[want.mv]+(want.sex?'（女生）':'（男生）')+(on?`新版，動作檔 ${mb(new RegExp('/'+d+want.mv)).toFixed(2)} MB，共用檔 ${mb(new RegExp('/'+d+'base')).toFixed(2)} MB`:'線上版')}
let t0=0,a=[];(function f(t){requestAnimationFrame(f);if(t0)a.push(t-t0);t0=t;if(document.hidden)a=[];if(!held)$('ph').value=FX.phase*1000;
 if(!opened&&FX.mv[want.mv].cloth?.tex){opened=true;FX.lay('skin');all('#ver button,#sex button,#mv button').forEach(b=>b.disabled=false);apply()}
 if(a.length>=60){const m=a.reduce((x,y)=>x+y)/a.length;$('fp').textContent=`每秒 ${Math.round(1000/m)} 格，最慢一格 ${Math.round(Math.max(...a))} 毫秒`;a=[]}})(0);
// for close looks: hold moment t with the camera at p looking at g
window.lk=async(t,p,g)=>{if(FX.playing)$('pl').click();$('xb').style.display='none';while(!on&&want.ver)await new Promise(r=>setTimeout(r,100));for(let i=0;i<2;i++){FX.seek(t);FX.cam.position.set(...p);FX.ctl.target.set(...g);FX.ctl.update();await new Promise(r=>setTimeout(r,i?1300:2400))}return [$('fz').textContent,FX.phase]};
