# eight more movements into walker/app.js (everything except the muscle table IX, which act21.py writes). python3 app21.py <walker folder>; safe to run once only
import sys
p=sys.argv[1]+'/app.js';s=open(p).read();assert 'frontsquat' not in s
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));s=s.replace(a,b)
rep("{id:'forearmrot',file:1,arm:1,zh:'前臂旋轉',T:4.4,grip:1,w:1.75,z:-.10,y:.56,az:.82,el:.24,k:.72}];",
"""{id:'forearmrot',file:1,arm:1,zh:'前臂旋轉',T:4.4,grip:1,w:1.75,z:-.10,y:.56,az:.82,el:.24,k:.72},
 // eight more of the common ones
 {id:'frontsquat',file:1,arm:1,zh:'前蹲',T:4.4,grip:.8,w:1.75,z:.02,az:.80},
 {id:'splitsquat',file:1,arm:1,zh:'保加利亞分腿蹲',sn:'分腿蹲',T:4.2,grip:1,w:2.0,z:-.26,y:.80,az:1.20,el:.14,k:.98},
 {id:'deadlift',file:1,arm:1,zh:'傳統硬舉',T:4.6,grip:1,w:1.75,z:.02,y:.78,az:.95,el:.14,k:.96},
 {id:'kbswing',file:1,arm:1,zh:'壺鈴擺盪',T:2.2,grip:1,w:1.75,z:.10,y:.86,az:1.25,el:.12},
 {id:'cablefly',file:1,arm:1,zh:'繩索夾胸',T:4,grip:1,w:2.5,z:.02,y:1.04,az:.50,el:.10,k:1.24},
 {id:'sapulldown',file:1,arm:1,zh:'直臂下拉',T:3.8,grip:1,w:2.2,z:.42,y:1.08,az:2.05,el:.08,k:1.28},
 {id:'dbpress',file:1,arm:1,zh:'啞鈴肩推',T:4,grip:1,w:1.75,z:.02,y:1.08,az:.62,el:.06,k:1.28},
 {id:'skull',file:1,arm:1,zh:'仰臥臂屈伸',T:3.8,grip:1,w:2.2,z:-.26,y:.64,az:1.05,el:.26,k:.88}];""")
