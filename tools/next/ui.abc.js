// The new shell. The engine (app.js) keeps doing the body, the movements and the numbers; everything a person touches is here.
import './app.js';
const FX=window.FX,{D,MV,mv,TOOL,PART,GRP,IX,AIM,SAY,AXL,T,cam,ctl}=FX,G=D.groups;
const $=i=>document.getElementById(i),clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mod=x=>((x%1)+1)%1,mob=()=>innerWidth<=760,B=document.body,UI=$('ui'),nm=g=>g.zh.replace(/（.*/,'');

// ---------- icons: one stroke weight; a filled part is the thing the icon is about
const S=(d,x='')=>`<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${x}${d?`<path d="${d}"/>`:''}</svg>`;
const FIG='<g opacity=".36"><circle cx="12" cy="4.3" r="2"/><path d="M8 8.2h8l-1.2 6.6H9.2zM8 8.4l-2.4 5.6M16 8.4l2.4 5.6M10.2 14.8l-.6 6.7M13.8 14.8l.6 6.7"/></g>';
const IC={play:S('','<path class="f" d="M8.2 5.3v13.4a.6.6 0 00.9.5l10.4-6.7a.6.6 0 000-1L9.1 4.8a.6.6 0 00-.9.5z"/>'),pause:S('M8.5 5.5v13M15.5 5.5v13'),chev:S('M7 10l5 5 5-5'),right:S('M9.5 7l5 5-5 5'),x:S('M6.5 6.5l11 11M17.5 6.5l-11 11'),
 search:S('M16.2 16.2L20 20','<circle cx="11" cy="11" r="6.2"/>'),info:S('M12 11v5M12 7.6v.1','<circle cx="12" cy="12" r="9"/>'),sun:S('M12 2.8v2M12 19.2v2M2.8 12h2M19.2 12h2M5.5 5.5l1.4 1.4M17.1 17.1l1.4 1.4M18.5 5.5l-1.4 1.4M6.9 17.1l-1.4 1.4','<circle cx="12" cy="12" r="4.2"/>'),
 skin:S('M8.6 4.4L3.8 7.2l1.9 3.3 2.1-1v10h8.4v-10l2.1 1 1.9-3.3-4.8-2.8c-.6 1.2-1.8 1.9-3.4 1.9s-2.8-.7-3.4-1.9z'),mus:S('M12 3c4.2 3.2 4.2 14.8 0 18c-4.2-3.2-4.2-14.8 0-18zM12 6.5v11M9.7 9.5c.5 1.6.5 3.4 0 5M14.3 9.5c-.5 1.6-.5 3.4 0 5'),
 bone:S('M8.6 15.4l6.8-6.8','<circle cx="6.7" cy="15.3" r="1.9"/><circle cx="8.7" cy="17.3" r="1.9"/><circle cx="15.3" cy="6.7" r="1.9"/><circle cx="17.3" cy="8.7" r="1.9"/>'),
 all:S('M3.4 12.4l8.6 4.4 8.6-4.4M3.4 16.2l8.6 4.4 8.6-4.4','<path class="f" d="M12 3.6l8.6 4.4-8.6 4.4-8.6-4.4z"/>'),deep:S('M12 3.6l8.6 4.4-8.6 4.4-8.6-4.4zM3.4 12.2l1.9 1M20.6 12.2l-1.9 1','<path class="f" d="M12 11.8l8.6 4.4-8.6 4.4-8.6-4.4z"/>'),
 half:S('','<circle cx="12" cy="12" r="8.2"/><path class="f" d="M12 3.8a8.2 8.2 0 010 16.4z"/>'),toon:S('M7 9h10M5.4 12.5h13.2M7 16h10','<circle cx="12" cy="12" r="8.2"/>'),real:S('','<circle cx="12" cy="12" r="8.2"/><path class="f" d="M14 4.3a8.2 8.2 0 010 15.4a11 11 0 000-15.4z"/>'),
 glass:S('','<circle cx="12" cy="12" r="8.2" stroke-dasharray="2.6 2.6"/><circle cx="12" cy="12" r="3.2"/>'),
 best:S('M5 9V6.5A1.5 1.5 0 016.5 5H9M15 5h2.5A1.5 1.5 0 0119 6.5V9M19 15v2.5a1.5 1.5 0 01-1.5 1.5H15M9 19H6.5A1.5 1.5 0 015 17.5V15','<circle class="f" cx="12" cy="12" r="2"/>'),near:S('M12 2.8v3M12 18.2v3M2.8 12h3M18.2 12h3','<circle cx="12" cy="12" r="5.5"/>'),
 plus:S('M12 6v12M6 12h12'),minus:S('M6 12h12'),list:S('M9 7h10.5M9 12h10.5M9 17h10.5M4.6 7h.1M4.6 12h.1M4.6 17h.1'),
 bw:S('M12 8v6.5M6.5 9.5c3.5 1.5 7.5 1.5 11 0M12 14.5l-3.2 6M12 14.5l3.2 6','<circle cx="12" cy="4.6" r="2"/>'),bb:S('M2.5 12h19M6.5 7.5v9M17.5 7.5v9M4 9.5v5M20 9.5v5'),db:S('M9 12h6M8 8.5v7M16 8.5v7M5.5 10v4M18.5 10v4'),
 mc:S('M7 8.5h10M7 12h10M7 15.5h10','<rect x="7" y="4" width="10" height="16" rx="2"/>'),rk:S('M5 4.5v15.5M19 4.5v15.5M5 7h14M9.5 7v3.5M14.5 7v3.5')};
const PI=[S('',FIG+'<path stroke-width="2.7" d="M10.2 14.8l-.6 6.7M13.8 14.8l.6 6.7"/>'),S('',FIG+'<path class="f" d="M8.1 8.2h7.8l-.55 3H8.65z"/>'),S('',FIG+'<path stroke-width="2.2" d="M8.3 8.4l3.7 6 3.7-6"/>'),
 S('',FIG+'<circle class="f" cx="8" cy="8.5" r="1.7"/><circle class="f" cx="16" cy="8.5" r="1.7"/>'),S('',FIG+'<path stroke-width="2.7" d="M8 8.4l-2.4 5.6M16 8.4l2.4 5.6"/>'),S('',FIG+'<path class="f" d="M8.7 11.4h6.6l-.6 3.4H9.3z"/>')];
