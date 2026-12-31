# the three forearm movements into walker/app.js (everything except the muscle table IX, which act20.py writes). python3 app20.py <walker folder>; safe to run once only
import sys
p=sys.argv[1]+'/app.js';s=open(p).read();assert 'wristcurl' not in s
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));s=s.replace(a,b)
rep("{id:'climber',file:1,arm:1,zh:'登山者',T:2.8,two:1,grip:-1,w:2.0,z:.68,y:.32,az:1.15,el:.20,k:.60}];",
"""{id:'climber',file:1,arm:1,zh:'登山者',T:2.8,two:1,grip:-1,w:2.0,z:.68,y:.32,az:1.15,el:.20,k:.60},
 // forearms: sitting on the end of a bench, forearms on the thighs, only the wrist or the forearm moves
 {id:'wristcurl',file:1,arm:1,zh:'腕彎舉',T:3.4,grip:1,w:1.75,z:-.10,y:.56,az:.82,el:.24,k:.72},
 {id:'revwrist',file:1,arm:1,zh:'反握腕彎舉',T:3.4,grip:1,w:1.75,z:-.10,y:.56,az:.82,el:.24,k:.72},
 {id:'forearmrot',file:1,arm:1,zh:'前臂旋轉',T:4.4,grip:1,w:1.75,z:-.10,y:.56,az:.82,el:.24,k:.72}];""")
rep("climber:'徒手'};","climber:'徒手',wristcurl:'啞鈴',revwrist:'啞鈴',forearmrot:'啞鈴'};")
rep("['手臂',['curl','hammer','pushdown','ohext']]","['手臂',['curl','hammer','pushdown','ohext','wristcurl','revwrist','forearmrot']]")
rep("climber:'髖前側、腹部'};","climber:'髖前側、腹部',wristcurl:'前臂內側',revwrist:'前臂外側',forearmrot:'前臂、上臂前側'};")
rep("climber:[[.02,'手撐直，身體成一直線'],[.2,'左膝往胸口拉'],[.49,'左腳踩回去'],[.52,'手撐直，身體成一直線'],[.7,'右膝往胸口拉'],[1.01,'右腳踩回去']],",
"""climber:[[.02,'手撐直，身體成一直線'],[.2,'左膝往胸口拉'],[.49,'左腳踩回去'],[.52,'手撐直，身體成一直線'],[.7,'右膝往胸口拉'],[1.01,'右腳踩回去']],
wristcurl:[[.06,'前臂貼著大腿，手腕往下放'],[.40,'只動手腕，把啞鈴往上捲'],[.52,'捲到最高，前臂內側最用力'],[.92,'慢慢放下，前臂不離開大腿'],[1.01,'手腕放到底，準備再捲']],
revwrist:[[.06,'手心朝下，手腕往下垂'],[.40,'只動手腕，把手背往上抬'],[.52,'抬到最高，前臂外側最用力'],[.92,'慢慢放下，前臂不離開大腿'],[1.01,'手腕垂下，準備再抬']],
forearmrot:[[.05,'拇指朝上，前臂貼著大腿'],[.20,'慢慢把手心轉向上'],[.30,'手心朝上，轉到底'],[.50,'轉回拇指朝上'],[.70,'繼續把手心轉向下'],[.80,'手心朝下，轉到底'],[1.01,'轉回拇指朝上']],""")
rep('climber:["撐直","換另一腳","撐直"]};','climber:["撐直","換另一腳","撐直"],wristcurl:["手腕放低","捲到最高","手腕放低"],revwrist:["手腕垂下","抬到最高","手腕垂下"],forearmrot:["拇指朝上","轉向另一邊","拇指朝上"]};')
rep("'pallof','climber'];for(const k of KEYS)","'pallof','climber','wristcurl','revwrist','forearmrot'];for(const k of KEYS)")
rep("'ohext','hammer','dbrow'].map","'ohext','hammer','dbrow','wristcurl','revwrist','forearmrot'].map")
rep("backext:'ers'}[m.id]","backext:'ers',wristcurl:'fcu',revwrist:'ecu',forearmrot:'bra'}[m.id]")
rep("for(const k of['dbbench','frontraise','revfly','ohext','hammer']){const g=G[k]=new T.Group();G[k+'D']=[dumb(),dumb()];g.add(...G[k+'D'])}",
"""for(const k of['dbbench','frontraise','revfly','ohext','hammer']){const g=G[k]=new T.Group();G[k+'D']=[dumb(),dumb()];g.add(...G[k+'D'])}
  // forearm work: the end of a flat bench to sit on. For turning the forearm the weight sits on the thumb side only, or there would be nothing to turn against
  const half=s=>{const g=new T.Group();rod([-.075,0,0],[.075,0,0],.0145,steel,g,20);rod([s*.066,0,0],[s*.074,0,0],.030,dark,g,28);const h=mesh(new T.CylinderGeometry(.046,.046,.066,6),rub,g,s*.107,0,0);h.rotation.z=Math.PI/2;rod([s*.140,0,0],[s*.143,0,0],.027,dark,g,28);return g};
  for(const k of['wristcurl','revwrist','forearmrot']){const g=G[k]=new T.Group();G[k+'D']=k==='forearmrot'?[half(1),half(-1)]:[dumb(),dumb()];g.add(...G[k+'D']);flat(g,-.98,.17)}""")
open(p,'w').write(s);print('app.js patched',len(s))