rep("forearmrot:'啞鈴'};","forearmrot:'啞鈴',frontsquat:'槓鈴',splitsquat:'啞鈴',deadlift:'槓鈴',kbswing:'壺鈴',cablefly:'機械',sapulldown:'機械',dbpress:'啞鈴',skull:'槓鈴'};")
rep("'legext','legcurl','hipabd','hipadd']],['胸',['pushup','bench','incline','dbbench','fly','dip']],['背',['pullup','chinup','pulldown','row','bentrow','dbrow','invrow','shrug']],['肩',['ohp','latraise','frontraise','revfly','facepull']],['手臂',['curl','hammer','pushdown','ohext','wristcurl','revwrist','forearmrot']]",
"'legext','legcurl','hipabd','hipadd','frontsquat','splitsquat','deadlift','kbswing']],['胸',['pushup','bench','incline','dbbench','fly','dip','cablefly']],['背',['pullup','chinup','pulldown','row','bentrow','dbrow','invrow','shrug','sapulldown']],['肩',['ohp','latraise','frontraise','revfly','facepull','dbpress']],['手臂',['curl','hammer','pushdown','ohext','skull','wristcurl','revwrist','forearmrot']]")
rep("forearmrot:'前臂、上臂前側'};","forearmrot:'前臂、上臂前側',frontsquat:'大腿前側、臀',splitsquat:'大腿前側、臀',deadlift:'臀、大腿後側、下背',kbswing:'臀、大腿後側',cablefly:'胸',sapulldown:'背闊',dbpress:'肩、三頭',skull:'上臂後側'};")
rep("forearmrot:[[.05,'拇指朝上，前臂貼著大腿'],[.20,'慢慢把手心轉向上'],[.30,'手心朝上，轉到底'],[.50,'轉回拇指朝上'],[.70,'繼續把手心轉向下'],[.80,'手心朝下，轉到底'],[1.01,'轉回拇指朝上']],",
"""forearmrot:[[.05,'拇指朝上，前臂貼著大腿'],[.20,'慢慢把手心轉向上'],[.30,'手心朝上，轉到底'],[.50,'轉回拇指朝上'],[.70,'繼續把手心轉向下'],[.80,'手心朝下，轉到底'],[1.01,'轉回拇指朝上']],
frontsquat:[[.05,'站穩，槓鈴架在肩膀前面，手肘抬高'],[.44,'往下坐，身體盡量挺直'],[.54,'最低點，大腿前側最用力'],[.80,'腳踩穩往上站，手肘不要掉'],[.90,'快站直'],[1.01,'站穩，槓鈴架在肩膀前面']],
splitsquat:[[.05,'後腳背放在椅子上，前腳站穩'],[.42,'身體直直往下，重量在前腳'],[.52,'最低點，後膝快碰到地'],[.86,'前腳用力踩，往上站'],[1.01,'站直，準備再往下']],
deadlift:[[.05,'站直，槓鈴貼著大腿'],[.30,'屁股往後，槓鈴貼著腿往下'],[.44,'膝蓋跟著彎，背保持平直'],[.54,'槓片碰到地面，背還是直的'],[.70,'腳用力踩地，槓鈴離地'],[.86,'槓過膝蓋後，臀部往前推'],[1.01,'站直，槓鈴貼著大腿']],
kbswing:[[.06,'壺鈴在兩腿之間，屁股往後'],[.26,'臀部用力往前頂，把壺鈴甩出去'],[.44,'手只是跟著，壺鈴往上飄'],[.56,'最高點，到胸口的高度'],[.80,'讓壺鈴自己落下，貼近身體才往後坐'],[1.01,'壺鈴回到兩腿之間']],
cablefly:[[.06,'手臂張開，胸口拉開'],[.40,'手肘微彎，兩手往前往下抱'],[.52,'兩手在身體前面靠攏，胸最用力'],[.92,'慢慢張開，胸口拉長'],[1.01,'手臂張開，準備再夾']],
sapulldown:[[.06,'手臂伸直，橫桿在頭的上方'],[.40,'手肘不彎，用背把橫桿往下壓'],[.52,'橫桿壓到大腿前，背闊最用力'],[.92,'慢慢放回去，背拉長'],[1.01,'手臂伸直，準備再壓']],
dbpress:[[.05,'啞鈴在肩膀兩側，手肘在下面'],[.42,'往上推，啞鈴往中間靠'],[.54,'推到頭頂，手快伸直'],[.92,'慢慢放回肩膀兩側'],[1.01,'啞鈴在肩膀兩側，準備再推']],
skull:[[.05,'手伸直，槓在胸口上方偏後'],[.40,'上臂不動，只彎手肘，槓往額頭放'],[.52,'最低點，三頭拉到最長'],[.90,'上臂不動，把手伸直'],[1.01,'手伸直，準備再放']],""")
rep('forearmrot:["拇指朝上","轉向另一邊","拇指朝上"]};','forearmrot:["拇指朝上","轉向另一邊","拇指朝上"],frontsquat:["站直","最低點","站直"],splitsquat:["站直","最低點","站直"],deadlift:["站直","槓片著地","站直"],kbswing:["兩腿之間","胸口高度","兩腿之間"],cablefly:["手臂張開","夾到最緊","手臂張開"],sapulldown:["橫桿在上","壓到大腿","橫桿在上"],dbpress:["在肩膀旁","推到頭頂","在肩膀旁"],skull:["手伸直","彎到最多","手伸直"]};')
rep("'wristcurl','revwrist','forearmrot'];for(const k of KEYS)","'wristcurl','revwrist','forearmrot','frontsquat','splitsquat','deadlift','kbswing','cablefly','sapulldown','dbpress','skull'];for(const k of KEYS)")
rep("'ohext','hammer','dbrow','wristcurl','revwrist','forearmrot'].map","'ohext','hammer','dbrow','wristcurl','revwrist','forearmrot','splitsquat','dbpress'].map")
rep("wristcurl:'fcu',revwrist:'ecu',forearmrot:'bra'}[m.id]","wristcurl:'fcu',revwrist:'ecu',forearmrot:'bra',frontsquat:'vl',splitsquat:'vl',deadlift:'gx',kbswing:'gx',cablefly:'pec',sapulldown:'ld',dbpress:'da',skull:'tb'}[m.id]")
rep("'ohext','legraise','pallof'].includes(k)?2:1)","'ohext','legraise','pallof','cablefly','sapulldown','dbpress'].includes(k)?2:1)")
rep("  const mat=(g,x0,x1,z0,z1)=>{",
"""  // eight more: two bars, a bench across behind the back foot, a kettlebell, two high pulleys, a pulley far enough in front for straight arms, a short bar over a flat bench
  G.frontsquat=barbell();G.deadlift=barbell();
  for(const k of['splitsquat','dbpress']){const g=G[k]=new T.Group();G[k+'D']=[dumb(),dumb()];g.add(...G[k+'D'])}
  {const q=new T.Group();q.rotation.y=Math.PI/2;q.position.z=-.885;G.splitsquat.add(q);flat(q,-.55,.55)}
  {const g=G.kbswing=new T.Group(),b=G.kbB=new T.Group();g.add(b);rod([-.082,0,0],[.082,0,0],.0155,dark,b,20);for(const s of[-1,1]){rod([s*.082,0,0],[s*.060,-.085,0],.0155,dark,b,18);mesh(new T.SphereGeometry(.0155,16,12),dark,b,s*.082,0,0)}mesh(new T.SphereGeometry(.098,36,24),dark,b,0,-.172,0);rod([0,-.262,0],[0,-.270,0],.055,dark,b,28)}
  {const g=G.cablefly=new T.Group(),Z=-.16;G.cfS=[];G.cfC=[];G.cfR=[];G.cfH=[];for(const s of[1,-1]){const q=new T.Group();q.rotation.y=s*Math.PI/2;q.position.z=Z;g.add(q);G.cfS.push(tower(q,1.20,2.16));bar([0,2.16,1.20],[0,2.16,.98],.06,.07,frameM,q);wheel(q,2.085,1.03);wheel(q,2.085,1.20);for(const t of[-1,1])bar([t*.32,.03,.94],[t*.32,.03,1.44],.06,.055,frameM,q);
      G.cfC.push([cable(g),cable(g),cable(g)]);G.cfR.push([cable(g),cable(g)]);const h=new T.Group();rod([-.062,0,0],[.062,0,0],.0148,rub,h,20);g.add(h);G.cfH.push(h)}}
  {const g=G.sapulldown=new T.Group(),z=1.10,h=2.16;G.saS=tower(g,z,h);bar([0,h,z],[0,h,.76],.06,.07,frameM,g);wheel(g,h-.075,.82);wheel(g,h-.075,z);G.saC=[cable(g),cable(g),cable(g)];for(const s of[-1,1])bar([s*.32,.03,.80],[s*.32,.03,1.30],.06,.055,frameM,g);
    const b=G.saB=new T.Group();g.add(b);rod([-.30,0,0],[.30,0,0],.013,steel,b,20);for(const s of[-1,1])rod([s*.12,0,0],[s*.295,0,0],.0148,rub,b,20);rod([0,0,0],[0,.07,0],.010,steel,b)}
  {const g=G.skull=new T.Group(),b=G.skB=new T.Group();flat(g,-.80,.28);g.add(b);rod([-.60,0,0],[.60,0,0],.013,steel,b,22);for(const s of[-1,1]){rod([s*.40,0,0],[s*.415,0,0],.030,steel,b,24);rod([s*.415,0,0],[s*.445,0,0],.105,dark,b,36);rod([s*.445,0,0],[s*.470,0,0],.085,dark,b,36);rod([s*.470,0,0],[s*.495,0,0],.026,steel,b,24)}}
  const mat=(g,x0,x1,z0,z1)=>{""")