const PALL=S('','<rect x="4.5" y="4.5" width="6" height="6" rx="1.6"/><rect x="13.5" y="4.5" width="6" height="6" rx="1.6"/><rect x="4.5" y="13.5" width="6" height="6" rx="1.6"/><rect x="13.5" y="13.5" width="6" height="6" rx="1.6"/>');

function seg(el,val,fn){const th=document.createElement('i');el.prepend(th);const bs=[...el.querySelectorAll('button')];
  const put=b=>{bs.forEach(x=>x.setAttribute('aria-pressed',x===b));if(b&&b.offsetWidth){th.style.width=b.offsetWidth+'px';th.style.transform=`translateX(${b.offsetLeft}px)`}th.style.opacity=b?1:0};
  const find=v=>bs.find(b=>b.dataset.v===String(v));bs.forEach(b=>b.onclick=()=>{put(b);fn(b.dataset.v)});put(find(val));new ResizeObserver(()=>put(bs.find(b=>b.getAttribute('aria-pressed')==='true'))).observe(el);return v=>put(find(v))}

// ---------- the effort ramp, same stops as the colours on the body
const RS=[[0,74,108,160],[11,47,174,151],[31,255,190,92],[50,255,138,48],[70,223,59,34],[100,223,59,34]];
const ramp=(v,a=1)=>{v=clamp(v,0,100);let i=1;while(RS[i][0]<v)i++;const A=RS[i-1],Z=RS[i],f=(v-A[0])/(Z[0]-A[0]||1);return`rgba(${[1,2,3].map(k=>Math.round(A[k]+(Z[k]-A[k])*f)).join()},${a})`};

// ---------- every muscle of the movement, in the order a person needs them: main, helper, holding still, the rest that works; idle and unknown ones are counted, not listed
const SECN=['','主力','輔助','穩定','其他有出力','幾乎沒用到','算不準'];
function rowsOf(m){const ix=IX[m.id]||{},out=[];G.forEach((g,i)=>{const d=FX.dat(g,m);if(!d)return;const k=FX.amp(d),t=ix[g.key]?.[0]||0,sec=t||(d.na?6:k==='pct'?(d.lv||d.m>=10?4:5):k==='beat'?4:5);out.push({i,g,d,k,sec,pk:k==='pct'?d.m:k==='beat'?.5:0})});return out.sort((a,b)=>a.sec-b.sec||b.pk-a.pk)}
// v: place on the 0-100 ruler; t: what to write. Measured: a number. Computed: only the level, the meter is drawn paler. Timing only: a grey meter, no size claimed
function val(r,m,s,p){const d=r.d;if(d.na)return{v:0,t:'算不準',w:1};const a=FX.at(d.c,(p??m.t)+(m.two?s*.5:0));
  if(r.k==='pct'){let v=a*d.m;if(m.solo&&s)v*=m.solo;return d.lv?{v,t:d.lv,w:1}:{v,t:(d.est?'約 ':'')+Math.round(v),u:1}}
  if(r.k==='tiny')return{v:2+3*a,t:'很低',w:1};return{v:a*40,t:d.tier||'時機',w:1,b:1}}
const midOf=m=>({walk:.61,lunge:.5}[m.id]||.46),axOf=m=>AXL[m.id]||['站直','最低點','站直'];
const grad=(r,m,s)=>{const a=[];for(let i=0;i<=30;i++){const x=val(r,m,s,i/30);a.push((x.b?`color-mix(in srgb,var(--dim) ${Math.round(x.v*2)}%,transparent)`:ramp(x.v,.14+.86*clamp(x.v/38)))+` ${(i/30*100).toFixed(1)}%`)}return`linear-gradient(90deg,${a.join()})`};

let cur=null,live=[],sided=false,tagRows=[];
function build(){const m=FX.mode;cur=m;const rows=rowsOf(m);sided=!!(m.two||m.solo);const main=rows.filter(r=>r.sec<=4),rest=rows.filter(r=>r.sec>4),lr=sided?['左','右']:[''],tier=main.some(r=>r.sec<4);
  const head=(r,n)=>`<div class="sec${r.sec===4&&tier&&n>6?' more':''}"><h4>${r.sec===1?'<b>主力</b>':r.sec===4&&!tier?'有出力':SECN[r.sec]}<span>${n}</span></h4>`;let h='',s='',i=0,last=0;
  for(const r of main){if(r.sec!==last){const n=main.filter(x=>x.sec===r.sec).length;h+=(last?'</div>':'')+head(r,n);s+=(last?'</div>':'')+head(r,n);last=r.sec}
    const cls=r.d.lv||r.k==='tiny'?' est':r.k==='beat'?' beat':'',pk=r.k==='pct'&&!r.d.lv?`<i class="pk" style="--m:${Math.ceil(r.d.m/100*24)/24*100}%"></i>`:'';
    h+=`<button class="row${cls}" data-i="${r.i}" style="--i:${i}"><span class="nm">${nm(r.g)}</span><span class="mt">${lr.map(l=>`${l?`<span class="lr"><span>${l}</span>`:''}<i class="tr"><i class="fl"></i>${pk}</i>${l?'</span>':''}`).join('')}</span><em class="vv"></em></button>`;
    s+=`<button class="srow${cls}" data-i="${r.i}" style="--i:${i++}"><span class="nm">${nm(r.g)}</span><span class="st${sided?' two':''}">${lr.map((l,k)=>`<i style="background-image:${grad(r,m,k)}"></i>`).join('')}</span><em class="vv"></em></button>`}
  if(last){h+='</div>';s+='</div>'}
  if(rest.length){const a=rest.filter(r=>r.sec===5).length,b=rest.length-a;h+=`<button id="rest" aria-expanded="false">另外 ${[a&&`${a} 塊幾乎沒用到`,b&&`${b} 塊算不準`].filter(Boolean).join('、')}${IC.chev}</button><div id="restl" hidden>${rest.map(r=>`<button data-i="${r.i}">${nm(r.g)}</button>`).join('')}</div>`}
  const ax=axOf(m),mid=midOf(m);$('mtr').innerHTML=h;$('scr').innerHTML=`<div id="sax"><span style="left:0">${ax[0]}</span><span style="left:${mid*100}%">${ax[1]}</span><span style="left:100%">${ax[2]}</span></div><div id="sbody"><i id="ph"></i>${s}</div>`;
  $('dh').innerHTML=`<h3>肌肉出力</h3><small>${main.length} 塊在用力</small><span class="lg2">0<i></i>100%</span>`;
  const A=$('mtr').querySelectorAll('.row'),Z=$('scr').querySelectorAll('.srow');live=main;main.forEach((r,k)=>{r.el=A[k];r.se=Z[k];r.fl=[...A[k].querySelectorAll('.fl')];r.vv=A[k].querySelector('.vv');r.sv=Z[k].querySelector('.vv');r.q=[-1,-1];r.tx=''});
  $('axl').innerHTML=`<span style="left:0">${ax[0]}</span><span style="left:${mid*100}%">${ax[1]}</span><span style="left:100%">${ax[2]}</span>`;$('tks').innerHTML=SAY[m.id].slice(0,-1).map(z=>`<i style="left:${z[0]*100}%"></i>`).join('');
  $('rail').setAttribute('aria-label',m.zh+'一次的進度');mkTags();lastCue='';title()}
