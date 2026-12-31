# second batch of 2026-12-30 into walker/app.js (everything except the muscle table IX, which act22.py writes). python3 app22.py <walker folder>; safe to run once only
import sys
p=sys.argv[1]+'/app.js';s=open(p).read();assert "id:'goblet'" not in s
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));s=s.replace(a,b)
rep("{id:'skull',file:1,arm:1,zh:'仰臥臂屈伸',T:3.8,grip:1,w:2.2,z:-.26,y:.64,az:1.05,el:.26,k:.88}];",
"""{id:'skull',file:1,arm:1,zh:'仰臥臂屈伸',T:3.8,grip:1,w:2.2,z:-.26,y:.64,az:1.05,el:.26,k:.88},
 {id:'goblet',file:1,arm:1,zh:'高腳杯深蹲',T:4.4,grip:1,w:1.75,z:.02,az:.80},
 {id:'sumo',file:1,arm:1,zh:'相撲硬舉',T:4.6,grip:1,w:1.9,z:.02,y:.78,az:.62,el:.14,k:.96},
 {id:'bridge',file:1,arm:1,zh:'橋式',T:3.8,grip:-1,w:2.1,z:-.52,y:.30,az:1.12,el:.22,k:.60},
 {id:'goodmorning',file:1,arm:1,zh:'早安',T:4.6,grip:1,w:1.75,z:-.06,y:.82,az:1.25,el:.12,k:.98},
 {id:'incdb',file:1,arm:1,zh:'上斜啞鈴臥推',sn:'上斜啞鈴推',T:4,grip:1,w:2.2,z:-.10,y:.70,az:.95,el:.22,k:.95},
 {id:'cgbench',file:1,arm:1,zh:'窄握臥推',T:4,grip:1,w:2.3,z:-.22,y:.62,az:.95,el:.30,k:.85},
 {id:'uprow',file:1,arm:1,zh:'直立划船',T:3.6,grip:1,w:1.75,z:.02,y:.95,az:.62,el:.06,k:1.08},
 {id:'bbcurl',file:1,arm:1,zh:'槓鈴彎舉',T:3.6,grip:1,w:1.75,z:.05,y:.90,az:.60,k:1.02}];""")
