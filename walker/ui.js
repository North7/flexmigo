// The new shell. The engine (app.js) keeps doing the body, the movements and the numbers; everything a person touches is here.
import './app.js';
import {TIPS} from './tips.js';
import {breath,breathSrc,trim,WORD} from './breath.js';
const FX=window.FX,{D,MV,mv,TOOL,PART,GRP,IX,AIM,SAY,AXL,T,cam,ctl}=FX,G=D.groups;
const $=i=>document.getElementById(i),clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mod=x=>((x%1)+1)%1,mob=()=>innerWidth<=760,B=document.body,UI=$('ui'),nm=g=>g.zh.replace(/（.*/,'');

// ---------- icons: one stroke weight; a filled part is the thing the icon is about
const S=(d,x='')=>`<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${x}${d?`<path d="${d}"/>`:''}</svg>`;
const FIG='<g opacity=".36"><circle cx="12" cy="4.3" r="2"/><path d="M8 8.2h8l-1.2 6.6H9.2zM8 8.4l-2.4 5.6M16 8.4l2.4 5.6M10.2 14.8l-.6 6.7M13.8 14.8l.6 6.7"/></g>';
const IC={net:S('M4.6 9h14.8M4.6 15h14.8M12 3.8c-4.6 4.8-4.6 11.6 0 16.4M12 3.8c4.6 4.8 4.6 11.6 0 16.4','<circle cx="12" cy="12" r="8.2"/>'),play:S('','<path class="f" d="M8.2 5.3v13.4a.6.6 0 00.9.5l10.4-6.7a.6.6 0 000-1L9.1 4.8a.6.6 0 00-.9.5z"/>'),pause:S('M8.5 5.5v13M15.5 5.5v13'),chev:S('M7 10l5 5 5-5'),right:S('M9.5 7l5 5-5 5'),x:S('M6.5 6.5l11 11M17.5 6.5l-11 11'),
 search:S('M16.2 16.2L20 20','<circle cx="11" cy="11" r="6.2"/>'),info:S('M12 11v5M12 7.6v.1','<circle cx="12" cy="12" r="9"/>'),sun:S('M12 2.8v2M12 19.2v2M2.8 12h2M19.2 12h2M5.5 5.5l1.4 1.4M17.1 17.1l1.4 1.4M18.5 5.5l-1.4 1.4M6.9 17.1l-1.4 1.4','<circle cx="12" cy="12" r="4.2"/>'),
 skin:S('M8.6 4.4L3.8 7.2l1.9 3.3 2.1-1v10h8.4v-10l2.1 1 1.9-3.3-4.8-2.8c-.6 1.2-1.8 1.9-3.4 1.9s-2.8-.7-3.4-1.9z'),mus:S('M12 3c4.2 3.2 4.2 14.8 0 18c-4.2-3.2-4.2-14.8 0-18zM12 6.5v11M9.7 9.5c.5 1.6.5 3.4 0 5M14.3 9.5c-.5 1.6-.5 3.4 0 5'),
 bone:S('M8.6 15.4l6.8-6.8','<circle cx="6.7" cy="15.3" r="1.9"/><circle cx="8.7" cy="17.3" r="1.9"/><circle cx="15.3" cy="6.7" r="1.9"/><circle cx="17.3" cy="8.7" r="1.9"/>'),
 all:S('M3.4 12.4l8.6 4.4 8.6-4.4M3.4 16.2l8.6 4.4 8.6-4.4','<path class="f" d="M12 3.6l8.6 4.4-8.6 4.4-8.6-4.4z"/>'),deep:S('M12 3.6l8.6 4.4-8.6 4.4-8.6-4.4zM3.4 12.2l1.9 1M20.6 12.2l-1.9 1','<path class="f" d="M12 11.8l8.6 4.4-8.6 4.4-8.6-4.4z"/>'),
 half:S('','<circle cx="12" cy="12" r="8.2"/><path class="f" d="M12 3.8a8.2 8.2 0 010 16.4z"/>'),toon:S('M7 9h10M5.4 12.5h13.2M7 16h10','<circle cx="12" cy="12" r="8.2"/>'),real:S('','<circle cx="12" cy="12" r="8.2"/><path class="f" d="M14 4.3a8.2 8.2 0 010 15.4a11 11 0 000-15.4z"/>'),
 glass:S('','<circle cx="12" cy="12" r="8.2" stroke-dasharray="2.6 2.6"/><circle cx="12" cy="12" r="3.2"/>'),
 best:S('M5 9V6.5A1.5 1.5 0 016.5 5H9M15 5h2.5A1.5 1.5 0 0119 6.5V9M19 15v2.5a1.5 1.5 0 01-1.5 1.5H15M9 19H6.5A1.5 1.5 0 015 17.5V15','<circle class="f" cx="12" cy="12" r="2"/>'),near:S('M12 2.8v3M12 18.2v3M2.8 12h3M18.2 12h3','<circle cx="12" cy="12" r="5.5"/>'),
 plus:S('M12 6v12M6 12h12'),minus:S('M6 12h12'),
 bw:S('M12 8v6.5M6.5 9.5c3.5 1.5 7.5 1.5 11 0M12 14.5l-3.2 6M12 14.5l3.2 6','<circle cx="12" cy="4.6" r="2"/>'),bb:S('M2.5 12h19M6.5 7.5v9M17.5 7.5v9M4 9.5v5M20 9.5v5'),db:S('M9 12h6M8 8.5v7M16 8.5v7M5.5 10v4M18.5 10v4'),
 mc:S('M7 8.5h10M7 12h10M7 15.5h10','<rect x="7" y="4" width="10" height="16" rx="2"/>'),rk:S('M5 4.5v15.5M19 4.5v15.5M5 7h14M9.5 7v3.5M14.5 7v3.5')};
const PI=[S('',FIG+'<path stroke-width="2.7" d="M10.2 14.8l-.6 6.7M13.8 14.8l.6 6.7"/>'),S('',FIG+'<path class="f" d="M8.1 8.2h7.8l-.55 3H8.65z"/>'),S('',FIG+'<path stroke-width="2.2" d="M8.3 8.4l3.7 6 3.7-6"/>'),
 S('',FIG+'<circle class="f" cx="8" cy="8.5" r="1.7"/><circle class="f" cx="16" cy="8.5" r="1.7"/>'),S('',FIG+'<path stroke-width="2.7" d="M8 8.4l-2.4 5.6M16 8.4l2.4 5.6"/>'),S('',FIG+'<path class="f" d="M8.7 11.4h6.6l-.6 3.4H9.3z"/>'),S('M12 8.4v6.2M12 9.8l-4.4 5.6M12 9.8l4.4 5.6M4.8 19.6c1.8-3.3 4.9-5 7.2-5s5.4 1.7 7.2 5M6.6 19.6h10.8','<circle cx="12" cy="5.2" r="2"/>'),S('M8.9 8.2l1.7 6M9.3 9.6l5.4 3.2M10.6 14.2h6.6v6.2h2.2M10.6 14.2L7.4 19.9H3.4','<circle cx="8.2" cy="5" r="2"/>')];