const mark=()=>{const i=String(FX.sel);document.querySelectorAll('#mtr [data-i],#scr [data-i],.tag').forEach(e=>e.setAttribute('aria-pressed',e.dataset.i===i))};
function title(){const m=FX.want;$('tn').textContent=m.zh;$('ts').textContent=`${TOOL[m.id]} · ${AIM[m.id]}`;$('ttl').querySelector('.pi').innerHTML=PI[FX.partOf(m.id)];$('ttl').classList.toggle('wait',m!==FX.mode)}

// ---------- what is on show. One choice first: clothed, muscles, see-through, bones. Only muscles have more to choose (how deep, drawn how), so every setting changes the picture:
// 1 clothed + 2 styles x 3 depths + 1 see-through + 1 bones = 9 pictures, none twice
const disp={what:'mus',depth:'all',style:2};
function readDisp(){const l=document.querySelector('#lay [aria-pressed=true]')?.dataset.v||'all',k=FX.lookNow;disp.what=l==='skin'?'skin':l==='bone'?'bone':k===1?'xray':'mus';if(disp.what==='mus'){disp.depth=l;disp.style=k}}
function applyDisp(){const w=disp.what;FX.lay(w==='mus'?disp.depth:w==='xray'?'all':w);if(w!=='skin')FX.look(w==='xray'?1:disp.style);paintTools();later()}
const TB=(a,k,l,ic)=>`<button class="tb" data-${a}="${k}" aria-label="${l}" title="${l}">${ic}<span>${l}</span></button>`;
function tools(){$('tools').innerHTML=`<div class="grp">${TB('w','skin','外觀',IC.skin)+TB('w','mus','肌肉',IC.mus)+TB('w','xray','透視',IC.glass)+TB('w','bone','骨骼',IC.bone)}<div class="pop mist" id="mp"><h6>看多深</h6><div>${[['all','表層'],['half','半剖'],['deep','深層']].map(([k,l])=>`<button data-d="${k}">${IC[k]}${l}</button>`).join('')}</div><h6>畫法</h6><div>${[[2,'圖解','toon'],[0,'寫實','real']].map(([k,l,i])=>`<button data-s="${k}">${IC[i]}${l}</button>`).join('')}</div></div></div><hr><div class="grp">${TB('c','q','最佳視角',IC.best)+TB('c','l','近看',IC.near)+TB('c','+','放大',IC.plus)+TB('c','-','縮小',IC.minus)}</div>`+(B.dataset.v==='b'?`<hr><div class="grp">${TB('c','list','全部肌肉',IC.list)}</div>`:'');paintTools()}
function paintTools(){const t=$('tools');t.querySelectorAll('[data-w]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.w===disp.what));t.querySelectorAll('[data-d]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.d===disp.depth));t.querySelectorAll('[data-s]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.s===disp.style));
  const v=FX.viewNow;t.querySelectorAll('[data-c]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.c===v||(b.dataset.c==='list'&&$('dat').classList.contains('on'))))}
const pop=o=>$('mp')?.classList.toggle('on',o);
$('tools').onclick=e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.w){const was=disp.what;disp.what=d.w;applyDisp();pop(d.w==='mus'&&(was!=='mus'||!$('mp').classList.contains('on')))}
  else if(d.d){disp.depth=d.d;applyDisp()}else if(d.s!=null){disp.style=+d.s;applyDisp()}
  else if(d.c==='q'||d.c==='l'){orb.go=null;orb.vaz=0;FX.view(d.c);paintTools()}else if(d.c==='+'||d.c==='-'){read();orb.go={r:clamp(sph.radius*(d.c==='+'?.72:1.39),.5,9)};FX.free();paintTools()}
  else if(d.c==='list'){const o=!$('dat').classList.contains('on');$('dat').classList.toggle('on',o);B.classList.toggle('lst',o);if(o)closeDet();paintTools();later()}};
addEventListener('pointerdown',e=>{if(!e.target.closest('#tools .grp:first-child'))pop(false);if(!e.target.closest('#srcp,#bsrc'))src(false)},true);

