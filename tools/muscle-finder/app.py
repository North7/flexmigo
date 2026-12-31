# 點肌肉找動作：從 v12/before 的 app.js、index.html、walk.json 打補丁 → <walker>
import json,sys,os,re
O=sys.argv[1].rstrip('/')+'/';H=os.path.dirname(os.path.abspath(__file__))+'/';BE=H+'before/'
s=open(BE+'app.js').read();h=open(BE+'index.html').read();W=json.load(open(BE+'walk.json'))
def r(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
def P(a,b,n=1):
    global h;assert h.count(a)==n,(h.count(a),a[:90]);h=h.replace(a,b)
# ---- 肌群：部位 → 白話肌群 → 肌肉
GRP=[['腿',[['大腿前側','rf vl vm vi'],['大腿後側','bf st sm'],['臀部','gx'],['臀側面','gm gn tfl'],['大腿內側','add'],['小腿','gas sol tp fib fbr ta ext'],['髖前側','ilp sar']]],
 ['胸',[['胸大肌','pec'],['前鋸肌','sa']]],['背',[['背闊肌','ld tmj'],['上斜方','tz lev'],['中背','tzm tzl rho'],['下背','ers']]],['肩',[['肩前側','da'],['肩側面','dm'],['肩後側','dp'],['肩袖','inf sup']]],
 ['手臂',[['上臂前側','bb bra'],['上臂後側','tb anc'],['前臂','fcu ecu']]],['核心',[['腹部正面','ra'],['腹部側面','obl']]]]
keys=[k for _,g in GRP for _,m in g for k in m.split()];G=W['groups'];assert sorted(keys)==sorted(g['key'] for g in G),set(keys)^{g['key'] for g in G}
# ---- 深蹲的兩塊深層肌肉：分級表有、頁面原本空著
Wj=lambda i:json.load(open(O+i+'.json'))
bs=Wj('bsquat')['act']
for g in G:
    if g['key'] in('vi','add'):assert not g.get('squat');g['squat']=bs[g['key']]
json.dump(W,open(O+'walk.json','w'),ensure_ascii=False,separators=(',',':'))
# ---- 每個動作練到什麼（只收主力、輔助、穩定）：1 主力 2 輔助 3 穩定，加上百分比
SQ=dict(vl=1,vm=1,vi=1,rf=2,add=2,ers=3,gm=3,ta=3)   # 分級表「徒手深蹲」
ids=re.findall(r"\{id:'(\w+)'",s[s.index('const MV=['):s.index('const TOOL=')]);assert len(ids)==24
T={'主力':1,'輔助':2,'穩定':3};IX={}
for i in ids:
    if i=='walk':continue
    a={g['key']:g['squat'] for g in G if g.get('squat')} if i=='squat' else Wj(i)['act']
    IX[i]={k:[t,round(v['m']) if v.get('m') else 0] for k,v in a.items() if (t:=SQ.get(k) if i=='squat' else T.get(v['tier']))}
FACE=json.load(open(H+'face.json'))
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
# ---- 程式
r("$('moves').innerHTML=PART.map(([k,l])=>`<div>${l.map(","$('moves').innerHTML=`<div id=\"hit\"></div>`+PART.map(([k,l])=>`<div class=\"g\">${l.map(")
r("</div>`).join('')+`<nav class=\"seg\" id=\"part\" aria-label=\"部位\">${PART.map(([k],i)=>`<button data-v=\"${i}\">${k}</button>`).join('')}</nav>`;",
  "</div>`).join('')+`<div id=\"mem\" role=\"group\" aria-label=\"這個肌群的肌肉\"></div><div id=\"grp\" role=\"group\" aria-label=\"肌群\"></div><nav class=\"seg\" id=\"part\" aria-label=\"部位\">${GRP.map(([k],i)=>`<button data-v=\"${i}\">${k}</button>`).join('')}</nav>`;")
r("const partTab=v=>document.querySelectorAll('#moves>div').forEach((d,i)=>d.hidden=i!=v);let setPart;",
"""// body part -> muscle group -> one muscle; the list then holds every movement that trains it, whatever part the movement belongs to
let setPart,part=0,grp=-1,mus='';const G_=k=>D.groups.findIndex(g=>g.key===k),short=k=>D.groups[G_(k)].zh.replace(/（.*/,''),TOP3=['','主力','輔助','穩定'];
const find=ks=>MV.filter(m=>IX[m.id]).map(m=>{const k=ks.filter(k=>IX[m.id][k]).sort((a,b)=>IX[m.id][a][0]-IX[m.id][b][0]||IX[m.id][b][1]-IX[m.id][a][1])[0];return k&&{m,k,t:IX[m.id][k][0],v:IX[m.id][k][1]}}).filter(Boolean).sort((a,b)=>a.t-b.t||b.v-a.v);
function filt(){const gs=GRP[part][1],all=part<PART.length;if(!all&&grp<0)grp=0;const on=grp>=0,ks=on?(mus?[mus]:gs[grp][1].split(' ')):[];document.querySelectorAll('#moves>.g').forEach((d,i)=>d.hidden=on||i!==part);
  $('grp').innerHTML=(all?`<button data-g="-1" aria-pressed="${!on}">全部</button>`:'')+gs.map((g,i)=>`<button data-g="${i}" aria-pressed="${i===grp}">${g[0]}</button>`).join('');
  const mem=on?gs[grp][1].split(' '):[];$('mem').hidden=mem.length<2;$('mem').innerHTML=mem.length<2?'':['',...mem].map(k=>`<button data-k="${k}" aria-pressed="${k===mus}">${k?short(k):'整組'}</button>`).join('');
  $('hit').hidden=!on;if(!on)return edges();const L=find(ks),zh=mus?short(mus):gs[grp][0],one=ks.length===1,n=L.filter(x=>x.t<3).length;let i=0;
  const row=x=>`<button data-v="${x.m.id}" data-k="${x.k}" aria-pressed="${x.m===want}" style="--i:${i++}"><b>${x.m.zh}</b><span>${TOOL[x.m.id]}${one?'':' · '+short(x.k)}</span>${x.v?`<u><i style="width:${Math.min(100,x.v)}%;background:${band(x.v)[2]}"></i></u><em>${x.v}%</em>`:'<em class="no">沒有數字</em>'}</button>`;
  $('hit').innerHTML=`<h3>${n?`練${zh}的動作`:`這 ${MV.length} 個動作裡，沒有專門練${zh}的`}</h3>`+[1,2].map(t=>{const l=L.filter(x=>x.t===t);return l.length?`<p>${TOP3[t]}</p><div>${l.map(row).join('')}</div>`:''}).join('')+(L.length>n?`<p>穩定<small>只是撐住姿勢，不算在練它</small></p><div class="st">${L.slice(n).map(x=>`<button data-v="${x.m.id}" data-k="${x.k}" aria-pressed="${x.m===want}">${x.m.zh}</button>`).join('')}</div>`:'')+(L.some(x=>x.v&&x.t<3)?`<footer>數字是佔全力的百分比，各研究的重量不同，只能大概比</footer>`:'');$('hit').scrollTop=0;edges()}
const edges=()=>{for(const e of[$('grp'),$('mem')]){e.classList.toggle('l',e.scrollLeft>4);e.classList.toggle('r',e.scrollLeft<e.scrollWidth-e.clientWidth-4)}},seen=()=>{for(const e of[$('grp'),$('mem')]){const b=e.querySelector('[aria-pressed=true]');if(b)e.scrollLeft=b.offsetLeft-(e.clientWidth-b.offsetWidth)/2}edges()};
const partTab=v=>{part=+v;grp=-1;mus='';filt();$('grp').scrollLeft=0;edges()};
const byMuscle=k=>{GRP.forEach((p,i)=>p[1].forEach((g,j)=>{const l=g[1].split(' ');if(l.includes(k)){part=i;grp=j;mus=l.length>1?k:''}}));sheet(true,1);setPart(part+'');filt();seen()};
// go to a movement and keep looking at the same muscle: turn to the side where it shows, and open the outer layer if it lies underneath
let face=null;const jump=(id,k)=>{const i=G_(k),f=FACE[id]?.[k]||[];chosen=1;if(i>=0&&i!==sel){sel=i;selSide=0;U.uSel.value=i+1;cardText()}sheet(false);face={id,az:f[0]};setMot(id);view='q';setView('q');
  if(!dressed){const l=document.querySelector('#lay [aria-pressed=true]').dataset.v;if(f[1]&&l!=='deep')setLay('deep');else if(!f[1]&&(l==='deep'||l==='bone'))setLay('all')}if(mode.id===id)goView('q');choose(id)};
""")
r("const sheet=o=>{const s=$('moves');if(o===s.classList.contains('on'))return;if(o){const p=partOf(want.id);partTab(p);setPart(p+'')}",
  "const sheet=(o,keep)=>{const s=$('moves');if(o===s.classList.contains('on'))return;if(o&&!keep){const p=partOf(want.id);partTab(p);setPart(p+'')}")
r("e.target.closest('#moves,#mot')","e.target.closest('#moves,#mot,#more')")
r("document.querySelectorAll('#moves>div button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===v))","document.querySelectorAll('#moves [data-v]:not(#part *)').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===v))")
r("$('moves').onclick=e=>{const b=e.target.closest('#moves>div button');if(b){setMot(b.dataset.v);sheet(false);choose(b.dataset.v)}};",
"""$('moves').onclick=e=>{const b=e.target.closest('#moves>div button');if(!b)return;const d=b.dataset;if(d.g!=null){grp=+d.g;mus='';filt();b.isConnected||$('grp').querySelector(`[data-g="${d.g}"]`)?.focus({preventScroll:true});const k=grp>=0&&GRP[part][1][grp][1];if(k&&!k.includes(' ')){chosen=1;pick(G_(k),0)}seen()}
  else if(d.v&&d.k)jump(d.v,d.k);else if(d.k!=null){mus=d.k;filt();if(mus){chosen=1;pick(G_(mus),0)}seen()}else{face=null;setMot(d.v);sheet(false);choose(d.v)}};
for(const e of[$('grp'),$('mem')])e.onscroll=edges;$('more').onclick=()=>byMuscle(D.groups[sel].key);$('cmp').onclick=e=>{const b=e.target.closest('button');if(b)jump(b.dataset.v,D.groups[sel].key)};""")
r("seg('lay','all',v=>{","const setLay_=seg('lay','all',v=>layTo(v)),setLay=v=>{setLay_(v);layTo(v)},layTo=(v=>{")
r("const setView=seg('view','q',v=>goView(v));","const setView=seg('view','q',v=>{if(v!=='q')face=null;goView(v)});")
r("if(k==='q'){az=mode.az||az;","if(k==='q'){az=(face?.id===mode.id?face.az:null)??mode.az??az;")
r("PART.findIndex(p=>p[1].includes(v));","PART.findIndex(p=>p[1].includes(v));\nconst GRP="+J(GRP)+";\n// what each movement trains: 1 main, 2 helper, 3 only holds still; then the peak in % of full effort, 0 when no study gives one\nconst IX="+J(IX)+";\n// the side to look from, and 1 when the muscle lies under another one; only where the movement's own view does not show it\nconst FACE="+J(FACE)+";")
# 卡片
r("return`<div class=\"${m===mode?'on':''}\"><span>${m.zh}</span>","return`<button data-v=\"${m.id}\" class=\"${m===mode?'on':''}\"><span>${m.zh}</span>")
r("</i></u><em>${s}</em></div>`}).join('')}","</i></u><em>${s}</em></button>`}).join('')}")
r("$('cmp').innerHTML=cmpText(g);","$('cmp').innerHTML=cmpText(g);{const l=find([g.key]),n=l.filter(x=>x.t<3).length;$('more').hidden=!l.length;$('more').innerHTML=`<span>${n?'練這塊的':'用到這塊的'}</span> ${n||l.length} 個動作<svg class=\"i\" viewBox=\"0 0 24 24\"><path d=\"M9.5 7l5 5-5 5\"/></svg>`}")
r("MV,mv,get cur()","MV,mv,IX,FACE,GRP,pose,equip,EQ,jump,byMuscle,G_,get cur()")
open(O+'app.js','w').write(s)
# ---- 頁面
P('#moves>div{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}#moves>div[hidden]{display:none}','#moves>.g{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}#moves [hidden]{display:none!important}')
P('overflow:auto;box-sizing:border-box;padding:18px 20px 20px;','overflow:hidden;display:flex;flex-direction:column;box-sizing:border-box;padding:18px 20px 20px;')
P('#moves #part button{display:block;padding:0 20px;','#moves #part button{display:block;padding:0 18px;')
P('#look{position:fixed;left:50%;top:calc(16px','''#moves #grp,#moves #mem{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;overscroll-behavior-x:contain;margin:12px -20px 0;padding:0 20px;--a:#000;--b:#000;-webkit-mask:linear-gradient(90deg,var(--a),#000 56px calc(100% - 56px),var(--b));mask:linear-gradient(90deg,var(--a),#000 56px calc(100% - 56px),var(--b))}#moves #grp.l,#moves #mem.l{--a:transparent}#moves #grp.r,#moves #mem.r{--b:transparent}#grp::-webkit-scrollbar,#mem::-webkit-scrollbar{display:none}
#moves #grp button,#moves #mem button{flex:none;height:36px;padding:0 13px;border-radius:99px;font-size:14px;white-space:nowrap}#moves #grp button:first-child,#moves #mem button:first-child{margin-left:auto}#moves #grp button:last-child,#moves #mem button:last-child{margin-right:auto}#moves #grp button[aria-pressed=true]{background:var(--ink);color:var(--bg);font-weight:700}#moves #mem{margin-top:10px}#moves #mem button{padding:0 10px;color:var(--dim)}#moves #mem button[aria-pressed=true]{background:none;color:var(--ink);font-weight:700;box-shadow:inset 0 -2px var(--hot);border-radius:0}#moves #mem+#grp{margin-top:8px}
#moves>*{flex:none}#moves>.g,#moves>#hit{flex:0 1 auto;min-height:0;overflow:hidden auto;scrollbar-width:thin;scrollbar-color:var(--rail) transparent;overscroll-behavior:contain}#hit{margin:0 -12px;padding:0 12px}#hit h3{margin:0 0 2px;font-size:18px;line-height:1.35}#hit p{margin:12px 0 2px;font-size:13px;color:var(--dim)}#hit p small{font-size:12px;margin-left:8px}#hit footer{margin-top:12px;font-size:12px;color:var(--dim)}#hit div{display:grid;grid-template-columns:1fr 1fr;gap:2px 12px;margin:0 -12px}
#moves #hit div:not(.st) button{display:grid;grid-template-columns:minmax(0,1fr) 84px 3.1em;column-gap:10px;align-items:center;animation:rise .38s cubic-bezier(.3,1.4,.5,1) backwards;animation-delay:calc(var(--i)*28ms)}#hit button b,#hit button span{grid-column:1}#hit u{grid-column:2;grid-row:1/3;height:8px;border-radius:4px;background:var(--well);overflow:hidden}#hit button:hover u,#hit [aria-pressed=true] u{background:#0003}#hit u i{display:block;height:100%;border-radius:4px;transform-origin:0 50%;animation:grow .6s cubic-bezier(.3,1.2,.5,1) backwards;animation-delay:calc(var(--i)*28ms + .08s)}#hit em{grid-column:3;grid-row:1/3;font-style:normal;text-align:right;font-weight:700;font-variant-numeric:tabular-nums}#hit em.no{grid-column:2/4;font-weight:400;font-size:13px;color:var(--dim)}#hit [aria-pressed=true] em.no{color:inherit}#hit [aria-pressed=true] u i{background:var(--onhot)!important}
#hit .st{display:flex;flex-wrap:wrap;gap:0}#moves #hit .st button{padding:7px 12px;font-size:14px}@keyframes rise{from{opacity:0;transform:translateY(10px)}}@keyframes grow{from{transform:scaleX(0)}}
#more{display:flex;align-items:center;justify-content:center;gap:4px;width:100%;height:38px;margin-top:12px;border-radius:99px;background:var(--well);font-size:14px;font-weight:700;transition:transform .35s cubic-bezier(.3,2.2,.5,1)}#more[hidden]{display:none}#more:active,#cmp button:active{transform:scale(.96)}#more svg{width:16px;height:16px;stroke-width:2.4}
#look{position:fixed;left:50%;top:calc(16px''')
P('#cmp div{display:grid;','#cmp button{display:grid;width:100%;text-align:left;transition:transform .35s cubic-bezier(.3,2.2,.5,1);')
P('grid-template-columns:42px 1fr 56px;gap:8px','grid-template-columns:54px 1fr 40px;gap:8px')
P('#cmp div{flex:1;','#cmp button{flex:1;')
P('#moves{padding:14px 10px 12px}#moves>div{grid-template-columns:repeat(2,1fr);gap:2px}#moves #part button{padding:0 16px}','#moves{padding:14px 10px 12px}#moves>.g{grid-template-columns:repeat(2,1fr);gap:2px}#moves #part button{padding:0 13px}#moves #grp,#moves #mem{margin-left:-10px;margin-right:-10px;padding:0 10px}#hit{margin:0;padding:4px 10px 0}#hit div{grid-template-columns:1fr;margin:0 -10px}#moves #hit div:not(.st) button{padding:5px 10px}#hit h3{font-size:16px}#hit p{margin-top:8px}#hit footer{margin-top:8px}#more{position:absolute;right:6px;bottom:0;width:auto;height:34px;margin:0;padding:0 8px 0 10px;background:none;font-size:13px}#more span{display:none}')
P('#src{grid-column:1/3;margin:2px 0 0;','#src{grid-column:1/3;margin:2px 92px 0 0;min-height:17px;')
P('#cmp{margin-top:8px}#src{margin-top:8px}}','#cmp{margin-top:8px}#src{margin-top:8px}#more{margin-top:8px;height:34px}}')
P('{*{transition:none!important}}','{*{transition:none!important;animation:none!important}}')
P('</div><p id="src"></p></section>','</div><p id="src"></p><button id="more"></button></section>')
P('點一塊肌肉看它在一步裡什麼時候用力。','點一塊肌肉看它什麼時候用力，再列出練它的動作。')
open(O+'index.html','w').write(h);print(len(s),len(h),len(J(IX)),len(J(FACE)))