const PALL=S('','<rect x="4.5" y="4.5" width="6" height="6" rx="1.6"/><rect x="13.5" y="4.5" width="6" height="6" rx="1.6"/><rect x="4.5" y="13.5" width="6" height="6" rx="1.6"/><rect x="13.5" y="13.5" width="6" height="6" rx="1.6"/>');

function seg(el,val,fn){const th=document.createElement('i');el.prepend(th);const bs=[...el.querySelectorAll('button')];
  const put=b=>{bs.forEach(x=>x.setAttribute('aria-pressed',x===b));if(b&&b.offsetWidth){th.style.width=b.offsetWidth+'px';th.style.transform=`translateX(${b.offsetLeft}px)`}th.style.opacity=b?1:0};
  const find=v=>bs.find(b=>b.dataset.v===String(v));bs.forEach(b=>b.onclick=()=>{put(b);fn(b.dataset.v)});put(find(val));new ResizeObserver(()=>put(bs.find(b=>b.getAttribute('aria-pressed')==='true'))).observe(el);return v=>put(find(v))}

// ---------- the effort ramp, same stops as the colours on the body
const RS=[[0,74,108,160],[11,47,174,151],[31,255,190,92],[50,255,138,48],[70,223,59,34],[100,223,59,34]];
const ramp=(v,a=1)=>{v=clamp(v,0,100);let i=1;while(RS[i][0]<v)i++;const A=RS[i-1],Z=RS[i],f=(v-A[0])/(Z[0]-A[0]||1);return`rgba(${[1,2,3].map(k=>Math.round(A[k]+(Z[k]-A[k])*f)).join()},${a})`};

// ---------- every muscle of the movement, in the order a person needs them: main, helper, holding still, the rest that works; idle and unknown ones are counted, not listed
const SECN=['','主力','輔助','穩定','其他有出力','幾乎沒用到','算不準'];SECN[-2]='主要拉長';SECN[-1]='次要拉長';
function rowsOf(m){const ix=IX[m.id]||{},out=[];G.forEach((g,i)=>{const d=FX.dat(g,m);if(!d)return;if(d.st)out.push({i,g,d:d.st,k:'str',sec:d.st.t-3,pk:-d.st.o});if(d.so)return;const k=FX.amp(d),t=ix[g.key]?.[0]||0,sec=t||(d.na?6:k==='pct'?(d.lv||d.m>=10?4:5):k==='beat'?4:5);out.push({i,g,d,k,sec,pk:k==='pct'?d.m+(d.inf?0:d.lv?1e3:d.nb?1500:2e3):k==='beat'?.5:0})});return out.sort((a,b)=>a.sec-b.sec||b.pk-a.pk)}
// v: place on the 0-100 ruler; t: what to write. Measured: a number. Computed: only the level, the meter is drawn paler. Timing only: a grey meter, no size claimed
function val(r,m,s,p){const d=r.d;if(d.na)return{v:0,t:'算不準',w:1};const a=FX.at(d.c,(p??m.t)+(m.two?s*.5:0));if(r.k==='str')return{v:a*d.v*(s?d.r:d.l)*100,t:d.lv,w:1,s:1};
  if(r.k==='pct'){let v=a*d.m;v*=(s?d.r:d.l)??(m.solo&&s?m.solo:1);return d.lv?{v,t:d.inf?'沒有實測':d.lv,w:1}:{v,t:(d.est?'約 ':'')+Math.round(v),u:1}}
  if(r.k==='tiny')return{v:2+3*a,t:'很低',w:1};return{v:a*40,t:d.tier||'時機',w:1,b:1}}
const midOf=m=>({walk:.61,lunge:.5,catcow:.5,child:.5,hipflexor:.5,hamstring:.5,figure4:.5,plantar:.5,calfwall:.5,doorway:.5,neckside:.5,shinstand:.5,siderot:.33,seatcalf:.46,quadstand:.5,wristflex:.5,crossarm:.5,triover:.5,sidebend:.5,lowlunge:0.5,triangle:0.5,sideangle:0.5,chaturanga:0.5,boat:0.5,pigeon:0.57,seatedfold:0.5,camel:0.5,mountain:0.5,forwardfold:0.57,butterfly:0.5,seatedtwist:0.5,highlunge:0.5,savasana:0.5}[m.id]||.46),axOf=m=>AXL[m.id]||['站直','最低點','站直'];
const grad=(r,m,s)=>{const a=[];for(let i=0;i<=30;i++){const x=val(r,m,s,i/30);a.push((x.s?`color-mix(in srgb,var(--str) ${Math.round(x.v)}%,transparent)`:x.b?`color-mix(in srgb,var(--dim) ${Math.round(x.v*2)}%,transparent)`:ramp(x.v,.14+.86*clamp(x.v/38)))+` ${(i/30*100).toFixed(1)}%`)}return`linear-gradient(90deg,${a.join()})`};

let cur=null,live=[],sided=false;
function build(){const m=FX.mode;cur=m;const rows=rowsOf(m);sided=!!(m.two||m.solo);const main=rows.filter(r=>r.sec<=4),rest=rows.filter(r=>r.sec>4),lr=sided?['左','右']:[''],tier=main.some(r=>r.sec<4);
  const head=(r,n)=>`<div class="sec${r.sec===4&&tier&&n>6?' more':''}"><h4>${r.sec===1?'<b>主力</b>':r.sec===-2?'<b class="s">主要拉長</b>':r.sec===4&&!tier?'有出力':SECN[r.sec]}<span>${n}</span></h4>`;let h='',s='',i=0,last=0;
  for(const r of main){if(r.sec!==last){const n=main.filter(x=>x.sec===r.sec).length;h+=(last?'</div>':'')+head(r,n);s+=(last?'</div>':'')+head(r,n);last=r.sec}
    const cls=r.k==='str'?' str':r.d.lv||r.d.nb||r.k==='tiny'?' est':r.k==='beat'?' beat':'',pk=r.k==='pct'&&!r.d.lv?`<i class="pk" style="--m:${Math.ceil(r.d.m/100*24)/24*100}%"></i>`:'';
    h+=`<button class="row${cls}" data-i="${r.i}" style="--i:${i}"><span class="nm">${nm(r.g)}</span><span class="mt">${lr.map(l=>`${l?`<span class="lr"><span>${l}</span>`:''}<i class="tr"><i class="fl"></i>${pk}</i>${l?'</span>':''}`).join('')}</span><em class="vv"></em></button>`;
    s+=`<button class="srow${cls}" data-i="${r.i}" style="--i:${i++}"><span class="nm">${nm(r.g)}</span><span class="st${sided?' two':''}">${lr.map((l,k)=>`<i style="background-image:${grad(r,m,k)}"></i>`).join('')}</span><em class="vv"></em></button>`}
  if(last){h+='</div>';s+='</div>'}
  if(rest.length){const a=rest.filter(r=>r.sec===5).length,b=rest.length-a;h+=`<button id="rest" aria-expanded="false">另外 ${[a&&`${a} 塊幾乎沒用到`,b&&`${b} 塊算不準`].filter(Boolean).join('、')}${IC.chev}</button><div id="restl" hidden>${rest.map(r=>`<button data-i="${r.i}">${nm(r.g)}</button>`).join('')}</div>`}
  const ax=axOf(m),mid=midOf(m);$('mtr').innerHTML=h||'<p style="margin:12px 0;line-height:1.7">地板托住全身，沒有一塊肌肉需要用力，也沒有一塊被拉長。</p>';B.classList.toggle('resting',!h);$('scr').innerHTML=`<div id="sax"><span style="left:0">${ax[0]}</span><span style="left:${mid*100}%">${ax[1]}</span><span style="left:100%">${ax[2]}</span></div><div id="sbody"><i id="ph"></i>${s}</div>`;
  {const n=main.filter(r=>r.k==='str').length,w=main.length-n,x=!!FX.STX[m.id];B.classList.toggle('strm',x);$('dh').firstElementChild.textContent=x?'拉長與出力':'肌肉出力';$('dn').textContent=n?`${n} 塊被拉長${w?`，${w} 塊出力`:''}`:main.length?main.length+' 塊在用力':'全身放鬆'}
  const A=$('mtr').querySelectorAll('.row'),Z=$('scr').querySelectorAll('.srow');live=main;main.forEach((r,k)=>{r.el=A[k];r.se=Z[k];r.fl=[...A[k].querySelectorAll('.fl')];r.vv=A[k].querySelector('.vv');r.sv=Z[k].querySelector('.vv');r.q=[-1,-1];r.tx=''});
  $('axl').innerHTML=`<span style="left:0">${ax[0]}</span><span style="left:${mid*100}%">${ax[1]}</span><span style="left:100%">${ax[2]}</span>`;$('tks').innerHTML=SAY[m.id].slice(0,-1).map(z=>`<i style="left:${z[0]*100}%"></i>`).join('');
  $('rail').setAttribute('aria-label',m.zh+'一次的進度');lastCue='';cueRoom();title()}