rep("skull:'槓鈴'};","skull:'槓鈴',goblet:'壺鈴',sumo:'槓鈴',bridge:'徒手',goodmorning:'槓鈴',incdb:'啞鈴',cgbench:'槓鈴',uprow:'槓鈴',bbcurl:'槓鈴'};")
rep("'deadlift','kbswing']]","'deadlift','kbswing','goblet','sumo','goodmorning','bridge']]")
rep("'dip','cablefly']]","'dip','cablefly','incdb']]")
rep("'facepull','dbpress']]","'facepull','dbpress','uprow']]")
rep("'ohext','skull','wristcurl'","'ohext','skull','bbcurl','cgbench','wristcurl'")
rep("skull:'上臂後側'};","skull:'上臂後側',goblet:'大腿前側、臀',sumo:'大腿前側、臀',bridge:'臀',goodmorning:'大腿後側、臀、下背',incdb:'胸、肩前側',cgbench:'上臂後側、胸',uprow:'肩側面、上斜方',bbcurl:'上臂前側'};")
rep("skull:[[.05,'手伸直，槓在胸口上方偏後'],[.40,'上臂不動，只彎手肘，槓往額頭放'],[.52,'最低點，三頭拉到最長'],[.90,'上臂不動，把手伸直'],[1.01,'手伸直，準備再放']],",
"""skull:[[.05,'手伸直，槓在胸口上方偏後'],[.40,'上臂不動，只彎手肘，槓往額頭放'],[.52,'最低點，三頭拉到最長'],[.90,'上臂不動，把手伸直'],[1.01,'手伸直，準備再放']],
goblet:[[.05,'站穩，壺鈴抱在胸前，手肘朝下'],[.44,'膝蓋往外開，往下坐到兩腳之間'],[.54,'最低點，上身盡量直'],[.80,'腳踩穩，往上站'],[.90,'快站直，臀部收尾'],[1.01,'站穩，壺鈴抱在胸前']],
sumo:[[.05,'站直，兩腳站寬、腳尖朝外'],[.30,'屁股往後，槓鈴貼著身體往下'],[.44,'膝蓋順著腳尖往外彎'],[.54,'槓片碰到地面，背還是直的'],[.72,'腳往兩邊撐開地面，槓鈴離地'],[.88,'臀部往前推，站直'],[1.01,'站直，槓鈴在大腿前']],
bridge:[[.05,'躺平，膝蓋彎著，腳踩地'],[.38,'腳跟踩地，把臀部往上頂'],[.52,'最高點，肩膀到膝蓋成一直線'],[.92,'慢慢放下'],[1.01,'臀部回到地面，準備再頂']],
goodmorning:[[.05,'站直，槓鈴壓在上背，膝蓋微彎'],[.30,'屁股往後推，上身往前倒'],[.46,'背保持平直，大腿後側拉長'],[.54,'最低點，上身接近水平'],[.80,'臀部往前推，把上身帶起來'],[1.01,'站直，槓鈴壓在上背']],
incdb:[[.05,'手伸直，啞鈴在肩膀正上方'],[.40,'慢慢放下，手肘往外往下'],[.52,'最低點，啞鈴在上胸兩側'],[.88,'往上推，胸的上半最用力'],[1.01,'手伸直，準備再放']],
cgbench:[[.05,'手伸直，兩手和肩膀一樣寬'],[.40,'手肘貼近身體，慢慢放下'],[.52,'槓碰到下胸'],[.88,'往上推，三頭最用力'],[1.01,'手伸直，準備再放']],
uprow:[[.05,'站直，槓鈴在大腿前，手握得窄'],[.38,'手肘帶頭往上，槓貼著身體'],[.50,'槓到胸口上方，手肘比手高'],[.90,'慢慢放下'],[1.01,'手伸直，準備再拉']],
bbcurl:[[.05,'手伸直，手心朝前握槓'],[.42,'上臂貼著身體，只彎手肘'],[.50,'彎到最多，二頭最用力'],[.93,'慢慢放下'],[1.01,'手伸直，準備再彎']],""")
rep('skull:["手伸直","彎到最多","手伸直"]};','skull:["手伸直","彎到最多","手伸直"],goblet:["站直","最低點","站直"],sumo:["站直","槓片著地","站直"],bridge:["躺平","頂到最高","躺平"],goodmorning:["站直","上身水平","站直"],incdb:["手伸直","最低點","手伸直"],cgbench:["手伸直","槓到下胸","手伸直"],uprow:["手伸直","拉到胸口","手伸直"],bbcurl:["手伸直","彎到最多","手伸直"]};')
rep("'dbpress','skull'];for(const k of KEYS)","'dbpress','skull','goblet','sumo','bridge','goodmorning','incdb','cgbench','uprow','bbcurl'];for(const k of KEYS)")
rep("'forearmrot','splitsquat','dbpress'].map","'forearmrot','splitsquat','dbpress','incdb'].map")
rep("dbpress:'da',skull:'tb'}[m.id]","dbpress:'da',skull:'tb',goblet:'vl',sumo:'vl',bridge:'gx',goodmorning:'bf',incdb:'pec',cgbench:'tb',uprow:'dm',bbcurl:'bb'}[m.id]")
rep("for(const k of['splitsquat','dbpress']){const g=G[k]=new T.Group();G[k+'D']=[dumb(),dumb()];g.add(...G[k+'D'])}",
"""for(const k of['splitsquat','dbpress','incdb']){const g=G[k]=new T.Group();G[k+'D']=[dumb(),dumb()];g.add(...G[k+'D'])}
  // second batch: a bell held at the chest, three more big bars, a lighter bar for the arms and shoulders, the incline bench without its rack, the flat bench with it once more
  const kbell=()=>{const b=new T.Group();rod([-.082,0,0],[.082,0,0],.0155,dark,b,20);for(const s of[-1,1]){rod([s*.082,0,0],[s*.060,-.085,0],.0155,dark,b,18);mesh(new T.SphereGeometry(.0155,16,12),dark,b,s*.082,0,0)}mesh(new T.SphereGeometry(.098,36,24),dark,b,0,-.172,0);rod([0,-.262,0],[0,-.270,0],.055,dark,b,28);return b};
  const lightbar=()=>{const g=new T.Group();rod([-.655,0,0],[.655,0,0],.014,steel,g,24);for(const s of[-1,1]){rod([s*.655,0,0],[s*.685,0,0],.036,steel,g,28);rod([s*.685,0,0],[s*1.10,0,0],.025,steel,g,28);disc(g,s*.706,.150,.040);rod([s*.730,0,0],[s*.770,0,0],.038,dark,g,28)}return g};
  {const g=G.goblet=new T.Group();g.add(G.gbB=kbell())}
  G.sumo=barbell();G.goodmorning=barbell();G.uprow=lightbar();G.bbcurl=lightbar();
  {const g=G.incdb,a=30*RD,n=[-Math.cos(a),-Math.sin(a)],d=[Math.sin(a),-Math.cos(a)],P=(s,o)=>[0,n[0]*(-.3907+o)+d[0]*s,n[1]*(-.3907+o)+d[1]*s];
    const c=P(.62,.0425),p=mesh(slab(.30,.88,.085,.04,.018),pad,g,...c);p.rotation.x=-(Math.PI/2-a);const q=P(.62,.096),u=mesh(slab(.24,.80,.022,.02,.004),dark,g,...q);u.rotation.x=-(Math.PI/2-a);
    turn(mesh(slab(.30,.34,.075,.04,.016),pad,g,0,.4055,.105),Math.PI/2);bar([0,.335,-.10],[0,.335,.25],.06,.06,frameM,g);bar(P(.26,.13),P(.96,.13),.05,.05,frameM,g);bar([0,.33,.18],[0,.05,.18],.06,.06,frameM,g);const h=P(.80,.14);bar(h,[0,.05,h[2]-.06],.06,.06,frameM,g);bar([0,.06,.18],[0,.06,h[2]-.06],.06,.05,frameM,g);for(const z of[.18,h[2]-.06])bar([-.27,.03,z],[.27,.03,z],.06,.055,frameM,g)}
  {const g=G.cgbench=new T.Group();flat(g,-.80,.28);g.add(G.cgB=barbell());for(const s of[-1,1]){bar([s*.56,.05,-.74],[s*.56,1.02,-.74],.05,.06,frameM,g);bar([s*.56,.03,-.96],[s*.56,.03,-.50],.06,.05,frameM,g);bar([s*.56,.965,-.71],[s*.56,.965,-.63],.045,.018,dark,g);bar([s*.56,.965,-.632],[s*.56,1.005,-.632],.045,.014,dark,g)}bar([-.56,.03,-.74],[.56,.03,-.74],.05,.05,frameM,g);bar([-.56,.34,-.74],[.56,.34,-.74],.05,.05,frameM,g)}""")