// ---------- turning the figure: a turntable. Sideways goes round the body, up and down tilts and stops before the view turns over; two fingers zoom and slide. Nothing rolls.
ctl.enabled=false;ctl.noRotate=ctl.noZoom=ctl.noPan=true;
const sph=new T.Spherical,v3=new T.Vector3,v4=new T.Vector3,orb={vaz:0,go:null,t:performance.now()},cv=FX.R.domElement,pts=new Map;let moved=0,stamp=0;
const read=()=>sph.setFromVector3(v3.copy(cam.position).sub(ctl.target)),write=()=>{sph.phi=clamp(sph.phi,.07,1.83);sph.radius=clamp(sph.radius,.5,9);cam.position.setFromSpherical(sph).add(ctl.target);cam.up.set(0,1,0);cam.lookAt(ctl.target)};
const turn=(a,e=0)=>{read();sph.theta+=a;sph.phi-=e;write()};
const slide=(dx,dy)=>{read();const s=sph.radius*2*Math.tan(cam.fov*Math.PI/360)/innerHeight;v3.setFromMatrixColumn(cam.matrixWorld,0);v4.setFromMatrixColumn(cam.matrixWorld,1);const t=ctl.target;t.addScaledVector(v3,-dx*s).addScaledVector(v4,dy*s);t.set(clamp(t.x,-.9,.9),clamp(t.y,.05,1.9),clamp(t.z,-1.3,1.3));write()};
cv.addEventListener('pointerdown',e=>{pts.set(e.pointerId,[e.clientX,e.clientY]);try{cv.setPointerCapture(e.pointerId)}catch{}moved=0;orb.vaz=0;orb.go=null});
cv.addEventListener('pointermove',e=>{const p=pts.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];moved+=Math.abs(dx)+Math.abs(dy);if(moved<6)return;if(FX.viewNow||FX.flying){FX.free();paintTools()}
  if(pts.size>1){const o=[...pts.entries()].find(x=>x[0]!==e.pointerId)[1],d0=Math.hypot(p[0]-o[0],p[1]-o[1]),d1=Math.hypot(e.clientX-o[0],e.clientY-o[1]);read();sph.radius*=d0/Math.max(d1,1);write();slide(dx/2,dy/2)}
  else if(e.buttons&2||e.shiftKey)slide(dx,dy);
  else{const k=Math.PI*1.15/clamp(innerWidth,360,760),now=performance.now(),a=-dx*k;turn(a,Math.abs(dy)<Math.abs(dx)*.45?0:-dy*k*.7);orb.vaz=.6*orb.vaz+.4*a/Math.max(.008,(now-stamp)/1000);stamp=now}
  p[0]=e.clientX;p[1]=e.clientY});
const up=e=>{pts.delete(e.pointerId);if(performance.now()-stamp>90)orb.vaz=0};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);cv.addEventListener('contextmenu',e=>e.preventDefault());
cv.addEventListener('wheel',e=>{e.preventDefault();read();sph.radius*=Math.exp(e.deltaY*(e.ctrlKey?.01:.0013));write();orb.go=null;if(FX.viewNow){FX.free();paintTools()}},{passive:false});
cv.addEventListener('dblclick',()=>{FX.view('q');paintTools()});
// the dial under the feet shows which way the body faces and turns it by hand; its four marks are the four sides
{const d=$('dl');let h='';for(let k=-6;k<=30;k++){const a=k*15;h+=`<i class="${k%6?'':'b'}" style="left:${a/3.6}%"></i>`;if(k%6===0)h+=`<span data-a="${a}" style="left:${a/3.6}%">${['正面','側面','背面','側面'][((k/6)%4+4)%4]}</span>`}d.innerHTML=h;
  const dial=$('dial');let dn=null,mv2=0;dial.onpointerdown=e=>{dial.setPointerCapture(e.pointerId);dn=e.clientX;mv2=0;orb.vaz=0;orb.go=null};
  dial.onpointermove=e=>{if(dn==null)return;const dx=e.clientX-dn;dn=e.clientX;mv2+=Math.abs(dx);if(mv2<4)return;if(FX.viewNow||FX.flying){FX.free();paintTools()}turn(-dx/(dial.clientWidth*2)*2*Math.PI)};
  dial.onpointerup=e=>{dn=null;if(mv2<4){const r=dial.getBoundingClientRect();read();const a=sph.theta+(e.clientX-r.left-r.width/2)/(r.width*2)*2*Math.PI;orb.go={az:Math.round(a/(Math.PI/2))*Math.PI/2};FX.free();paintTools()}};
  dial.onkeydown=e=>{const k={ArrowLeft:-1,ArrowRight:1}[e.key];if(k){e.preventDefault();FX.free();turn(k*Math.PI/12)}}}
function orbit(dt){if(pts.size||FX.flying){orb.go=FX.flying?null:orb.go;return}
  if(orb.go){read();const g=1-Math.exp(-dt*9);let done=true;if(orb.go.az!=null){const d=orb.go.az-sph.theta;sph.theta+=d*g;if(Math.abs(d)>.004)done=false}if(orb.go.r!=null){const d=orb.go.r-sph.radius;sph.radius+=d*g;if(Math.abs(d)>.004)done=false}write();if(done)orb.go=null}
  else if(Math.abs(orb.vaz)>.02){turn(orb.vaz*dt);orb.vaz*=Math.exp(-dt*4.5)}}

// ---------- numbers beside the muscles (layout B): where each muscle is on screen right now
const ANC={};function anchors(){for(const l of FX.LAYERS){const a=l.mesh.geometry.attributes,P=a.position,I=a.aId,J=a.aJ,W=a.aW,N=a.normal;for(let i=0;i<P.count;i+=2){const n=D.names[Math.round(I.getX(i))];if(!n||n[1]<2)continue;const o=ANC[n[1]]||(ANC[n[1]]={p:[0,0,0],nn:[0,0,0],n:0,b:{}});
    o.p[0]+=P.getX(i);o.p[1]+=P.getY(i);o.p[2]+=P.getZ(i);if(N){o.nn[0]+=N.getX(i);o.nn[1]+=N.getY(i);o.nn[2]+=N.getZ(i)}o.n++;for(let k=0;k<4;k++){const w=W.getComponent(i,k);if(w>0){const j=J.getComponent(i,k);o.b[j]=(o.b[j]||0)+w}}}}
  for(const k in ANC){const o=ANC[k];o.c=new T.Vector3(...o.p.map(v=>v/o.n*1e-4));const bs=Object.entries(o.b).sort((a,b)=>b[1]-a[1]).slice(0,2),t=bs.reduce((s,x)=>s+x[1],0);o.bs=bs.map(x=>[+x[0],x[1]/t]);
    // which way the muscle faces: away from the joint it hangs on, seen from above (a muscle is a closed shape, so its own normals cancel out)
    const j=D.c0[o.bs[0][0]];o.nv=new T.Vector3(o.c.x-j[0],0,o.c.z-j[2]);if(o.nv.length()<.012)o.nv.set(0,0,0);else o.nv.normalize()}}