const mark=()=>{const i=String(FX.sel);document.querySelectorAll('#mtr [data-i],#scr [data-i]').forEach(e=>e.setAttribute('aria-pressed',e.dataset.i===i))};
// 名稱下面放這個動作最重要的一句（tips.js，出處在右上角的資料來源裡）；沒有提示的動作照舊寫器材和部位
function title(){const m=FX.want,x=TIPS[m.id],e=$('ts'),s=x?x[0]:`${TOOL[m.id]} · ${AIM[m.id]}`;$('tn').textContent=m.zh;if(e.textContent!==s){e.textContent=s;e.className=x?'tip':'';void e.offsetWidth;e.classList.add('in')}$('ttl').querySelector('.pi').innerHTML=PI[FX.partOf(m.id)];$('ttl').classList.toggle('wait',m!==FX.mode)}

// ---------- what is on show: six pictures side by side, clothed, muscles as they look, muscles as a diagram, one even net, see-through, and bones. One tap each.
// Only the two muscle pictures have one more choice, how deep to look (surface, half cut away, deep layer); so 1 + 3 + 3 + 1 + 1 + 1 = 10 pictures, none twice.
// The buttons are small pictures of the effect itself, drawn by the engine (looks-d.jpg / looks-l.jpg, 9 in a row); the line icons stand in until that sheet has arrived.
const disp={what:'toon',depth:'all',mus:2},isMus=w=>w==='toon'||w==='real';
function readDisp(){const l=document.querySelector('#lay [aria-pressed=true]')?.dataset.v||'all',k=FX.lookNow;disp.what=l==='skin'?'skin':l==='bone'?'bone':k===1?'xray':k===2?FX.netOn&&l==='all'?'net':'toon':'real';if(isMus(disp.what)){disp.depth=l;disp.mus=k}}
function applyDisp(){const w=disp.what;net(w==='net');if(isMus(w))disp.mus=w==='toon'?2:0;FX.lay(isMus(w)?disp.depth:w==='xray'||w==='net'?'all':w);if(w!=='skin')FX.look(w==='xray'?1:w==='net'?2:disp.mus);paintTools();later()}
// the net is fetched the first time it is chosen; until it is there the diagram stands in, and its button breathes
function net(on){const b=()=>$('tools').querySelector('[data-w=net]');if(!on||FX.netReady)return FX.net(on);b()?.classList.add('wait');cueHold=0;FX.net(true).catch(e=>{console.error(e);if(disp.what==='net'){disp.what='toon';disp.depth='all';applyDisp();cueHold=performance.now()+5000;lastCue='';$('cue').textContent='網格沒載到，檢查網路後再點一次'}}).finally(()=>b()?.classList.remove('wait'))}
const TB=(a,k,l,ic,n)=>`<button class="tb" data-${a}="${k}" aria-label="${l}" title="${l}">${n==null?'':`<i class="lk" style="--k:${n}"></i>`}${ic}<span>${l}</span></button>`;
function tools(){$('tools').innerHTML=`<div class="grp">${TB('w','skin','外觀',IC.skin,0)+TB('w','real','寫實',IC.real,2)+TB('w','toon','圖解',IC.toon,1)+TB('w','net','網格',IC.net,8)+TB('w','xray','透視',IC.glass,3)+TB('w','bone','骨骼',IC.bone,4)}<div class="pop mist" id="mp"><h6>看多深</h6><div>${[['all','表層',5],['half','半剖',6],['deep','深層',7]].map(([k,l,n])=>`<button data-d="${k}"><i class="lk" style="--k:${n}"></i>${IC[k]}${l}</button>`).join('')}</div></div></div><hr><div class="grp">${TB('c','q','最佳視角',IC.best)+TB('c','l','近看',IC.near)+TB('c','+','放大',IC.plus)+TB('c','-','縮小',IC.minus)}</div>`;paintTools()}
function paintTools(){const t=$('tools');t.querySelectorAll('[data-w]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.w===disp.what));t.querySelectorAll('[data-d]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.d===disp.depth));
  const v=FX.viewNow;t.querySelectorAll('[data-c]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.c===v))}
const pop=o=>$('mp')?.classList.toggle('on',o);
$('tools').onclick=e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.w){const was=disp.what,open=$('mp').classList.contains('on');disp.what=d.w;applyDisp();pop(isMus(d.w)&&(was===d.w?!open:isMus(was)?open:true))}
  else if(d.d){disp.depth=d.d;applyDisp()}
  else if(d.c==='q'||d.c==='l'){orb.go=null;orb.vaz=0;FX.view(d.c);paintTools()}else if(d.c==='+'||d.c==='-'){read();orb.go={r:clamp(sph.radius*(d.c==='+'?.72:1.39),.5,9)};FX.free();paintTools()}};
addEventListener('pointerdown',e=>{if(!e.target.closest('#tools .grp:first-child'))pop(false);if(!e.target.closest('#srcp,#bsrc'))src(false)},true);