rep("['abwheel',-.33,.33,-.66,.36]])mat(","['abwheel',-.33,.33,-.66,.36],['bridge',-.33,.33,-1.46,.32]])mat(")
rep("  skull:(g,at,e)=>{const b=at(e.bar);EQ.G.skB.position.set(0,b[0],b[1])},",
"""  skull:(g,at,e)=>{const b=at(e.bar);EQ.G.skB.position.set(0,b[0],b[1])},cgbench:(g,at,e)=>{const b=at(e.bar);EQ.G.cgB.position.set(0,b[0],b[1])},
  sumo:(g,at,e)=>{const b=at(e.bar);g.position.set(0,b[0],b[1])},uprow:(g,at,e)=>{const b=at(e.bar);g.position.set(0,b[0],b[1])},bbcurl:(g,at,e)=>{const b=at(e.bar);g.position.set(0,b[0],b[1])},goodmorning:(g,at,e,v)=>{const b=at(e.bar);g.position.set(0,b[0]+(1-v)*.10,b[1])},
  // held by its two side posts: the handle sits just above the fists and the bell hangs straight down
  goblet:()=>{const H=[0,1].map(i=>new T.Vector3(i?-.26:.26,.812,.0805).applyMatrix4(U.uB.value[B['hand'+'LR'[i]]])),o=EQ.G.gbB;o.position.copy(H[0].add(H[1]).multiplyScalar(.5));o.position.y+=.042-lift},""")
open(p,'w').write(s);print('app.js patched',len(s))