const w1=new T.Vector3,w2=new T.Vector3;
function spot(i,s){const o=ANC[(i+1)*2+s];if(!o)return null;w1.set(0,0,0);for(const[b,w]of o.bs)w1.addScaledVector(w2.copy(o.c).applyMatrix4(FX.U.uB.value[b]),w);const back=w2.copy(o.nv).transformDirection(FX.U.uB.value[o.bs[0][0]]).dot(v3.copy(cam.position).sub(w1).normalize())<-.3,dist=w1.distanceTo(cam.position);w1.project(cam);return{x:(w1.x+1)/2*innerWidth,y:(1-w1.y)/2*innerHeight,back,dist}}
let tagEls=[],fit={x:0,w:innerWidth,top:0,bot:innerHeight};
function mkTags(){const n=mob()?4:6;let L=live.filter(r=>r.sec<4);if(!L.length)L=live;L=L.slice(0,n);const s=live.find(r=>r.i===FX.sel);if(s&&!L.includes(s))L=[...L.slice(0,n-1),s];tagRows=L;const box=$('tags');box.querySelectorAll('.tag').forEach(e=>e.remove());
  box.firstElementChild.innerHTML=L.map(()=>'<path/><circle r="3"/>').join('');const ps=box.querySelectorAll('path'),cs=box.querySelectorAll('circle');
  tagEls=L.map((r,k)=>{const el=document.createElement('button');el.className='tag';el.dataset.i=r.i;el.style.setProperty('--i',k);el.innerHTML=`<b>${nm(r.g)}</b><em></em>`;box.append(el);return{r,el,em:el.querySelector('em'),ln:ps[k],dot:cs[k],y:null,sd:0,side:0,tx:''}})}
$('tags').onclick=e=>{const b=e.target.closest('.tag');if(!b)return;const t=tagEls.find(x=>x.el===b);choose(+b.dataset.i,sided?t.sd:FX.side)};
function tags(){const on=B.dataset.v==='b'&&!FX.dressed&&cur===FX.mode;$('tags').style.opacity=on?1:0;$('tags').style.visibility=on?'visible':'hidden';if(!on||!tagEls.length)return;const m=FX.mode,cx=fit.x+fit.w/2,mo=mob(),L=[],R=[];
  for(const t of tagEls){const a=spot(t.r.i,0),b=spot(t.r.i,1);if(!a||!b){t.p=null;continue}const near=sided?(Math.abs(a.dist-b.dist)<.03?t.sd:+(b.dist<a.dist)):+(b.dist<a.dist-(t.sd?-.02:.02));t.sd=near;t.p=near?b:a;
    if(!t.side)t.side=t.p.x<cx?-1:1;else if((t.p.x-cx)*t.side<-26)t.side=-t.side;(t.side<0?L:R).push(t)}
  for(const col of[L,R]){col.sort((a,b)=>a.p.y-b.p.y);const gap=mo?50:54,lo=fit.top+6,hi=fit.bot-34;let y=lo-gap;for(const t of col){t.ty=Math.max(t.p.y-18,y+gap);y=t.ty}y=hi+gap;for(let k=col.length-1;k>=0;k--){col[k].ty=Math.min(col[k].ty,y-gap);y=col[k].ty}
    for(const t of col){t.y=t.y==null?t.ty:t.y+(t.ty-t.y)*.2;const left=t.side<0,x=left?(mo?10:fit.x-12):(mo?innerWidth-60:fit.x+fit.w+12),el=t.el;el.classList.toggle('l',left&&!mo);el.classList.toggle('bk2',t.p.back);
      el.style.transform=left&&!mo?`translate(calc(${x}px - 100%),${t.y}px)`:mo&&!left?`translate(calc(${innerWidth-60}px - 100%),${t.y}px)`:`translate(${x}px,${t.y}px)`;if(mo&&!left)el.classList.add('l');
      const ex=left?(mo?x+el.offsetWidth+6:x+6):(mo?innerWidth-60+6:x-6),ey=t.y+26;t.ln.setAttribute('d',`M${ex} ${ey}H${ex+(left?14:-14)}L${t.p.x.toFixed(1)} ${t.p.y.toFixed(1)}`);t.ln.setAttribute('class',t.p.back?'bk':'');t.dot.setAttribute('cx',t.p.x);t.dot.setAttribute('cy',t.p.y);t.dot.setAttribute('class',t.p.back?'bk':'');
      const x2=val(t.r,m,t.sd),tx=x2.t+(sided?t.sd:'');if(tx!==t.tx){t.tx=tx;t.em.className=x2.w?'w':'';t.em.innerHTML=(x2.u?`${x2.t}<small>%</small>`:x2.t)+(sided?`<small> ${t.sd?'右':'左'}</small>`:'');t.em.style.color=x2.u?'':'var(--dim)'}if(x2.u)t.em.style.color=ramp(Math.max(x2.v,12))}}}