// ---------- turning the figure: a turntable. Sideways goes round the body; dragging down looks from higher up, dragging up from lower, and it stops before the view turns over; two fingers zoom and slide. Nothing rolls.
ctl.enabled=false;ctl.noRotate=ctl.noZoom=ctl.noPan=true;
const sph=new T.Spherical,v3=new T.Vector3,v4=new T.Vector3,orb={vaz:0,go:null,t:performance.now()},cv=FX.R.domElement,pts=new Map;let moved=0,stamp=0;
const read=()=>sph.setFromVector3(v3.copy(cam.position).sub(ctl.target)),write=()=>{sph.phi=clamp(sph.phi,.07,1.83);sph.radius=clamp(sph.radius,.5,9);cam.position.setFromSpherical(sph).add(ctl.target);cam.up.set(0,1,0);cam.lookAt(ctl.target)};
const turn=(a,e=0)=>{read();sph.theta+=a;sph.phi-=e;write()};
const slide=(dx,dy)=>{read();const s=sph.radius*2*Math.tan(cam.fov*Math.PI/360)/innerHeight;v3.setFromMatrixColumn(cam.matrixWorld,0);v4.setFromMatrixColumn(cam.matrixWorld,1);const t=ctl.target;t.addScaledVector(v3,-dx*s).addScaledVector(v4,dy*s);t.set(clamp(t.x,-.9,.9),clamp(t.y,.05,1.9),clamp(t.z,-1.3,1.3));write()};
// mouse and pen come as pointer events, one pointer at a time. Fingers are read below from the touch events instead
cv.addEventListener('pointerdown',e=>{if(e.pointerType==='touch')return;pts.clear();pts.set(e.pointerId,[e.clientX,e.clientY]);try{cv.setPointerCapture(e.pointerId)}catch{}moved=0;orb.vaz=0;orb.go=null});
cv.addEventListener('pointermove',e=>{const p=pts.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];moved+=Math.abs(dx)+Math.abs(dy);if(moved<6)return;if(FX.viewNow||FX.flying){FX.free();paintTools()}
  if(pts.size>1){const o=[...pts.entries()].find(x=>x[0]!==e.pointerId)[1],d0=Math.hypot(p[0]-o[0],p[1]-o[1]),d1=Math.hypot(e.clientX-o[0],e.clientY-o[1]);read();sph.radius*=d0/Math.max(d1,1);write();slide(dx/2,dy/2)}
  else if(e.buttons&2||e.shiftKey)slide(dx,dy);
  else{const k=Math.PI*1.15/clamp(innerWidth,360,760),now=performance.now(),a=-dx*k;turn(a,Math.abs(dy)<Math.abs(dx)*.45?0:dy*k*.7);orb.vaz=.6*orb.vaz+.4*a/Math.max(.008,(now-stamp)/1000);stamp=now}
  p[0]=e.clientX;p[1]=e.clientY});
const up=e=>{pts.delete(e.pointerId);if(performance.now()-stamp>90)orb.vaz=0};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
// fingers: every event carries the list of fingers that are on the figure right now, so one that left unnoticed cannot stay behind and turn a one-finger drag into a pinch.
// One finger turns (sideways) or tilts (up and down); two fingers zoom by the change of their distance and slide by the move of their middle.
let tp=null;const fingers=l=>l.length<2?{n:1,x:l[0].clientX,y:l[0].clientY,d:0}:{n:2,x:(l[0].clientX+l[1].clientX)/2,y:(l[0].clientY+l[1].clientY)/2,d:Math.hypot(l[0].clientX-l[1].clientX,l[0].clientY-l[1].clientY)};
cv.addEventListener('touchstart',e=>{tp=fingers(e.targetTouches);if(tp.n===1)moved=0;orb.vaz=0;orb.go=null},{passive:true});
cv.addEventListener('touchmove',e=>{e.preventDefault();if(!e.targetTouches.length)return;const t=fingers(e.targetTouches);if(!tp||tp.n!==t.n){tp=t;return}const dx=t.x-tp.x,dy=t.y-tp.y;moved+=Math.abs(dx)+Math.abs(dy)+Math.abs(t.d-tp.d);if(moved<6)return;if(FX.viewNow||FX.flying){FX.free();paintTools()}
  if(t.n>1){if(tp.d>8&&t.d>8){read();sph.radius*=tp.d/t.d;write()}slide(dx,dy);orb.vaz=0}
  else{const k=Math.PI*1.15/clamp(innerWidth,360,760),now=performance.now(),ax=Math.abs(dx),ay=Math.abs(dy),a=ax<ay*.4?0:-dx*k;turn(a,ay<ax*.4?0:dy*k*.7);orb.vaz=.6*orb.vaz+.4*a/Math.max(.008,(now-stamp)/1000);stamp=now}
  tp=t},{passive:false});
const tend=e=>{tp=e.targetTouches.length?fingers(e.targetTouches):null;if(!tp&&performance.now()-stamp>90)orb.vaz=0;if(tp)orb.vaz=0};cv.addEventListener('touchend',tend);cv.addEventListener('touchcancel',tend);
addEventListener('gesturestart',e=>e.preventDefault());cv.addEventListener('contextmenu',e=>e.preventDefault());
cv.addEventListener('wheel',e=>{e.preventDefault();read();sph.radius*=Math.exp(e.deltaY*(e.ctrlKey?.01:.0013));write();orb.go=null;if(FX.viewNow){FX.free();paintTools()}},{passive:false});
cv.addEventListener('dblclick',()=>{if(FX.guest)return;FX.view('q');paintTools()});
// the dial under the feet shows which way the body faces and turns it by hand; its four marks are the four sides
{const d=$('dl');let h='';for(let k=-6;k<=30;k++){const a=k*15;h+=`<i class="${k%6?'':'b'}" style="left:${a/3.6}%"></i>`;if(k%6===0)h+=`<span data-a="${a}" style="left:${a/3.6}%">${['正面','側面','背面','側面'][((k/6)%4+4)%4]}</span>`}d.innerHTML=h;
  const dial=$('dial');let dn=null,mv2=0;dial.onpointerdown=e=>{dial.setPointerCapture(e.pointerId);dn=e.clientX;mv2=0;orb.vaz=0;orb.go=null};
  dial.onpointermove=e=>{if(dn==null)return;const dx=e.clientX-dn;dn=e.clientX;mv2+=Math.abs(dx);if(mv2<4)return;if(FX.viewNow||FX.flying){FX.free();paintTools()}turn(-dx/(dial.clientWidth*2)*2*Math.PI)};
  dial.onpointerup=e=>{dn=null;if(mv2<4){const r=dial.getBoundingClientRect();read();const a=sph.theta+(e.clientX-r.left-r.width/2)/(r.width*2)*2*Math.PI;orb.go={az:Math.round(a/(Math.PI/2))*Math.PI/2};FX.free();paintTools()}};
  dial.onkeydown=e=>{const k={ArrowLeft:-1,ArrowRight:1}[e.key];if(k){e.preventDefault();FX.free();turn(k*Math.PI/12)}}}
function orbit(dt){if(pts.size||FX.flying){orb.go=FX.flying?null:orb.go;return}
  if(orb.go){read();const g=1-Math.exp(-dt*9);let done=true;if(orb.go.az!=null){const d=orb.go.az-sph.theta;sph.theta+=d*g;if(Math.abs(d)>.004)done=false}if(orb.go.r!=null){const d=orb.go.r-sph.radius;sph.radius+=d*g;if(Math.abs(d)>.004)done=false}write();if(done)orb.go=null}
  else if(Math.abs(orb.vaz)>.02){turn(orb.vaz*dt);orb.vaz*=Math.exp(-dt*4.5)}}