rep("  rdl:(g,at,e,v)=>{const b=at(e.bar);g.position.set(0,b[0]-(1-v)*.10,b[1])},",
"""  rdl:(g,at,e,v)=>{const b=at(e.bar);g.position.set(0,b[0]-(1-v)*.10,b[1])},deadlift:(g,at,e)=>{const b=at(e.bar);g.position.set(0,b[0],b[1])},frontsquat:(g,at,e,v)=>{const b=at(e.bar);g.position.set(0,b[0]+(1-v)*.10,b[1])},
  skull:(g,at,e)=>{const b=at(e.bar);EQ.G.skB.position.set(0,b[0],b[1])},
  // the bell hangs on from the arms: its handle between the two fists, its weight out along the line from the shoulders
  kbswing:()=>{const H=[0,1].map(i=>new T.Vector3(i?-.26:.26,.812,.0805).applyMatrix4(U.uB.value[B['hand'+'LR'[i]]])),S=[0,1].map(i=>PJ[B['hum'+'LR'[i]]].clone().applyMatrix4(U.uB.value[B['hum'+'LR'[i]]])),c=H[0].add(H[1]).multiplyScalar(.5),d=c.clone().sub(S[0].add(S[1]).multiplyScalar(.5)).setX(0).normalize(),o=EQ.G.kbB;o.position.copy(c);o.position.y-=lift;o.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),d)},
  cablefly:()=>{const G=EQ.G;for(const i of[0,1]){const M=U.uB.value[B['hand'+'LR'[i]]],q=i?-1:1,o=G.cfH[i];o.position.set(q*.26,.812,.0805).applyMatrix4(M);o.position.y-=lift;o.quaternion.setFromRotationMatrix(M);const c=o.position,P=[q*.985,2.085,-.16],u=new T.Vector3(P[0]-c.x,P[1]-c.y,P[2]-c.z),l=u.length(),k=[c.x+u.x/l*.125,c.y+u.y/l*.125,c.z+u.z/l*.125],s=Math.max(0,l-.62);
      [-.062,.062].forEach((x,j)=>{const e=new T.Vector3(q*.26+x,.812,.0805).applyMatrix4(M);e.y-=lift;G.cfR[i][j](e.toArray(),k)});G.cfS[i].position.y=.02+s;G.cfC[i][0](k,P);G.cfC[i][1]([q*1.03,2.13,-.16],[q*1.20,2.13,-.16]);G.cfC[i][2]([q*1.20,2.085,-.16],[q*1.20,.68+s,-.16])}},
  sapulldown:(g,at,e)=>{const b=at(e.bar),G=EQ.G,P=[2.085,.775],u=[P[0]-b[0],P[1]-b[1]],l=Math.hypot(...u),s=Math.max(0,l-.36);G.saB.position.set(0,b[0],b[1]);G.saB.rotation.x=Math.atan2(u[1],u[0]);G.saS.position.y=.02+s;G.saC[0]([0,b[0]+u[0]/l*.07,b[1]+u[1]/l*.07],[0,P[0],P[1]]);G.saC[1]([0,2.13,.82],[0,2.13,1.10]);G.saC[2]([0,2.085,1.10],[0,.68+s,1.10])},""")
open(p,'w').write(s);print('app.js patched',len(s))
