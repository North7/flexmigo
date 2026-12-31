# the six yoga poses into walker/app.js and ui.js (2026-12-31). python v26/app26.py <walker>; run once only (after act26.py has written v26/ix.json)
import sys,json
D=sys.argv[1];p=D+'/app.js';s=open(p).read();assert "id:'chair'" not in s
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
# left and right may differ muscle by muscle: each muscle's entry can carry l and r (share of its size on that side); solo stays the fallback for the right side
rep("const f=m=>{const v=lvl(dat(g,m),m.t+(m.two?s*.5:0));return m.solo&&s&&v>0?(v>1.5?2+(v-2)*m.solo:v*m.solo):v};",
    "const f=m=>{const d=dat(g,m),v=lvl(d,m.t+(m.two?s*.5:0)),q=(d&&(s?d.r:d.l))??(m.solo&&s?m.solo:1);return q!==1&&v>0?(v>1.5?2+(v-2)*q:v*q):v};")
rep("{id:'bbcurl',file:1,arm:1,zh:'槓鈴彎舉',T:3.6,grip:1,w:1.75,z:.05,y:.90,az:.60,k:1.02}];",
"""{id:'bbcurl',file:1,arm:1,zh:'槓鈴彎舉',T:3.6,grip:1,w:1.75,z:.05,y:.90,az:.60,k:1.02},
 // yoga: held poses (stand or lie, into the pose, hold, back). Left is the standing leg of the tree and the front leg of the warriors; each muscle's own l and r say how the two sides differ
 {id:'chair',file:1,arm:1,zh:'幻椅式',T:8,grip:-1,w:1.75,z:.10,y:1.04,az:1.15,el:.08,k:1.27},
 {id:'tree',file:1,arm:1,zh:'樹式',T:8,grip:-1,solo:.4,side:'左腳站立、右腳抬起',w:1.6,z:.02,y:.86,az:.42,el:.06,k:1.0},
 {id:'warrior2',file:1,arm:1,zh:'戰士二式',T:8,grip:-1,solo:.6,side:'左腳在前、右腳在後',w:2.3,z:0,y:.78,az:.32,el:.08,k:.94},
 {id:'warrior1',file:1,arm:1,zh:'戰士一式',T:8,grip:-1,solo:.7,side:'左腳在前、右腳在後',w:2.0,z:-.05,y:1.05,az:1.2,el:.06,k:1.30},
 {id:'downdog',file:1,arm:1,zh:'下犬式',T:8,grip:-1,w:2.3,z:.62,y:.46,az:1.25,el:.14,k:.66},
 {id:'cobra',file:1,arm:1,zh:'眼鏡蛇式',T:7,grip:-1,w:2.2,z:-.14,y:.26,az:1.15,el:.20,k:.56}];""")