// ---------- one muscle: its number now, its curve over the repetition, where the number comes from, and where else it works
let detOn=false,dd=null;
const choose=(i,s)=>{FX.pick(i,s??FX.side);openDet()};
// what lies below the edge of the card: the next heading out of sight, if there is one
const below=()=>{const e=$('det'),y=e.getBoundingClientRect().bottom-60;return[...e.querySelectorAll('h5')].find(h=>h.getBoundingClientRect().top>y)};
const moreTick=()=>{const e=$('det'),b=$('dmo');if(!b)return;e.classList.toggle('sc',e.scrollTop>6);const o=e.scrollHeight-e.clientHeight-e.scrollTop>24,t=o&&below();e.classList.toggle('mo',o);if(o)b.querySelector('span').textContent=t?t.textContent:'往下還有'};$('det').onscroll=moreTick;
function openDet(){const o=detOn;detOn=true;drawDet();if(!o){$('det').scrollTop=0;moreTick()}place();$('det').classList.add('on');paintTools();later()}
// on a phone the card is put away by pulling its top edge down, like any sheet there
function pullDown(h){h.onpointerdown=e=>{if(!mob()||e.target.closest('button'))return;const c=$('det'),y0=e.clientY,t0=e.timeStamp;let d=0;h.setPointerCapture(e.pointerId);c.classList.add('drag');h.onpointermove=v=>{d=Math.max(0,v.clientY-y0);c.style.transform=`translateY(${d}px)`};h.onpointerup=h.onpointercancel=v=>{h.onpointermove=h.onpointerup=h.onpointercancel=null;c.classList.remove('drag');c.style.transform='';if(v.type==='pointerup'&&(d>90||d>24&&d/(v.timeStamp-t0)>.5))closeDet()}}}
function closeDet(){if(!detOn)return;detOn=false;$('det').classList.remove('on');later()}
function drawDet(){const g=G[FX.sel],m=FX.mode,d=FX.dat(g,m),k=FX.amp(d),two=m.two||m.solo,L=FX.find([g.key]),n=L.filter(x=>x.t<3).length,[z1,z2]=g.zh.split('（'),ax=axOf(m);let o=L.slice(0,5);const me=L.find(x=>x.m===m);if(me&&!o.includes(me))o=[...o.slice(0,4),me];const Y=FX.strOf([g.key]).filter(x=>x.m!==m).slice(0,4);
  const E=d?.st,kind=!d?'':E?(d.so?SECN[E.t-3]+'，照骨架算，只分主要和次要':'一段被拉長，另一段出力'):d.na?'推算不準，不給大小':d.lv?(d.inf?'依相近動作和解剖推論，只有等級':'力學推算，只分等級'):k==='pct'?(d.nb?'依旁邊肌肉的實測推估，當參考':d.calc?'力學推算':d.near?'相近動作的實測，當參考':'實測，佔全力的比例')+(d.est&&!d.calc?' · 時機是推估':''):k==='tiny'?(d.calc?'推算幾乎不出力':'遠低於 20%'):'只知道什麼時候用力';
  $('det').innerHTML=`<header><div><h2>${z1}</h2><small>${z2?z2.replace('）','')+' · ':''}${g.en}</small></div><button class="ib" id="dx" aria-label="關閉">${IC.x}</button></header>${two?`<div class="seg" id="dside"><button data-v="0">左側</button><button data-v="1">右側</button></div>`:''}
<div id="dv"><b></b><span>${two?'':(m.side||'兩側一起')+' · '}${kind}</span></div><svg id="dc" role="slider" tabindex="0" aria-label="${m.zh}一次的進度"></svg><div id="dax">${ax.map(x=>`<span>${x}</span>`).join('')}</div><div id="dwhy">${FX.srcText(d,m)}</div>
${o.length>1||(o.length&&!me)?`<h5>${me||!E?'同一塊肌肉，換個動作':'練這塊的動作'}</h5>${o.map(x=>`<button class="cr${x.m===m?' me':''}" data-v="${x.m.id}"><span>${x.m.zh}</span><u><i style="width:${x.v?Math.min(100,x.v):0}%;background:${ramp(x.v)}"></i></u><em>${x.v?x.v+'%':SECN[x.t]}</em></button>`).join('')}`:''}
${Y.length?`<h5>${E?'也拉伸這塊的動作':'拉伸這塊的動作'}</h5>${Y.map(x=>`<button class="cr" data-v="${x.m.id}"><span>${x.m.zh}</span><u><i style="width:${x.t===1?100:50}%;background:var(--str)"></i></u><em>${x.t===1?'主要':'一起'}</em></button>`).join('')}`:''}
${L.length?`<button class="cta" id="dmore">${n?'練這塊的':'用到這塊的'} ${n||L.length} 個動作${IC.right}</button>`:''}<div id="dmo"><button tabindex="-1" aria-hidden="true"><span></span>${IC.chev}</button></div>`;
  $('dmo').firstChild.onclick=()=>{const e=$('det'),h=below();e.scrollTo({top:h?h.offsetTop-e.clientHeight*.3:e.scrollHeight,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})};moreTick();
  dd={g,m,d,k,r:d&&(d.so?{d:E,k:'str'}:{d,k}),y:E&&{d:E,k:'str'},b:$('dv').firstElementChild,tx:''};if(two)seg($('dside'),FX.side,v=>{FX.pick(FX.sel,+v)});$('dx').onclick=closeDet;pullDown($('det').firstChild);if($('dmore'))$('dmore').onclick=()=>openLib(g.key);
  $('det').querySelectorAll('.cr').forEach(b=>b.onclick=()=>{FX.jump(b.dataset.v,g.key);title();if(mob())closeDet()});curve();
  const svg=$('dc'),sc=e=>{const r=svg.getBoundingClientRect();FX.seek(mod(clamp((e.clientX-r.left)/r.width,0,.9999)-(m.two&&FX.side?.5:0)))};svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);FX.hold(true);sc(e);svg.onpointermove=sc};svg.onpointerup=svg.onpointercancel=()=>{svg.onpointermove=null;FX.hold(false)}}