// ---------- one muscle: its number now, its curve over the repetition, where the number comes from, and where else it works
let detOn=false,dd=null;
const choose=(i,s)=>{FX.pick(i,s??FX.side);openDet()};
function openDet(){detOn=true;if(B.dataset.v==='b'){$('dat').classList.remove('on');B.classList.remove('lst')}drawDet();place();$('det').classList.add('on');paintTools();later()}
function closeDet(){if(!detOn)return;detOn=false;$('det').classList.remove('on');later()}
function drawDet(){const g=G[FX.sel],m=FX.mode,d=FX.dat(g,m),k=FX.amp(d),two=m.two||m.solo,L=FX.find([g.key]),n=L.filter(x=>x.t<3).length,[z1,z2]=g.zh.split('（'),ax=axOf(m);let o=L.slice(0,5);const me=L.find(x=>x.m===m);if(me&&!o.includes(me))o=[...o.slice(0,4),me];
  const kind=!d?'':d.na?'推算不準，不給大小':d.lv?'力學推算，只分等級':k==='pct'?(d.calc?'力學推算':'實測，佔全力的比例')+(d.est&&!d.calc?' · 時機是推估':''):k==='tiny'?(d.calc?'推算幾乎不出力':'遠低於 20%'):'只知道什麼時候用力';
  $('det').innerHTML=`<header><div><h2>${z1}</h2><small>${z2?z2.replace('）','')+' · ':''}${g.en}</small></div><button class="ib" id="dx" aria-label="關閉">${IC.x}</button></header>${two?`<div class="seg" id="dside"><button data-v="0">左側</button><button data-v="1">右側</button></div>`:''}
<div id="dv"><b></b><span>${two?'':(m.side||'兩側一起')+' · '}${kind}</span></div><svg id="dc" role="slider" tabindex="0" aria-label="${m.zh}一次的進度"></svg><div id="dax">${ax.map(x=>`<span>${x}</span>`).join('')}</div><div id="dwhy">${FX.srcText(d,m)}</div>
${o.length>1||(o.length&&!me)?`<h5>同一塊肌肉，換個動作</h5>${o.map(x=>`<button class="cr${x.m===m?' me':''}" data-v="${x.m.id}"><span>${x.m.zh}</span><u><i style="width:${x.v?Math.min(100,x.v):0}%;background:${ramp(x.v)}"></i></u><em>${x.v?x.v+'%':SECN[x.t]}</em></button>`).join('')}`:''}
${L.length?`<button class="cta" id="dmore">${n?'練這塊的':'用到這塊的'} ${n||L.length} 個動作${IC.right}</button>`:''}`;
  dd={g,m,d,k,r:d&&{d,k},b:$('dv').firstElementChild,tx:''};if(two)seg($('dside'),FX.side,v=>{FX.pick(FX.sel,+v)});$('dx').onclick=closeDet;if($('dmore'))$('dmore').onclick=()=>openLib(g.key);
  $('det').querySelectorAll('.cr').forEach(b=>b.onclick=()=>{FX.jump(b.dataset.v,g.key);title()});curve();
  const svg=$('dc'),sc=e=>{const r=svg.getBoundingClientRect();FX.seek(mod(clamp((e.clientX-r.left)/r.width,0,.9999)-(m.two&&FX.side?.5:0)))};svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);FX.hold(true);sc(e);svg.onpointermove=sc};svg.onpointerup=svg.onpointercancel=()=>{svg.onpointermove=null;FX.hold(false)}}
const NS='http://www.w3.org/2000/svg';
function curve(){const svg=$('dc');if(!svg||!dd)return;const W=svg.clientWidth,H=svg.clientHeight,{d,k,m}=dd;if(!W)return;svg.replaceChildren();const mk=(t,a)=>{const e=document.createElementNS(NS,t);for(const q in a)e.setAttribute(q,a[q]);svg.append(e);return e};
  const TOP=Math.max(60,(d?.m||0)*1.03),y=a=>H-2-a*(H-10),beat=k==='beat';dd.W=W;dd.H=H;dd.q=!d||d.na?0:k==='pct'?d.m/TOP:k==='tiny'?.07:.8;
  mk('path',{d:`M0 ${H}H${W}M${W*midOf(m)} ${H}v-6`,stroke:'var(--rail)','stroke-width':1.5});if(!beat&&k)for(const v of TOP>85?[50,100]:[20,40,60])if(v<=TOP){mk('path',{d:`M0 ${y(v/TOP)}H${W-30}`,stroke:'var(--rail)','stroke-width':1,'stroke-dasharray':'2 5'});const t=mk('text',{x:W,y:y(v/TOP)+4,'text-anchor':'end','font-size':11,fill:'var(--dim)'});t.textContent=d?.lv?'':v+'%'}
  dd.dot=dd.line=null;if(!d||d.na)return;let p='';for(let i=0;i<=60;i++)p+=(i?'L':'M')+(i/60*W).toFixed(1)+' '+y(FX.at(d.c,i/60)*dd.q).toFixed(1);const col=beat?'var(--dim)':'var(--hot)';
  mk('path',{d:p+`L${W} ${H}L0 ${H}Z`,fill:col,opacity:beat?.1:.2});mk('path',{d:p,fill:'none',stroke:col,'stroke-width':beat?1.8:2.4,'stroke-linejoin':'round',...(beat||d.lv?{'stroke-dasharray':'5 4'}:{})});dd.line=mk('path',{stroke:'var(--ink)','stroke-width':1.2,opacity:.6});dd.dot=mk('circle',{r:5,fill:'var(--ink)'})}
function detTick(){if(!detOn||!dd||dd.m!==FX.mode||dd.g!==G[FX.sel])return;const{d,m}=dd,s=FX.side,x=d?val(dd.r,m,s):{t:'沒有資料',w:1,no:1},tx=x.t;if(tx!==dd.tx){dd.tx=tx;dd.b.innerHTML=x.u?`${x.t}<small>%</small>`:x.t;dd.b.className=x.u?'':'w'+(x.no||d?.na||dd.k==='beat'?' no':'')}
  if(dd.dot){const p=mod(m.t+(m.two&&s?.5:0)),a=FX.at(d.c,p),X=p*dd.W,Y=dd.H-2-a*dd.q*(dd.H-10);dd.dot.setAttribute('cx',X);dd.dot.setAttribute('cy',Y);dd.line.setAttribute('d',`M${X} ${dd.H}V${Y}`)}}