Y="'chair','tree','warrior2','warrior1','downdog','cobra'"
rep("uprow:'槓鈴',bbcurl:'槓鈴'};","uprow:'槓鈴',bbcurl:'槓鈴',chair:'徒手',tree:'徒手',warrior2:'徒手',warrior1:'徒手',downdog:'徒手',cobra:'徒手'};")
rep("'backext','pallof','climber']]],partOf=","'backext','pallof','climber']],['瑜伽',[%s]]],partOf="%Y)
rep('["核心",[["腹部正面","ra"],["腹部側面","obl"]]]];','["核心",[["腹部正面","ra"],["腹部側面","obl"]]],["瑜伽",[]]];')
rep("uprow:'肩側面、上斜方',bbcurl:'上臂前側'};","uprow:'肩側面、上斜方',bbcurl:'上臂前側',chair:'大腿前側、下背',tree:'臀側面、小腿',warrior2:'大腿前側、肩',warrior1:'大腿前側、臀',downdog:'肩、上臂後側',cobra:'下背'};")
rep("bbcurl:[[.05,'手伸直，手心朝前握槓'],[.42,'上臂貼著身體，只彎手肘'],[.50,'彎到最多，二頭最用力'],[.93,'慢慢放下'],[1.01,'手伸直，準備再彎']],",
"""bbcurl:[[.05,'手伸直，手心朝前握槓'],[.42,'上臂貼著身體，只彎手肘'],[.50,'彎到最多，二頭最用力'],[.93,'慢慢放下'],[1.01,'手伸直，準備再彎']],
chair:[[.05,'站直，兩腳與髖同寬'],[.30,'膝蓋彎、屁股往後坐，手臂往上伸'],[.70,'停住：重心在腳跟，胸口打開，正常呼吸'],[.95,'腳踩地站起來，手放下'],[1.01,'站直，準備再來']],
tree:[[.05,'站直，重心慢慢移到左腳'],[.30,'右腳掌踩上左大腿內側，膝蓋朝外，雙手合掌'],[.70,'停住：站立腳踩穩，骨盆擺正，正常呼吸'],[.95,'右腳慢慢放回地面'],[1.01,'站直，準備再來']],
warrior2:[[.05,'兩腳站開，手放在身體兩側'],[.30,'左腳尖轉向外、左膝彎到腳踝正上方，手臂往兩邊伸平'],[.70,'停住：上身立在骨盆正上方，眼睛看左手，正常呼吸'],[.95,'左腿伸直，手放下'],[1.01,'站好，準備再來']],
warrior1:[[.05,'前後站開，左腳在前'],[.30,'左膝彎到腳踝正上方，後腿伸直，手臂往上伸'],[.70,'停住：骨盆朝正前方，後腳跟踩地，正常呼吸'],[.95,'左腿伸直，手放下'],[1.01,'站好，準備再來']],
downdog:[[.05,'從棒式開始，手和腳的位置不動'],[.30,'手推地，臀部往上、往後抬'],[.70,'停住：手臂和背成一直線，腳跟往地面踩，正常呼吸'],[.95,'臀部放低，回到棒式'],[1.01,'棒式，準備再來']],
cobra:[[.05,'趴著，手掌放在胸口兩側，手肘貼近身體'],[.30,'用背的力氣把胸口抬起來，手只是輕輕扶著'],[.70,'停住：骨盆和腿貼地，肩膀放鬆往後，正常呼吸'],[.95,'胸口慢慢放回地面'],[1.01,'趴平，準備再來']],""")
rep('bbcurl:["手伸直","彎到最多","手伸直"]};','bbcurl:["手伸直","彎到最多","手伸直"],chair:["站直","停住","站直"],tree:["站直","單腳站","站直"],warrior2:["站好","停住","站好"],warrior1:["站好","停住","站好"],downdog:["棒式","停住","棒式"],cobra:["趴平","抬起胸口","趴平"]};')
rep("'uprow','bbcurl'];for(const k of KEYS)","'uprow','bbcurl',%s];for(const k of KEYS)"%Y)
# a yoga mat under each pose (61 cm wide, 183 long; turned sideways for the second warrior, whose feet stand 1.19 m apart on a line across)
rep("['abwheel',-.33,.33,-.66,.36],['bridge',-.33,.33,-1.46,.32]])mat(","['abwheel',-.33,.33,-.66,.36],['bridge',-.33,.33,-1.46,.32],['chair',-.305,.305,-.86,.97],['tree',-.305,.305,-.86,.97],['warrior2',-.915,.915,-.265,.345],['warrior1',-.305,.305,-.98,.85],['downdog',-.305,.305,-.30,1.53],['cobra',-.305,.305,-1.10,.73]])mat(")
rep("uprow:'dm',bbcurl:'bb'}[m.id]","uprow:'dm',bbcurl:'bb',chair:'vl',tree:'gm',warrior2:'vl',warrior1:'vl',downdog:'da',cobra:'ers'}[m.id]")
# women: hands on the floor in the dog and the cobra come down to it like the plates of the deadlift (FEM.floor)
rep("floor:new Set(['deadlift','sumo'])","floor:new Set(['deadlift','sumo','downdog','cobra'])")
rep("upper=m=>partOf(m.id)>0;","upper=m=>{const p=partOf(m.id);return p>0&&p<6||m.id==='downdog'||m.id==='cobra'};")
i=s.index('const IX={');j=s.index('};\n',i);ix=json.dumps(json.load(open('v26/ix.json')),separators=(',',':'));s=s[:j]+','+ix[1:-1]+s[j:]
open(p,'w').write(s);print('app.js patched',len(s))
p=D+'/ui.js';s=open(p).read()
rep("if(r.k==='pct'){let v=a*d.m;if(m.solo&&s)v*=m.solo;return","if(r.k==='pct'){let v=a*d.m;v*=(s?d.r:d.l)??(m.solo&&s?m.solo:1);return")
rep("$('lbg').hidden=all;","$('lbg').hidden=all||!gs.length;")
# the part's own figure: sitting cross-legged, hands on the knees
rep("""S('',FIG+'<path class="f" d="M8.7 11.4h6.6l-.6 3.4H9.3z"/>')];""","""S('',FIG+'<path class="f" d="M8.7 11.4h6.6l-.6 3.4H9.3z"/>'),S('M12 8.4v6.2M12 9.8l-4.4 5.6M12 9.8l4.4 5.6M4.8 19.6c1.8-3.3 4.9-5 7.2-5s5.4 1.7 7.2 5M6.6 19.6h10.8','<circle cx="12" cy="5.2" r="2"/>')];""")
open(p,'w').write(s);print('ui.js patched',len(s))
