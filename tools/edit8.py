s=open('app.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r("new Float32Array(48)","new Float32Array(NA)");r("const NB=D.bones.length,U=","const NB=D.bones.length,NA=(D.groups.length+1)*2,U=")
r("uniform float uAct[48]","uniform float uAct[${NA}]")
r("vA=uAct[gi];","vA=max(uAct[gi],0.);");r("vId=aId;vHas=gi>1?1.:0.;","vId=aId;vHas=gi>1&&uAct[gi]>-.5?1.:0.;")
r("g.setAttribute('aC',new T.BufferAttribute(dec('c'),4));","const col=dec('c');for(let i=0;i<L.count;i++)col[i*4+3]=D.names[p.array[i*4+3]]?.[1]??0;g.setAttribute('aC',new T.BufferAttribute(col,4));")
i=s.index("const curve=(g,p)=>");j=s.index("\n",i)
s=s[:i]+"""// w: the data set behind a muscle in one motion, or null when no usable measurement was found.
// lvl: colour level. No data -1 (grey); measured but flat stays low; muscles that peak under 10% of full strength never pass yellow.
const dat=(g,S)=>S?g.squat:g.walk,lvl=(d,p)=>!d?-1:d.flat?.10:at(d.c,p)*(d.low?.30:1);"""+s[j:]
i=s.index("  const e=ease(blend);D.groups.forEach((g,k)");j=s.index("\n",i)
s=s[:i]+"""  const e=ease(blend),bl=(a,b)=>a<0||b<0?(e>.5?b:a):a+(b-a)*e;D.groups.forEach((g,k)=>{const z=lvl(g.squat,sq);U.uAct.value[(k+1)*2]=bl(lvl(g.walk,phase),z);U.uAct.value[(k+1)*2+1]=bl(lvl(g.walk,phase+.5),z)})}"""+s[j:]
# card
i=s.index("function drawPlot()");j=s.index("const ro=new ResizeObserver(drawPlot)")
s=s[:i]+"""function drawPlot(){W=plot.clientWidth;H=plot.clientHeight;if(!W)return;plot.replaceChildren();dot=line=null;const S=mode==='squat',w=dat(D.groups[sel],S),y=a=>H-3-a*(H-10);
  mk('path',{d:`M0 ${H}H${W}M${W*(S?.46:.61)} ${H}v-6`,stroke:'var(--rail)','stroke-width':1.5});mk('path',{d:`M0 ${y(1)}H${W}M0 ${y(.5)}H${W}`,stroke:'var(--rail)','stroke-width':1,'stroke-dasharray':'2 5'});if(!w)return;
  const k=w.flat?.3:1;let d='';for(let i=0;i<=60;i++)d+=(i?'L':'M')+(i/60*W).toFixed(1)+' '+y(at(w.c,i/60)*k).toFixed(1);
  mk('path',{d:d+`L${W} ${H}L0 ${H}Z`,fill:'var(--hot)',opacity:.2});mk('path',{d,fill:'none',stroke:'var(--hot)','stroke-width':2.4,'stroke-linejoin':'round'});line=mk('path',{stroke:'var(--ink)','stroke-width':1.2,opacity:.6});dot=mk('circle',{r:5,fill:'var(--ink)'})}
"""+s[j:]
i=s.index("  $('src').textContent=S?");j=s.index("plot.setAttribute('aria-label',S?'一次深蹲",i)
s=s[:i]+"$('src').innerHTML=srcText(dat(g,S),S);"+s[j:]
r("function cardText(){","""const REF={V:['實測','Van Criekinge 2023'],S:['讀論文圖','Sylos-Labini 2018'],P:['讀論文圖','Pellegrini 2015']};
function srcText(w,S){if(!w)return`<b>沒有可靠資料</b><span>還沒找到${S?'深蹲':'走路'}時可以用的公開曲線，所以留灰色，不用猜的補。</span>`;
  const[kind,who]=REF[w.ref]||['實測','GaitAtlas'],few=w.n<15;let t=w.s>1?`${w.s} 份公開資料的平均。`:`來自 ${who}${few?'，人數少，當參考':''}。`;
  if(w.m)t+=`最用力時約是全力的 ${Math.round(w.m)}%${w.ms>1?`（${w.ms} 份研究，${Math.round(w.lo)}–${Math.round(w.hi)}%）`:`（一份研究，${w.mn} 人）`}。`;
  if(w.uv)t+=`最高只有約 ${Math.round(w.uv)} 微伏，非常低。`;if(w.ref==='P'&&!w.flat)t+='論文只給相對值，沒有絕對大小，所以顏色調淡。';else if(w.low&&!w.flat)t+='整體很低，所以顏色最多到黃色。';
  return`<b>${kind} · ${w.n} 人</b><span>${t}</span>`}
function cardText(){""")
r("a=(S?sqCurve:curve)(D.groups[sel],p);if(dot){const x=p*W,y=H-3-a*(H-10);","w=dat(D.groups[sel],S),a=w?at(w.c,p):0;if(dot){const x=p*W,y=H-3-a*(w.flat?.3:1)*(H-10);")
i=s.index("$('pct').innerHTML=s+");j=s.index("\n",i)
s=s[:i]+"$('pct').innerHTML=!w?'—':w.flat?'一直很低':s+'<small> %</small>';$('pct').className=w&&!w.flat?'':'txt';$('side').textContent=(S?'兩側一起':selSide?'右側':'左側')+(!w?'':w.flat?'，幾乎不變':'，佔它自己的最高點');"+s[j:]
# look
r("vec3 rest=mix(uPa,uPb,hs)*mix(.72,1.45,fract(hs*7.31)),none=mix(vec3(.30,.29,.27),vec3(.42,.405,.375),hs)*mix(.62,1.,uDay);",
"vec3 rest=mix(uPa,uPb,hs)*mix(.82,1.25,fract(hs*7.31)),none=mix(vec3(.30,.29,.27),vec3(.40,.385,.36),hs)*mix(.62,1.,uDay);\n // muscles without a usable measurement carry thin diagonal hatching, as on a map\n {float dp=uVp.z,h=abs(fract((gl_FragCoord.x+gl_FragCoord.y)/(6.5*dp))-.5)*6.5*dp;none*=mix(.66,1.,smoothstep(.35*dp,.85*dp,h));}")
r("(1.+fibre*.16)","(1.+fibre*.34)")
r("U.uVp.value.y=R.getPixelRatio()","U.uVp.value.z=R.getPixelRatio();U.uVp.value.y=R.getPixelRatio()");r("clamp(1.15*(4.6/","clamp(.95*(4.6/")
r("uPa:[.018,.070,.400],uPb:[.035,.125,.560],uPt:[.42,.52,.72]","uPa:[.050,.105,.255],uPb:[.075,.150,.335],uPt:[.46,.52,.62]")
# about
i=s.index("$('about').innerHTML=`");j=s.index("$('info').onclick")
s=s[:i]+"""const L_=(u,t)=>`<a href="${u}" target="_blank" rel="noopener">${t}</a>`,KN={'CC-BY-4.0':'CC BY 4.0','CC0-1.0':'CC0','CC-BY-3.0-NL':'CC BY 3.0 NL'};
$('about').innerHTML=`<h2>顏色怎麼看</h2>
<p>每塊肌肉跟自己在這個動作裡的最高點比：藍色沒用力，綠、黃、橘到紅越來越用力。兩塊的顏色不能互比誰的力量大。</p>
<p>最高點還不到全力 10% 的肌肉，最多只到黃色。量過但一直很低、幾乎不變的，固定是綠色。灰色斜線是沒有可靠資料。</p>
<h2>走路</h2>
<p>髖、膝、踝的角度，是 ${D.n.HipAngles} 位健康成人赤腳走路的平均，只微調到腳踩地時不打滑。骨盆左右晃動、手臂擺動和步速是推估。</p>
<p>腿和下背的肌電是實測平均。三角肌、背闊肌、二頭肌、三頭肌、前臂、腹直肌沒有公開的原始數字，曲線是從論文的圖上描下來的，每份 9 到 16 人，讀圖會有幾個百分點的誤差。</p>
<h2>深蹲</h2>
<p>髖、膝、踝的角度是 41 人、3 份資料的平均。軀幹前傾、手臂和腳的寬度是推估，只確認過腳掌不動、重心在腳掌上方。</p>
<p>肌電是實測平均，但臀大肌、臀中肌只有 12 人，比目魚肌只有 9 人。軀幹和手臂沒找到可用的深蹲曲線。</p>
<h2>來源</h2>
<p>走路：${L_('https://doi.org/10.1038/s41597-023-02767-y','Van Criekinge 等人（2023）')}，CC0。${L_('https://doi.org/10.3389/fphys.2018.00179','Sylos-Labini 等人（2018）')}圖 3 與 ${L_('https://doi.org/10.1371/journal.pone.0138906','Pellegrini 等人（2015）')}圖 4，CC BY 4.0，由我們描成曲線。</p>
<p>合併資料：${L_('https://doi.org/10.5281/zenodo.24016895','GaitAtlas 1.0.0')}，CC BY 4.0，按人數加權平均。</p>
<details><summary>用到的 ${D.src.length} 份原始資料</summary><ol>${D.src.map(x=>`<li>${x.doi?L_('https://doi.org/'+x.doi,x.t):x.t}（${KN[x.l]||x.l}）</li>`).join('')}</ol></details>
<p>人體：${L_('https://github.com/Charleeh/ecorche','Écorché')}，CC BY-SA 4.0，取自 BodyParts3D（© The Database Center for Life Science，CC BY 4.0）與 Z-Anatomy（Gauthier Kervyn，CC BY-SA 4.0）。已精簡網格、彎曲手指並綁定骨架；改過的模型同樣以 ${L_('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0')} 分享。頭部是簡化的人偶頭形，透視時才看得到頭骨。</p>
<p>3D 顯示：three.js，MIT。</p><p style="margin:0">這是原型，沒有經過解剖或醫療專業人員校對，不能用於醫療判斷。</p>`;
"""+s[j:]
open('app.js','w').write(s)
h=open('index.html').read()
def q(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:60]);h=h.replace(a,b)
q('>插畫</button>','>圖解</button>')
q('<span>沒用力</span><span>最用力</span><b><em></em>還沒有資料</b>','<span>沒用力</span><span>它的最高點</span><b><em></em>沒有可靠資料</b>')
q('#leg em{width:12px;height:12px;border-radius:3px;background:#8f8d88}','#leg em{width:14px;height:14px;border-radius:3px;background:repeating-linear-gradient(135deg,#8f8d88 0 3px,#68665f 3px 4px)}')
q('#2a5fd0 0 5%','#4a6ca0 0 5%')
q('#side{color:var(--dim);font-size:13px}','#pct.txt{font-size:32px;line-height:1.8}#side{color:var(--dim);font-size:13px}')
q('#src{margin:10px 0 0;color:var(--dim);font-size:13px;line-height:1.5}','#src{margin:12px 0 0;color:var(--dim);font-size:13px;line-height:1.5}#src b{display:block;color:var(--ink);font-weight:700}#about details{margin:0 0 12px}#about summary{cursor:pointer}#about ol{margin:8px 0 0;padding-left:22px;font-size:13px}#about li{margin-bottom:6px;overflow-wrap:anywhere}')
q('#src{display:none}','#src{grid-column:1/3;margin:4px 0 0;font-size:12px}#src span{display:none}#pct.txt{font-size:24px;line-height:1.5}')
open('index.html','w').write(h)
