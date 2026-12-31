# 十一個上半身變化和十二個核心動作：從 v14/before 打補丁 → <walker>
import json,sys,os,re,shutil
O=sys.argv[1].rstrip('/')+'/';H='v14/';B=H+'before/';s=open(B+'app.js').read();h=open(B+'index.html').read()
def r(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
def P(a,b,n=1):
    global h;assert h.count(a)==n,(h.count(a),a[:90]);h=h.replace(a,b)
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
NEW='incline dbbench dip chinup dbrow invrow frontraise revfly facepull ohext hammer crunch situp legraise plank sideplank twist abwheel birddog deadbug backext pallof climber'.split()
# ---- which skin is covered by cloth: kept per movement, only the two on screen are written to the mesh
r("*3;g.setAttribute('aHid',",";g.setAttribute('aHid',")
r("U.uHid.value.set(A.i,(Z||A).i)}","wearHid(A,Z||A)}\nlet hidOf=[];const baseHid=()=>baseHid.b||=new Uint8Array(clothBuf,CLO.hid[0],CLO.hid[1]);\nfunction wearHid(a,z){if(hidOf[0]===a&&hidOf[1]===z)return;hidOf=[a,z];const x=a.hb||baseHid(),y=z.hb||baseHid(),h=SKIN.hid,A=h.array;for(let i=0;i<h.count;i++){const b=7-(i&7),k=i>>3;A[i]=(x[k]>>b&1)|(y[k]>>b&1)<<1}h.needsUpdate=true}")
r("h=SKIN.hid,hb=new Uint8Array(b,...j.cloth.hid);for(let i=0;i<h.count;i++)if(hb[i>>3]>>(7-(i&7))&1)h.array[i]|=1<<m.i;h.needsUpdate=true;","hb=new Uint8Array(b,...j.cloth.hid);m.hb=hb;")
# ---- each hand on its own: a fist on the dumbbell, the other one flat on the bench
r("uGrip:{value:0}","uGrip:{value:new T.Vector2}");r("uniform float uGrip;","uniform vec2 uGrip;")
r("float x=abs(p.x),g=uGrip;","float x=abs(p.x),g=p.x>0.?uGrip.x:uGrip.y;")
r("float y=p.y;grip_(p,n);if(uGrip>0.&&","float y=p.y,G=p.x>0.?uGrip.x:uGrip.y;grip_(p,n);if(G>0.&&");r("max(vUp,.55*smoothstep(.24,.16,vRest.y))","max(vUp,max(.55*smoothstep(.24,.16,vRest.y),.70*am0*smoothstep(.885,.850,vRest.y)))");r(" if(g<0.){flex(p,n,c,g*w3*.24);flex(p,n,b,g*w2*.68);flex(p,n,a,g*w1*.92);return;}"," // flat hand, fitted so every finger pad, the thumb and the heel of the hand touch one plane within 1-5 mm. T fades fingers into thumb, B is the ball of the thumb, so no skin tears\n if(g<0.){vec2 q=vec2(x,p.z);float y0=p.y,T=smoothstep(-.022,.022,x-.262)*smoothstep(-.016,.016,y0-.805+.3*(q.y-.075)),F=1.-T,wt=smoothstep(-.008,.012,dot(vec2(y0,q.y)-vec2(.843,.0695),vec2(-.85,.52)))*T,B=smoothstep(.0195,.0495,q.y+.5*(x-.300))*smoothstep(-.022,.022,x-.270)*smoothstep(.800,.826,y0);\n  flex(p,n,c,g*w3*f4(x,vec4(.31,.27,.27,.29))*F);flex(p,n,b,g*w2*f4(x,vec4(.98,.68,.62,.78))*F);flex(p,n,a,g*w1*f4(x,vec4(.485,.47,.43,.30))*F);flex(p,n,vec2(.843,.0695),g*wt*.375);side(p,n,vec2(.300,.066),-g*wt*.28);side(p,n,vec2(.285,.055),-g*B*.55);flex(p,n,vec2(.893,.045),g*.1125*(1.-smoothstep(.868,.915,y0)));return;}")
r("// the hand closes:","void side(inout vec3 p,inout vec3 n,vec2 c,float a){float s=sin(a),k=cos(a),m=p.x>0.?1.:-1.;vec2 u=vec2(p.x*m,p.z)-c,v=vec2(n.x*m,n.z);u=vec2(k*u.x+s*u.y,k*u.y-s*u.x)+c;v=vec2(k*v.x+s*v.y,k*v.y-s*v.x);p.xz=vec2(u.x*m,u.y);n.xz=vec2(v.x*m,v.y);}\n// the hand closes:")
r("if(g==0.||x<.200||p.y>.885||p.y<.72)return;","if(g==0.||x<.200||p.y>(g<0.?.92:.885)||p.y<.72)return;")
r("vec3(0.,.015,-.0163)*uGrip*w","vec3(0.,.015,-.0163)*G*w")
r("U.uGrip.value=(A.grip||0)*(1-ease(blend*2.2))*(Z||blend<=0?1:0)+(Z?.grip||0)*ease(blend*2.2-1.2);if(!Z)U.uGrip.value=A.grip||0;","const gr=(m,i)=>m?(m.grip?.length?m.grip[i]:m.grip||0):0;for(const i of[0,1])U.uGrip.value.setComponent(i,Z?gr(A,i)*(1-ease(blend*2.2))+gr(Z,i)*ease(blend*2.2-1.2):gr(A,i));")
# ---- one-sided movements: the other side only helps a little
r("const f=m=>lvl(dat(g,m),m.t+(m.two?s*.5:0));","const f=m=>{const v=lvl(dat(g,m),m.t+(m.two?s*.5:0));return m.solo&&s&&v>0?(v>1.5?2+(v-2)*m.solo:v*m.solo):v};")
r("(S?'兩側一起':","(S?mode.side||'兩側一起':")
# ---- movements
MV={'incline':"zh:'上斜臥推',T:4,grip:1,w:2.4,z:-.10,y:.70,az:.95,el:.22,k:.95",'dbbench':"zh:'啞鈴臥推',T:4,grip:1,w:2.1,z:-.18,y:.60,az:.95,el:.28,k:.85",'dip':"zh:'雙槓撐體',T:4,grip:1,w:1.8,z:-.08,y:1.05,az:.90,el:.05,k:1.24",
'chinup':"zh:'反手引體',T:4,grip:1,w:1.7,z:0,y:1.15,az:2.35,el:.02,k:1.36",'dbrow':"zh:'單手啞鈴划船',sn:'單手划船',T:3.6,grip:[1,-1],solo:.12,side:'左手在做',w:2.0,z:.12,y:.62,az:1.85,el:.18,k:.86",'invrow':"zh:'反向划船',T:3.8,grip:1,w:2.3,z:-.66,y:.52,az:1.95,el:.14,k:.80",
'frontraise':"zh:'前平舉',T:3.6,grip:1,w:1.6,z:.14,y:.90,az:.80,k:1.02",'revfly':"zh:'反向飛鳥',T:3.8,grip:1,w:1.9,z:.04,y:.66,az:2.45,el:.24,k:.88",'facepull':"zh:'臉拉',T:3.6,grip:1,w:2.3,z:.52,y:1.05,az:2.15,el:.06,k:1.25",
'ohext':"zh:'過頭三頭伸展',sn:'過頭伸展',T:3.8,grip:1,w:1.4,z:-.04,y:1.10,az:2.25,el:.04,k:1.32",'hammer':"zh:'錘式彎舉',T:3.6,grip:1,w:1.3,z:.05,y:.90,az:.60,k:1.02",
'crunch':"zh:'捲腹',T:3.4,grip:-1,w:2.1,z:-.50,y:.26,az:1.12,el:.24,k:.56",'situp':"zh:'仰臥起坐',T:4,grip:-1,w:2.1,z:-.50,y:.44,az:1.12,el:.18,k:.70",'legraise':"zh:'懸垂舉腿',T:4,grip:1,w:1.9,z:.14,y:1.15,az:1.05,el:.02,k:1.36",
'plank':"zh:'棒式',T:9,grip:-1,w:2.1,z:.80,y:.26,az:1.15,el:.20,k:.56",'sideplank':"zh:'側棒式',T:9,grip:-1,solo:.45,side:'下面這側',w:2.1,z:.08,y:.34,az:.22,el:.14,k:.60",'twist':"zh:'俄羅斯轉體',T:3.6,grip:.55,w:1.8,z:-.34,y:.42,az:.62,el:.18,k:.70",
'abwheel':"zh:'健腹輪',T:4.6,grip:1,w:2.4,z:.44,y:.34,az:1.15,el:.18,k:.64",'birddog':"zh:'鳥狗式',T:7,two:1,grip:-1,w:2.3,z:.05,y:.34,az:1.15,el:.20,k:.64",'deadbug':"zh:'死蟲式',T:6,two:1,grip:-1,w:2.3,z:-.18,y:.34,az:1.12,el:.24,k:.62",
'backext':"zh:'背部伸展',T:4,grip:-1,w:2.0,z:.10,y:.66,az:1.90,el:.10,k:.98",'pallof':"zh:'抗旋推',T:4.4,grip:1,w:2.3,z:.12,y:.94,az:-.62,el:.08,k:1.08",'climber':"zh:'登山者',T:2.8,two:1,grip:-1,w:2.0,z:.68,y:.32,az:1.15,el:.20,k:.60"}
assert list(MV)==NEW
r("w:1.9,z:.22,y:1.06,az:2.20,el:.08,k:1.26}];","w:1.9,z:.22,y:1.06,az:2.20,el:.08,k:1.26},\n "+",\n ".join("{id:'%s',file:1,arm:1,%s}"%q for q in MV.items())+"];")
TOOL=dict(incline='槓鈴',dbbench='啞鈴',dip='雙槓',chinup='單槓',dbrow='啞鈴',invrow='低單槓',frontraise='啞鈴',revfly='啞鈴',facepull='機械',ohext='啞鈴',hammer='啞鈴',crunch='徒手',situp='徒手',legraise='單槓',plank='徒手',sideplank='徒手',twist='徒手',abwheel='健腹輪',birddog='徒手',deadbug='徒手',backext='羅馬椅',pallof='機械',climber='徒手')
AIM=dict(incline='胸、肩前側',dbbench='胸、肩前側',dip='胸、三頭',chinup='背闊、二頭',dbrow='背闊、中背',invrow='背闊、中背',frontraise='肩前側',revfly='肩後側、中背',facepull='肩後側、中背',ohext='上臂後側',hammer='上臂前側',crunch='腹部正面',situp='髖前側、腹部',legraise='腹部、髖前側',plank='腹部側面、正面',sideplank='腹部側面、臀側',twist='腹部側面',abwheel='腹部、背闊',birddog='臀、下背',deadbug='腹部',backext='下背',pallof='腹部側面',climber='髖前側、腹部')
q=lambda d:','.join("%s:'%s'"%x for x in d.items())
r("pushdown:'機械'};","pushdown:'機械',"+q(TOOL)+"};");r("pushdown:'上臂後側'};","pushdown:'上臂後側',"+q(AIM)+"};")
i=s.index("['胸',['pushup'");j=s.index("],partOf=",i)
s=s[:i]+"['胸',['pushup','bench','incline','dbbench','fly','dip']],['背',['pullup','chinup','pulldown','row','bentrow','dbrow','invrow','shrug']],['肩',['ohp','latraise','frontraise','revfly','facepull']],['手臂',['curl','hammer','pushdown','ohext']],['核心',['crunch','situp','legraise','plank','sideplank','twist','abwheel','birddog','deadbug','backext','pallof','climber']]"+s[j:]
# ---- index of what each movement trains
i=s.index("const IX=");j=s.index(";\n",i);IX=json.loads(s[i+9:j]);T={'主力':1,'輔助':2,'穩定':3}
for m in NEW:
    a=json.load(open(H+'mov/%s.act.json'%m));IX[m]={k:[T[v['tier']],int(v['m']+.5) if v.get('m') else 0] for k,v in a.items() if v['tier'] in T}
for m,q in IX.items():   # one way of rounding everywhere, the same as the card's
    f=B+m+'.json'
    if m not in NEW and os.path.exists(f):
        for k,v in json.load(open(f)).get('act',{}).items():
            if k in q and v.get('m') and q[k][1]:q[k][1]=int(v['m']+.5)
s=s[:i]+"const IX="+J(IX)+s[j:]
i=s.index("const FACE=");j=s.index(";",i);s=s[:i]+"const FACE="+open(H+'face.json' if os.path.exists(H+'face.json') else 'v12/face.json').read().strip()+s[j:]
r("{pullup:'ld',bentrow:'ld'}","{pullup:'ld',bentrow:'ld',chinup:'ld',dbrow:'ld',dbbench:'pec',dip:'tb',revfly:'dp',facepull:'dp',twist:'obl',deadbug:'ra',pallof:'obl',climber:'ra',sideplank:'obl',backext:'ers'}")
# ---- words
AX=dict(incline=['手伸直','槓鈴到胸口','手伸直'],dbbench=['手伸直','最低點','手伸直'],dip=['撐直','最低點','撐直'],chinup=['吊著','下巴過槓','吊著'],dbrow=['手伸直','拉到腰邊','手伸直'],invrow=['手伸直','胸口碰槓','手伸直'],frontraise=['在大腿前','舉到肩高','在大腿前'],revfly=['手垂下','打開到最大','手垂下'],facepull=['手伸直','拉到臉旁','手伸直'],ohext=['手彎著','手伸直','手彎著'],hammer=['手伸直','彎到最多','手伸直'],
 crunch=['躺平','捲到最高','躺平'],situp=['躺平','坐直','躺平'],legraise=['吊著','腿抬到最高','吊著'],plank=['膝蓋著地','撐住','膝蓋著地'],sideplank=['髖放低','撐住','髖放低'],twist=['中間','中間','中間'],abwheel=['輪子在手下','滾到最遠','輪子在手下'],birddog=['四點撐地','換另一邊','四點撐地'],deadbug=['手腳舉著','換另一邊','手腳舉著'],backext=['身體成直線','最低點','身體成直線'],pallof=['手在胸前','推到最遠','手在胸前'],climber=['撐直','換另一腳','撐直'])
r("pushdown:['手彎著','手伸直','手彎著']","pushdown:['手彎著','手伸直','手彎著'],"+','.join(k+':'+J(v) for k,v in AX.items()))
ST=dict(incline=[(.05,'躺在 30 度的椅子上，手伸直'),(.42,'慢慢放到上胸'),(.51,'槓鈴碰到上胸'),(.90,'往上推，胸和肩前側一起用力'),(1.01,'手伸直，準備再放')],
dbbench=[(.05,'兩個啞鈴在胸口上方'),(.42,'慢慢放到胸口兩側'),(.51,'最低點，胸口被拉長'),(.90,'往上推，兩手慢慢靠近'),(1.01,'手伸直，準備再放')],
dip=[(.05,'手撐直，身體離地'),(.44,'身體稍微前傾，慢慢往下'),(.52,'上臂接近水平'),(.92,'把手肘推直，身體撐起來'),(1.01,'手撐直，準備再下')],
chinup=[(.05,'手心朝自己，吊在單槓上'),(.42,'把手肘往下拉，身體上升'),(.52,'最高點，下巴過槓'),(.94,'慢慢放下'),(1.01,'手伸直，準備再拉')],
dbrow=[(.05,'一手撐著椅子，另一手伸直'),(.40,'手肘往後往上拉'),(.50,'啞鈴到腰邊，背夾緊'),(.92,'慢慢放下，背保持不動'),(1.01,'手伸直，準備再拉')],
invrow=[(.05,'手伸直，身體成一直線'),(.42,'把胸口拉向槓子'),(.52,'胸口碰到槓子，肩胛骨夾緊'),(.93,'慢慢放下，身體保持一直線'),(1.01,'手伸直，準備再拉')],
frontraise=[(.05,'啞鈴在大腿前面'),(.42,'手往前抬高'),(.50,'到肩膀的高度，肩前側最用力'),(.92,'慢慢放下'),(1.01,'啞鈴在大腿前面，準備再抬')],
revfly=[(.05,'身體往前傾，手垂下'),(.42,'手往兩邊打開，手肘微彎'),(.50,'開到最大，肩胛骨往中間夾'),(.92,'慢慢放下'),(1.01,'手垂下，準備再開')],
facepull=[(.05,'手往前伸直，握住繩索'),(.40,'手肘抬高，往臉的方向拉'),(.52,'手到耳朵旁邊，肩胛骨夾緊'),(.92,'慢慢放回去'),(1.01,'手伸直，準備再拉')],
ohext=[(.05,'手肘朝上，啞鈴在頭後面'),(.42,'上臂不動，把手往上伸直'),(.50,'手伸直，三頭最用力'),(.92,'慢慢放回頭後面'),(1.01,'手肘朝上，準備再伸')],
hammer=[(.05,'手伸直，拇指朝前'),(.42,'彎手肘，手心一直朝內'),(.50,'彎到最多'),(.93,'慢慢放下'),(1.01,'手伸直，準備再彎')],
crunch=[(.05,'躺平，膝蓋彎著'),(.42,'把上背捲離地面，腰還貼著地'),(.52,'捲到最高，腹部最用力'),(.92,'慢慢躺回去'),(1.01,'躺平，準備再捲')],
situp=[(.05,'躺平，膝蓋彎著'),(.22,'先把上背捲起來'),(.44,'用髖前側把身體拉到坐直'),(.52,'坐直'),(.94,'慢慢躺回去'),(1.01,'躺平，準備再起來')],
legraise=[(.05,'手伸直，吊在單槓上'),(.26,'腿伸直往前抬'),(.44,'繼續抬，骨盆往上捲'),(.52,'最高點，腹部最用力'),(.95,'慢慢放下，不要甩'),(1.01,'吊著，準備再抬')],
plank=[(.03,'手肘撐地，膝蓋著地'),(.20,'膝蓋離地，身體撐成一直線'),(.80,'撐住不動，正常呼吸'),(.97,'膝蓋慢慢放回地上'),(1.01,'休息一下，準備再撐')],
sideplank=[(.04,'側躺，手肘在肩膀下面'),(.24,'把髖抬起來，身體成一直線'),(.78,'撐住不動，下面這側最用力'),(.96,'髖慢慢放低'),(1.01,'準備再撐')],
twist=[(.04,'上身後仰，手在胸前'),(.25,'往左邊轉'),(.50,'轉回中間'),(.75,'往右邊轉'),(1.01,'轉回中間')],
abwheel=[(.05,'跪著，輪子在肩膀下面'),(.44,'慢慢往前滾，腰不要塌'),(.52,'滾到最遠，腹部最用力'),(.94,'把輪子拉回來'),(1.01,'輪子回到肩膀下面')],
birddog=[(.02,'手和膝蓋撐地'),(.22,'左手往前、右腳往後伸直'),(.28,'撐住，骨盆保持水平'),(.48,'慢慢收回來'),(.52,'手和膝蓋撐地'),(.72,'右手往前、左腳往後伸直'),(.78,'撐住，骨盆保持水平'),(1.01,'慢慢收回來')],
deadbug=[(.02,'躺著，手腳舉在空中'),(.22,'左手往後、右腳往前放低'),(.28,'快碰到地，腰貼著地板'),(.48,'慢慢收回來'),(.52,'手腳舉在空中'),(.72,'右手往後、左腳往前放低'),(.78,'快碰到地，腰貼著地板'),(1.01,'慢慢收回來')],
backext=[(.05,'身體成一直線，手抱胸前'),(.42,'上身慢慢往下彎'),(.50,'最低點'),(.92,'用下背和臀把上身抬起來'),(1.01,'身體成一直線，準備再下')],
pallof=[(.05,'把手在胸前，纜繩從旁邊拉著'),(.36,'手往前推，身體不要轉'),(.58,'手伸直，腹部側面最用力'),(.92,'慢慢收回胸前'),(1.01,'把手在胸前，準備再推')],
climber=[(.02,'手撐直，身體成一直線'),(.20,'左膝往胸口拉'),(.49,'左腳踩回去'),(.52,'手撐直，身體成一直線'),(.70,'右膝往胸口拉'),(1.01,'右腳踩回去')])
r("\nwalk:[[.10,'腳跟著地","\n"+',\n'.join(k+':['+','.join("[%s,'%s']"%(str(a).lstrip('0'),b) for a,b in v)+']' for k,v in ST.items())+",\nwalk:[[.10,'腳跟著地")
# ---- equipment
# long names have a short form for the button and the small bars; the title and the menu keep the whole name
r("$('motn').textContent=mv[v].zh;","$('motn').textContent=mv[v].sn||mv[v].zh;")
import re as _re
i_=s.index("return`<button data-v=\"${m.id}\" class=");e_=s.index("\n",i_);l_=s[i_:e_];assert l_.count('m.zh')==1;s=s[:i_]+l_.replace('m.zh','m.sn||m.zh')+s[e_:]
# the leg press seat hung in the air: a post on each side carries its cross bar down to the frame
r("bar([-.33,SEAT[0]-.085,SEAT[1]+.02],[.33,SEAT[0]-.085,SEAT[1]+.02],.05,.05,frameM,g)}","bar([-.33,SEAT[0]-.085,SEAT[1]+.02],[.33,SEAT[0]-.085,SEAT[1]+.02],.05,.05,frameM,g);for(const s of[-1,1])bar([s*.33,.07,SEAT[1]+.02],[s*.33,SEAT[0]-.06,SEAT[1]+.02],.05,.05,frameM,g)}")
r("  const KEYS=['rdl',",open(H+'equip14.js').read()+"  const KEYS=['rdl',");r("'latraise','curl','pushdown'];for(const k of KEYS)","'latraise','curl','pushdown',"+','.join("'%s'"%k for k in NEW)+"];for(const k of KEYS)")
r("const RIDE={\n","const RIDE={\n"+open(H+'ride14.js').read());r("'row','pushdown','ohp'].includes(k)?2:1)","'row','pushdown','ohp','dip','chinup','facepull','ohext','legraise','pallof'].includes(k)?2:1)")
# ---- sources
L=lambda u,t:"${L_('%s','%s')}"%(u,t);REV=L('https://pmc.ncbi.nlm.nih.gov/articles/PMC7345922/','Oliva-Lozano 與 Muyor 的回顧（2020）');ESC=L('https://pmc.ncbi.nlm.nih.gov/articles/PMC4922527/','Escamilla 等人（2016）');ACE='ACE 的肩部研究（2014）';KIM=L('https://pmc.ncbi.nlm.nih.gov/articles/PMC4792997/','Kim 與 Lee（2016）')
SRC=[('上斜臥推',L('https://pmc.ncbi.nlm.nih.gov/articles/PMC7579505/','Rodríguez-Ridao 等人（2020）')+'、'+L('https://pubmed.ncbi.nlm.nih.gov/25799093/','Lauver 等人（2016）')+'，兩份差三倍以上。'),('啞鈴臥推、反向飛鳥、臉拉','沒有找到能用的百分比，只照相近動作和肌肉的作用推論。'),('雙槓撐體、前平舉',ACE+'，不是期刊論文。雙槓撐體的胸和三頭沒有數字。'),
('反手引體','Youdas 等人（2010），三種握法合在一起的範圍，取低的那頭。'),('單手啞鈴划船',L('https://pmc.ncbi.nlm.nih.gov/articles/PMC449729/','Lehman 等人（2004）')+'裡引用的數字。'),('反向划船',L('https://pubmed.ncbi.nlm.nih.gov/26422610/','Youdas 等人（2016）')+'、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC7734360/','Youdas 等人的懸吊版')+'、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC10516423/','Vural 等人（2023）')+'。'),
('過頭三頭伸展','Soncin 等人（2014）、Goto 等人（2022），量的是躺著做的版本。'),('錘式彎舉','Uysal 等人（2026），用的是中立握的槓。'),('捲腹、仰臥起坐',REV+'、'+ESC+'、'+KIM+'。'),('懸垂舉腿','Kim 與 Lee、Oliva-Lozano 的回顧，量的都是躺著抬腿，不是吊著。'),
('棒式','Oliva-Lozano 的回顧、Escamilla 等人、'+L('https://doi.org/10.1016/j.jelekin.2012.02.017','García-Vaquero 等人（2012）')+'、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC13457960/','Tahani 等人')+'、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC13215240/','Saglam 等人（2026）')+'。'),
('側棒式','Oliva-Lozano 的回顧、Escamilla 等人、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC9312545/','Juan-Recio 等人（2022）')+'、'+L('https://doi.org/10.1016/j.jmpt.2025.09.016','Nam 與 Oh')+'。最用力的腰方肌（約 88%）這個模型沒有畫。'),('健腹輪','Oliva-Lozano 的回顧、'+L('https://doi.org/10.2519/jospt.2010.3073','Escamilla 等人（2010）')+'，量的是跪姿滾出和瑞士球。'),
('鳥狗式','Oliva-Lozano 的回顧、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC6350668/','Macadam 與 Feser 的回顧（2019）')+'、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC4004121/','Garrison 等人（2014）')+'。'),('背部伸展','Oliva-Lozano 的回顧、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC5404334/','Schellenberg 等人（2017）')+'、'+L('https://pmc.ncbi.nlm.nih.gov/articles/PMC13782218/','Wu 等人')+'。'),('俄羅斯轉體、死蟲式、抗旋推、登山者','沒有找到能用的百分比，只照論文摘要和肌肉的作用推論。')]
r("<li>沒有數字的上半身肌肉，作用照",'\n'.join('<li>%s：%s</li>'%q for q in SRC)+"\n<li>沒有數字的上半身肌肉，作用照")
r("MV,mv,IX,FACE,","MV,mv,IX,FACE,TOOL,PART,")
open(O+'app.js','w').write(s)
P('二十四個健身動作照部位選','四十七個動作照部位選');open(O+'index.html','w').write(h)
# ---- data
for m in NEW:
    j=json.load(open(H+'mov/%s.json'%m));
    if m in('plank','sideplank'):  # the levelled hand sits 4 mm higher than the old tilted one
        for b in('handL','handR'):
            if m=='plank' or b=='handL':
                for q in j['frames'][json.load(open(H+'before/walk.json' if os.path.exists(H+'before/walk.json') else 'v13/before/walk.json'))['bones'].index(b)]:q[5]=round(q[5]-.004,5)
    j['act']=json.load(open(H+'mov/%s.act.json'%m));c=H+'mov/%s.cloth.json'%m
    if os.path.exists(c):j['cloth']=json.load(open(c));shutil.copy(H+'mov/%s.bin'%m,O+m+'.bin')
    else:print('no cloth yet',m)
    json.dump(j,open(O+m+'.json','w'),separators=(',',':'),ensure_ascii=False)
print(len(s),len(h))