const NS='http://www.w3.org/2000/svg';
function curve(){const svg=$('dc');if(!svg||!dd)return;const W=svg.clientWidth,H=svg.clientHeight,{d,k,m}=dd;if(!W)return;svg.replaceChildren();const mk=(t,a)=>{const e=document.createElementNS(NS,t);for(const q in a)e.setAttribute(q,a[q]);svg.append(e);return e};
  const TOP=Math.max(60,(d?.m||0)*1.03),y=a=>H-2-a*(H-10),beat=k==='beat';dd.W=W;dd.H=H;dd.q=!d||d.na?0:k==='str'?d.st.v*.9:k==='pct'?d.m/TOP:k==='tiny'?.07:.8;
  mk('path',{d:`M0 ${H}H${W}M${W*midOf(m)} ${H}v-6`,stroke:'var(--rail)','stroke-width':1.5});if(!beat&&k&&k!=='str')for(const v of TOP>85?[50,100]:[20,40,60])if(v<=TOP){mk('path',{d:`M0 ${y(v/TOP)}H${W-30}`,stroke:'var(--rail)','stroke-width':1,'stroke-dasharray':'2 5'});const t=mk('text',{x:W,y:y(v/TOP)+4,'text-anchor':'end','font-size':11,fill:'var(--dim)'});t.textContent=d?.lv?'':v+'%'}
  dd.dot=dd.line=null;if(!d||d.na)return;const one=(c,q,col,dash)=>{let p='';for(let i=0;i<=60;i++)p+=(i?'L':'M')+(i/60*W).toFixed(1)+' '+y(FX.at(c,i/60)*q).toFixed(1);mk('path',{d:p+`L${W} ${H}L0 ${H}Z`,fill:col,opacity:beat?.1:.2});mk('path',{d:p,fill:'none',stroke:col,'stroke-width':beat?1.8:2.4,'stroke-linejoin':'round',...(dash?{'stroke-dasharray':'5 4'}:{})})};
  if(d.st)one(d.st.c,dd.qs=d.st.v*.9,'var(--str)');if(k!=='str')one(d.c,dd.q,beat?'var(--dim)':'var(--hot)',beat||d.lv);dd.line=mk('path',{stroke:'var(--ink)','stroke-width':1.2,opacity:.6});dd.dot=mk('circle',{r:5,fill:'var(--ink)'})}
function detTick(){if(!detOn||!dd||dd.m!==FX.mode||dd.g!==G[FX.sel])return;const{d,m}=dd,s=FX.side,Y=dd.y&&(d.so||FX.at(d.st.c,m.t)>=FX.at(d.c,m.t)),x=d?val(Y?dd.y:dd.r,m,s):{t:'沒有資料',w:1,no:1},tx=x.t;if(tx!==dd.tx){dd.tx=tx;dd.b.innerHTML=x.u?`${x.t}<small>%</small>`:x.t;dd.b.className=x.u?'':'w'+(x.s?' s':'')+(x.no||d?.na||dd.k==='beat'?' no':'')}
  if(dd.dot){const p=mod(m.t+(m.two&&s?.5:0)),a=FX.at(Y?d.st.c:d.c,p),X=p*dd.W,h=dd.H-2-a*(Y?dd.qs:dd.q)*(dd.H-10);dd.dot.setAttribute('cx',X);dd.dot.setAttribute('cy',h);dd.line.setAttribute('d',`M${X} ${dd.H}V${h}`)}}
function place(){const d=$('det');if(mob()){d.style.removeProperty('--dt');d.style.removeProperty('--db');return}const r=$('dat').getBoundingClientRect();d.style.setProperty('--dt',Math.round(r.top)+'px');d.style.setProperty('--db',Math.round(innerHeight-r.bottom)+'px')}

// ---------- the library: body part, then muscle group, then one muscle; or just type. A muscle filter lists every movement that trains it, wherever it is filed
const EQ=[['bw','徒手'],['db','啞鈴'],['bb','槓鈴'],['mc','機械'],['rk','單槓與其他']],eqOf=id=>({徒手:'bw',啞鈴:'db',槓鈴:'bb',機械:'mc',毛巾:'bw',凳子:'bw',牆:'bw',門框:'bw'})[TOOL[id]]||'rk';
const lf={part:-1,grp:-1,mus:'',eq:new Set,q:''},hay=m=>[m.zh,m.sn,TOOL[m.id],AIM[m.id],PART[FX.partOf(m.id)][0],FX.STX[m.id]?'伸展':'',...PART.filter(p=>p[2]?.includes(m.id)).map(p=>p[0]),...Object.keys(FX.STX[m.id]||{}).map(k=>FX.short(k)),...Object.keys(IX[m.id]||{}).filter(k=>IX[m.id][k][0]<3).map(k=>FX.short(k))].join(' ').toLowerCase();
$('lib').firstElementChild.innerHTML=`<div id="lbq"><label>${IC.search}<input type="search" placeholder="找動作、肌肉或器材" aria-label="搜尋動作" enterkeyhint="search" autocomplete="off"></label><button class="ib" id="lbx" aria-label="關閉">${IC.x}</button></div>
<div id="lbp" role="group" aria-label="部位"><button data-p="-1">${PALL}全部</button>${PART.map((p,i)=>`<button data-p="${i}">${PI[i]}${p[0]}</button>`).join('')}</div><div id="lbg" role="group" aria-label="肌群"></div><div id="lbm" role="group" aria-label="這個肌群的肌肉"></div>
<div id="lbh"><b></b><span></span><div id="lbe" role="group" aria-label="器材">${EQ.map(([k,l])=>`<button data-e="${k}" aria-label="${l}" title="${l}" aria-pressed="false">${IC[k]}</button>`).join('')}</div></div><div id="lbl"></div>`;
function libDraw(){const all=lf.part<0,gs=all?[]:GRP[lf.part][1],byM=lf.grp>=0,mem=byM?gs[lf.grp][1].split(' '):[];$('lbp').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.p===lf.part));
  $('lbg').hidden=all||!gs.length;$('lbg').innerHTML=all?'':`<button data-g="-1" aria-pressed="${!byM}">全部</button>`+gs.map((g,i)=>`<button data-g="${i}" aria-pressed="${i===lf.grp}">${g[0]}</button>`).join('');
  $('lbm').hidden=mem.length<2;$('lbm').innerHTML=mem.length<2?'':['',...mem].map(k=>`<button data-k="${k}" aria-pressed="${k===lf.mus}">${k?FX.short(k):'整組'}</button>`).join('');
  let L=byM?[...FX.find(lf.mus?[lf.mus]:mem),...FX.strOf(lf.mus?[lf.mus]:mem)]:(all?MV:[...PART[lf.part][1],...PART[lf.part][2]||[]].map(i=>mv[i])).map(m=>({m}));if(lf.eq.size)L=L.filter(x=>lf.eq.has(eqOf(x.m.id)));const q=lf.q.trim().toLowerCase();if(q)L=L.filter(x=>hay(x.m).includes(q));
  const zh=byM?(lf.mus?FX.short(lf.mus):gs[lf.grp][0]):'',one=byM&&(lf.mus||mem.length===1);$('lbh').firstElementChild.textContent=byM?`${zh}的動作`:all?'全部動作':PART[lf.part][0]+'的動作';$('lbh').children[1].textContent=L.length+' 個';let i=0;
  const card=x=>`<button class="mc" data-v="${x.m.id}"${x.k?` data-k="${x.k}"`:''} aria-current="${x.m===FX.want}" style="--i:${i++}"><i class="th" style="--c:${x.m.i%8};--r:${x.m.i>>3}">${IC[eqOf(x.m.id)]}${x.st?`<em class="s">${x.t===1?'主要拉長':'次要拉長'}</em>`:x.t?`<em>${x.v?`<b>${x.v}</b>%`:'沒有數字'}</em>`:''}</i><b>${x.m.zh}</b><span>${TOOL[x.m.id]} · ${byM&&!one?FX.short(x.k):AIM[x.m.id]}</span></button>`;
  const secs=byM?[1,2,3].map(t=>[SECN[t]+(t===3?'　只是撐住姿勢，不算在練它':''),L.filter(x=>!x.st&&x.t===t)]).flatMap((z,i)=>i===2?[['拉伸這塊',L.filter(x=>x.st)],z]:[z]):all&&!q?PART.map((p,k)=>[p[0],L.filter(x=>FX.partOf(x.m.id)===k)]):[['',L]];
  $('lbl').innerHTML=L.length?secs.filter(s=>s[1].length).map(([t,l])=>(t?`<h4>${t}</h4>`:'')+`<div class="gr">${l.map(card).join('')}</div>`).join('')+(byM&&L.some(x=>x.v)?'<h4>數字是佔全力的百分比；各研究用的重量不同，只能大概比</h4>':''):`<p id="lnone">沒有符合的動作，換個字或拿掉器材篩選</p>`;$('lbl').scrollTop=0}