function place(){const d=$('det'),v=B.dataset.v;if(mob()){d.style.removeProperty('--dt');d.style.removeProperty('--db');return}const r=(v==='a'?$('dat'):$('stage')).getBoundingClientRect();d.style.setProperty('--dt',Math.round(r.top)+'px');d.style.setProperty('--db',Math.round(innerHeight-r.bottom+(v==='a'?0:0))+'px')}

// ---------- the library: body part, then muscle group, then one muscle; or just type. A muscle filter lists every movement that trains it, wherever it is filed
const EQ=[['bw','徒手'],['db','啞鈴'],['bb','槓鈴'],['mc','機械'],['rk','單槓與其他']],eqOf=id=>({徒手:'bw',啞鈴:'db',槓鈴:'bb',機械:'mc'})[TOOL[id]]||'rk';
const lf={part:-1,grp:-1,mus:'',eq:new Set,q:''},hay=m=>[m.zh,m.sn,TOOL[m.id],AIM[m.id],PART[FX.partOf(m.id)][0],...Object.keys(IX[m.id]||{}).filter(k=>IX[m.id][k][0]<3).map(k=>FX.short(k))].join(' ').toLowerCase();
$('lib').firstElementChild.innerHTML=`<div id="lbq"><label>${IC.search}<input type="search" placeholder="找動作、肌肉或器材" aria-label="搜尋動作" enterkeyhint="search" autocomplete="off"></label><button class="ib" id="lbx" aria-label="關閉">${IC.x}</button></div>
<div id="lbp" role="group" aria-label="部位"><button data-p="-1">${PALL}全部</button>${PART.map((p,i)=>`<button data-p="${i}">${PI[i]}${p[0]}</button>`).join('')}</div><div id="lbg" role="group" aria-label="肌群"></div><div id="lbm" role="group" aria-label="這個肌群的肌肉"></div>
<div id="lbh"><b></b><span></span><div id="lbe" role="group" aria-label="器材">${EQ.map(([k,l])=>`<button data-e="${k}" aria-label="${l}" title="${l}" aria-pressed="false">${IC[k]}</button>`).join('')}</div></div><div id="lbl"></div>`;
function libDraw(){const all=lf.part<0,gs=all?[]:GRP[lf.part][1],byM=lf.grp>=0,mem=byM?gs[lf.grp][1].split(' '):[];$('lbp').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.p===lf.part));
  $('lbg').hidden=all;$('lbg').innerHTML=all?'':`<button data-g="-1" aria-pressed="${!byM}">全部</button>`+gs.map((g,i)=>`<button data-g="${i}" aria-pressed="${i===lf.grp}">${g[0]}</button>`).join('');
  $('lbm').hidden=mem.length<2;$('lbm').innerHTML=mem.length<2?'':['',...mem].map(k=>`<button data-k="${k}" aria-pressed="${k===lf.mus}">${k?FX.short(k):'整組'}</button>`).join('');
  let L=byM?FX.find(lf.mus?[lf.mus]:mem):(all?MV:PART[lf.part][1].map(i=>mv[i])).map(m=>({m}));if(lf.eq.size)L=L.filter(x=>lf.eq.has(eqOf(x.m.id)));const q=lf.q.trim().toLowerCase();if(q)L=L.filter(x=>hay(x.m).includes(q));
  const zh=byM?(lf.mus?FX.short(lf.mus):gs[lf.grp][0]):'',one=byM&&(lf.mus||mem.length===1);$('lbh').firstElementChild.textContent=byM?`練${zh}的動作`:all?'全部動作':PART[lf.part][0]+'的動作';$('lbh').children[1].textContent=L.length+' 個';let i=0;
  const card=x=>`<button class="mc" data-v="${x.m.id}"${x.k?` data-k="${x.k}"`:''} aria-current="${x.m===FX.want}" style="--i:${i++}"><i class="th" style="--c:${x.m.i%8};--r:${x.m.i>>3}">${IC[eqOf(x.m.id)]}${x.t?`<em>${x.v?`<b>${x.v}</b>%`:'沒有數字'}</em>`:''}</i><b>${x.m.zh}</b><span>${TOOL[x.m.id]} · ${byM&&!one?FX.short(x.k):AIM[x.m.id]}</span></button>`;
  const secs=byM?[1,2,3].map(t=>[SECN[t]+(t===3?'　只是撐住姿勢，不算在練它':''),L.filter(x=>x.t===t)]):all&&!q?PART.map((p,k)=>[p[0],L.filter(x=>FX.partOf(x.m.id)===k)]):[['',L]];
  $('lbl').innerHTML=L.length?secs.filter(s=>s[1].length).map(([t,l])=>(t?`<h4>${t}</h4>`:'')+`<div class="gr">${l.map(card).join('')}</div>`).join('')+(byM&&L.some(x=>x.v)?'<h4>數字是佔全力的百分比；各研究用的重量不同，只能大概比</h4>':''):`<p id="lnone">沒有符合的動作，換個字或拿掉器材篩選</p>`;$('lbl').scrollTop=0}
function openLib(key){if(key){GRP.forEach((p,i)=>p[1].forEach((g,j)=>{const l=g[1].split(' ');if(l.includes(key)){lf.part=i;lf.grp=j;lf.mus=l.length>1?key:''}}));lf.q='';$('lbq').querySelector('input').value=''}else if(lf.grp<0&&!lf.q)lf.part=-1;
  libDraw();$('lib').classList.add('on');pop(false);src(false);if(!mob())setTimeout(()=>$('lbq').querySelector('input').focus(),60)}