// The library opens where it was left: same part, muscle group, equipment and search, scrolled to the same place, with the movement on show in view (it used to go back to "all" at the top every time, so the place had to be found again).
// If the movement on show is not in the list as it was left (it was reached another way), the list goes to that movement's own part.
function openLib(key){let top=0;if(key){GRP.forEach((p,i)=>p[1].forEach((g,j)=>{const l=g[1].split(' ');if(l.includes(key)){lf.part=i;lf.grp=j;lf.mus=l.length>1?key:''}}));lf.q='';$('lbq').querySelector('input').value=''}else top=lf.top||0;
  libDraw();const L=$('lbl'),cur=()=>L.querySelector('[aria-current=true]');
  if(!key&&!cur()&&FX.want){lf.part=FX.partOf(FX.want.id);lf.grp=-1;lf.mus='';lf.q='';$('lbq').querySelector('input').value='';lf.eq.clear();$('lbe').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',false));top=0;libDraw()}
  $('lib').classList.add('on');pop(false);src(false);
  const put=()=>{L.scrollTop=top;const c=cur();if(c){const r=c.getBoundingClientRect(),q=L.getBoundingClientRect();if(r.top<q.top||r.bottom>q.bottom)L.scrollTop+=r.top-q.top-(L.clientHeight-r.height)/2}};put();requestAnimationFrame(put);setTimeout(put,360);
  if(!mob())setTimeout(()=>$('lbq').querySelector('input').focus({preventScroll:true}),60)}
const closeLib=()=>{lf.top=$('lbl').scrollTop;$('lib').classList.remove('on');$('lbq').querySelector('input').blur()};
$('lib').onclick=e=>{if(e.target===$('lib'))return closeLib();const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(b.id==='lbx')closeLib();else if(d.p!=null){lf.part=+d.p;lf.grp=-1;lf.mus='';libDraw()}else if(d.g!=null){lf.grp=+d.g;lf.mus='';libDraw()}else if(d.e){lf.eq.has(d.e)?lf.eq.delete(d.e):lf.eq.add(d.e);b.setAttribute('aria-pressed',lf.eq.has(d.e));libDraw()}
  else if(d.v){d.k?FX.jump(d.v,d.k):FX.go(d.v);closeLib();title();if(d.k)openDet()}else if(d.k!=null){lf.mus=d.k;libDraw()}};
$('lbq').querySelector('input').oninput=e=>{lf.q=e.target.value;libDraw()};$('ttl').onclick=()=>openLib();

// pictures only once the sheet has really arrived; until then, and if it never does, the cards show the equipment icon
{const im=new Image;im.onload=()=>B.classList.add('pix');im.src='thumbs-d.jpg';const i2=new Image;i2.onload=()=>B.classList.add('lks');i2.src='looks-d.jpg'}

// ---------- time: play, the place in the repetition, speed
const rail=$('rail'),scrub=e=>{const r=rail.getBoundingClientRect();FX.seek(clamp((e.clientX-r.left)/r.width,0,.9999))};
rail.onpointerdown=e=>{rail.setPointerCapture(e.pointerId);FX.hold(true);scrub(e);rail.onpointermove=scrub};rail.onpointerup=rail.onpointercancel=()=>{rail.onpointermove=null;FX.hold(false)};
rail.onkeydown=e=>{const d={ArrowRight:.02,ArrowLeft:-.02}[e.key];if(d){e.preventDefault();if(FX.playing)FX.toggle();FX.seek(mod(FX.phase+d))}};
$('pp').onclick=()=>FX.toggle();seg($('spd2'),1,v=>{FX.speed=+v;if(!FX.playing)FX.toggle()});
// on a phone the speed shows as one button; a tap opens all three at once, picking one closes it again
$('spd2').addEventListener('click',e=>{if(!mob())return;const b=e.target.closest('button');if(b)$('spd2').classList.toggle('open')});
$('scr').onpointerdown=e=>{const st=e.target.closest('.st');if(!st)return;const body=$('sbody'),r0=st.getBoundingClientRect(),go=ev=>FX.seek(clamp((ev.clientX-r0.left)/r0.width,0,.9999));let mvd=0,x0=e.clientX;
  const mvh=ev=>{mvd+=Math.abs(ev.clientX-x0);x0=ev.clientX;if(mvd>4){if(!body.hold){body.hold=1;FX.hold(true)}go(ev)}},end=()=>{removeEventListener('pointermove',mvh);removeEventListener('pointerup',end);if(body.hold){body.hold=0;FX.hold(false);body.skip=1;setTimeout(()=>body.skip=0,50)}};addEventListener('pointermove',mvh);addEventListener('pointerup',end)};
for(const id of['mtr','scr'])$(id).onclick=e=>{if($('sbody')?.skip)return;const b=e.target.closest('[data-i]');if(b)return choose(+b.dataset.i);const r=e.target.closest('#rest');if(r){const o=r.getAttribute('aria-expanded')!=='true';r.setAttribute('aria-expanded',o);$('restl').hidden=!o}};

// ---------- the other way in: from a place on the body (finder.js). Nothing of it is fetched before the first tap; while it is open it is FX.guest and this shell stands aside
$('bf').innerHTML=S('','<g opacity=".5"><circle cx="12" cy="4.3" r="2"/><path d="M8 8.2h8l-1.2 6.6H9.2zM8 8.4l-2.4 5.6M16 8.4l2.4 5.6M10.2 14.8l-.6 6.7M13.8 14.8l.6 6.7"/></g><circle class="f h" cx="12" cy="12.6" r="2.7"/>')+IC.x+'<span>從身體找</span>';
$('bf').onclick=async()=>{const b=$('bf');if(b.disabled)return;b.disabled=true;try{const f=await import('./finder.js');if(!FX.guest){closeDet();pop(false);src(false)}await f.toggle()}catch(e){console.error(e);b.lastElementChild.textContent='沒載到，再點一次';setTimeout(()=>b.lastElementChild.textContent='從身體找',3000)}b.disabled=false};

// ---------- system
const src=o=>{const p=$('srcp'),x=cur&&TIPS[cur.id];if(o){if(!p.innerHTML)p.innerHTML='<p id="tipsrc"></p>'+$('about').innerHTML;$('tipsrc').hidden=!x;$('tipsrc').innerHTML=x?`<b>${cur.zh}的重點</b>「${x[0]}」，依據 <a href="${x[2]}" target="_blank" rel="noopener">${x[1]}</a>。`+breathSrc(cur.id,x):''}p.hidden=!o;$('bsrc').setAttribute('aria-expanded',o)};
// man or woman: the same movements on either body. Sits with the other whole-page choices (sources, day and night); the page remembers it, and ?body=f still opens on the woman
{let bv,fem=/body=f\b/.test(location.search);try{if(localStorage.fxBody)fem=localStorage.fxBody==='1'}catch{};const pic=f=>document.documentElement.classList.toggle('fem',f),put=seg($('bsex'),fem?1:0,v=>{bv=v;try{localStorage.fxBody=v}catch{};FX.body(v==='1').then(()=>{if(bv!==v)return;pic(v==='1');later()},e=>{console.error(e);put(0);pic(false)})});if(fem)FX.body(true).then(()=>{pic(true);later()},e=>{console.error(e);put(0)})}
$('bsrc').innerHTML=IC.info;$('bthm').innerHTML=IC.sun;$('bsrc').onclick=()=>src($('srcp').hidden);$('bthm').onclick=()=>FX.theme(!FX.day);
$('grab').onclick=()=>{B.classList.toggle('shut');later()};
// two readings of the same numbers: every muscle right now (dot meters), or every muscle over the whole repetition (strips)
let dview='now';try{dview=localStorage.fxData==='all'?'all':'now'}catch{}
$('dh').innerHTML=`<h3>肌肉出力</h3><small id="dn"></small><div class="seg" id="dvw" role="group" aria-label="怎麼看"><button data-v="now">現在</button><button data-v="all">整段</button></div><p id="pk" aria-hidden="true"></p><span class="lg2">0<i></i>100%<s class="a"></s>推算<span class="tk"><s class="b"></s>只知時機</span><span class="sk"><s class="c"></s>被拉長</span></span>`;
seg($('dvw'),dview,v=>{dview=v;B.classList.toggle('tl',v==='all');try{localStorage.fxData=v}catch{}later();setTimeout(later,560)});
// the figure sits in the middle of whatever the layout leaves free
window.FXbox=()=>{if(FX.guest)return FX.guest.box();const r=$('stage').getBoundingClientRect();let x=r.left,w=r.width,top=r.top+18,bot=r.bottom-48;if(mob())w-=44;w=Math.max(220,w);bot=Math.max(top+200,bot);return{x,w,top,h:bot-top,bot}};
let lt=0;const later=()=>{clearTimeout(lt);lt=setTimeout(()=>{place();FX.refit();curve();moreTick()},30)};
addEventListener('keydown',e=>{if(FX.guest)return;if(e.target.tagName==='INPUT'){if(e.key==='Escape')closeLib();return}if(e.key===' '&&!e.target.closest('button')){e.preventDefault();FX.toggle()}else if(e.key==='Escape'){closeLib();closeDet();pop(false);src(false)}else if(e.key==='/'){e.preventDefault();openLib()}});
addEventListener('resize',()=>{B.classList.toggle('shut',mob()&&B.classList.contains('shut'));cueRoom();later()});

// ---------- every frame
let lastCue='',lastPlay=null,fr=0,cueHold=0;
const cueHtml=(m,k,c)=>`<span>${m===mv.walk?'<b>左腿：</b>':''}${k?`<b class="br ${k}"><i></i>${WORD[k]}</b>`:''}${c}</span>`;
// 先量這個動作最長的那句要幾行，播放時面板就不會忽高忽低
function cueRoom(){const q=$('cue'),h=q.innerHTML,s=SAY[cur.id];q.style.minHeight='';let x=0;s.forEach((z,i)=>{const p=(i?s[i-1][0]:0)+1e-4,b=breath(cur.id,s,p),k=b?b.k:'';q.innerHTML=cueHtml(cur,k,trim(z[1],k));x=Math.max(x,q.offsetHeight)});q.innerHTML=h;q.style.minHeight=x+'px'}
function tick(){const now=performance.now(),dt=Math.min(.05,(now-orb.t)/1000);orb.t=now;orbit(dt);const m=FX.mode;if(m!==cur)return;const p=FX.phase;rail.style.setProperty('--p',p.toFixed(4));$('ph')?.style.setProperty('--p',p.toFixed(4));
  read();$('dl').style.transform=`translateX(${(-mod(sph.theta/(2*Math.PI))*$('dial').clientWidth*2).toFixed(1)}px)`;
  const br=breath(m.id,SAY[m.id],p),k=br?br.k:'',c=trim(FX.say(m,p),k);if(k+c!==lastCue&&now>cueHold){lastCue=k+c;$('cue').innerHTML=cueHtml(m,k,c);rail.setAttribute('aria-valuetext',(k?WORD[k]+'，':'')+c)}
  if(k&&k!=='h')$('cue').style.setProperty('--b',(k==='i'?br.f:1-br.f).toFixed(3));
  if(FX.playing!==lastPlay){lastPlay=FX.playing;$('pp').innerHTML=lastPlay?IC.pause:IC.play;$('pp').setAttribute('aria-label',lastPlay?'暫停':'播放')}
  for(const r of live){let best=null;for(let s=0;s<r.fl.length;s++){const x=val(r,m,s),q=Math.ceil(clamp(x.v/100)*24);if(q!==r.q[s]){r.q[s]=q;r.fl[s].style.setProperty('--v',q/24*100+'%')}if(!best||x.v>best.v)best=x}
    if(best.t!==r.tx){r.tx=best.t;const h=best.u?`${best.t}<small>%</small>`:best.t,c2='vv'+(best.w?' w':'');r.vv.innerHTML=r.sv.innerHTML=h;r.vv.className=r.sv.className=c2}}
  if(dview==='all'){let b=null,bv=0;for(const r of live)for(let k=0;k<r.fl.length;k++){const x=val(r,m,k);if(x.u&&x.v>bv){bv=x.v;b=r}}const tx=b?b.i+'|'+Math.round(bv):'';if(tx!==tick.pk){tick.pk=tx;$('pk').innerHTML=b?`現在最用力<b>${nm(b.g)}</b><em style="color:${ramp(Math.max(bv,14))}">${Math.round(bv)}%</em>`:''}}
  detTick();if(++fr%20===0){paintTools();const d=FX.dressed;if(d!==tick.d){tick.d=d;later()}}}
function sync(){if(FX.mode!==cur)build();readDisp();paintTools();mark();title();if(detOn)drawDet()}
tools();build();sync();B.classList.toggle('shut',mob());B.classList.toggle('tl',dview==='all');
FX.hooks.change=sync;FX.hooks.frame=tick;FX.hooks.tap=openDet;FX.hooks.fail=()=>{title();cueHold=performance.now()+5000;lastCue='';$('cue').textContent='這個動作沒載到，檢查網路後再點一次'};requestAnimationFrame(()=>{later();UI.classList.add('on')});