const closeLib=()=>{$('lib').classList.remove('on');$('lbq').querySelector('input').blur()};
$('lib').onclick=e=>{if(e.target===$('lib'))return closeLib();const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(b.id==='lbx')closeLib();else if(d.p!=null){lf.part=+d.p;lf.grp=-1;lf.mus='';libDraw()}else if(d.g!=null){lf.grp=+d.g;lf.mus='';libDraw()}else if(d.e){lf.eq.has(d.e)?lf.eq.delete(d.e):lf.eq.add(d.e);b.setAttribute('aria-pressed',lf.eq.has(d.e));libDraw()}
  else if(d.v){d.k?FX.jump(d.v,d.k):FX.go(d.v);closeLib();title();if(d.k)openDet()}else if(d.k!=null){lf.mus=d.k;libDraw()}};
$('lbq').querySelector('input').oninput=e=>{lf.q=e.target.value;libDraw()};$('ttl').onclick=()=>openLib();

// pictures only once the sheet has really arrived; until then, and if it never does, the cards show the equipment icon
{const im=new Image;im.onload=()=>B.classList.add('pix');im.src='thumbs-d.jpg'}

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

// ---------- system
const src=o=>{const p=$('srcp');if(o&&!p.innerHTML)p.innerHTML=$('about').innerHTML;p.hidden=!o;$('bsrc').setAttribute('aria-expanded',o)};
$('bsrc').innerHTML=IC.info;$('bthm').innerHTML=IC.sun;$('bsrc').onclick=()=>src($('srcp').hidden);$('bthm').onclick=()=>FX.theme(!FX.day);
$('grab').onclick=()=>{B.classList.toggle('shut');later()};
let saved='a';try{saved=localStorage.fxLayout||'a'}catch{}
const setVar=seg($('var'),saved,v=>layout(v));
function layout(v){B.dataset.v=v;try{localStorage.fxLayout=v}catch{}$('dat').classList.remove('on');B.classList.remove('lst');B.classList.toggle('shut',mob());tools();closeDet();later()}
// the figure sits in the middle of whatever the layout leaves free
window.FXbox=()=>{const r=$('stage').getBoundingClientRect(),v=B.dataset.v,m=mob();let x=r.left,w=r.width,top=r.top+18,bot=r.bottom-48;if(m)w-=44;
  if(v==='b'&&!FX.dressed){const p=m?0:Math.min(190,w*.2);x+=p;w-=2*p}
  if(!m)for(const id of['det','dat']){const e=$(id);if(e.classList.contains('on')){const d=e.getBoundingClientRect();if(d.left<x+w&&d.left>x+200)w=d.left-18-x}}
  w=Math.max(220,w);bot=Math.max(top+200,bot);fit={x,w,top,bot};return{x,w,top,h:bot-top,bot}};
let lt=0;const later=()=>{clearTimeout(lt);lt=setTimeout(()=>{place();FX.refit();curve()},30)};
let idle=0;const wake=()=>{UI.classList.remove('idle');clearTimeout(idle);idle=setTimeout(()=>UI.classList.add('idle'),3800)};for(const e of['pointermove','pointerdown','keydown'])addEventListener(e,wake,{passive:true});
addEventListener('keydown',e=>{if(e.target.tagName==='INPUT'){if(e.key==='Escape')closeLib();return}if(e.key===' '&&!e.target.closest('button')){e.preventDefault();FX.toggle()}else if(e.key==='Escape'){closeLib();closeDet();pop(false);src(false)}else if(e.key==='/'){e.preventDefault();openLib()}});
addEventListener('resize',()=>{B.classList.toggle('shut',mob()&&B.classList.contains('shut'));later()});

// ---------- every frame
let lastCue='',lastPlay=null,fr=0;
function tick(){const now=performance.now(),dt=Math.min(.05,(now-orb.t)/1000);orb.t=now;orbit(dt);const m=FX.mode;if(m!==cur)return;const p=FX.phase;rail.style.setProperty('--p',p.toFixed(4));$('ph')?.style.setProperty('--p',p.toFixed(4));
  read();$('dl').style.transform=`translateX(${(-mod(sph.theta/(2*Math.PI))*$('dial').clientWidth*2).toFixed(1)}px)`;
  const c=FX.say(m,p);if(c!==lastCue){lastCue=c;$('cue').innerHTML=(m===mv.walk?'<b>左腿：</b>':'')+c;rail.setAttribute('aria-valuetext',c)}
  if(FX.playing!==lastPlay){lastPlay=FX.playing;$('pp').innerHTML=lastPlay?IC.pause:IC.play;$('pp').setAttribute('aria-label',lastPlay?'暫停':'播放')}
  for(const r of live){let best=null;for(let s=0;s<r.fl.length;s++){const x=val(r,m,s),q=Math.ceil(clamp(x.v/100)*24);if(q!==r.q[s]){r.q[s]=q;r.fl[s].style.setProperty('--v',q/24*100+'%')}if(!best||x.v>best.v)best=x}
    if(best.t!==r.tx){r.tx=best.t;const h=best.u?`${best.t}<small>%</small>`:best.t,c2='vv'+(best.w?' w':'');r.vv.innerHTML=r.sv.innerHTML=h;r.vv.className=r.sv.className=c2}}
  if(B.dataset.v==='c'){let b=null,bv=0;for(const r of live)for(let k=0;k<r.fl.length;k++){const x=val(r,m,k);if(x.u&&x.v>bv){bv=x.v;b=r}}const tx=b?b.i+'|'+Math.round(bv):'';if(tx!==tick.pk){tick.pk=tx;$('pk').innerHTML=b?`現在最用力<b>${nm(b.g)}</b><em style="color:${ramp(Math.max(bv,14))}">${Math.round(bv)}<small>%</small></em>`:''}}
  tags();detTick();if(++fr%20===0){paintTools();const d=FX.dressed;if(d!==tick.d){tick.d=d;later()}}}
function sync(){if(FX.mode!==cur)build();readDisp();paintTools();mark();title();if(detOn)drawDet()}
anchors();tools();build();sync();B.classList.toggle('shut',mob());layout(saved);setVar(saved);
FX.hooks.change=sync;FX.hooks.frame=tick;FX.hooks.tap=openDet;requestAnimationFrame(()=>{later();UI.classList.add('on')});
