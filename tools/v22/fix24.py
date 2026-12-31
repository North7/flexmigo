# 2026-12-30, first principle: what lights up has to make sense. The muscles a movement is for are its movers and must be lit, whatever study the number comes from; a usable number from a neighbouring study is used and labelled.
# 1. movers that the table had demoted because one study's average came out low are movers again (the number stays, the text says why)
# 2. the triceps numbers of the overhead extension and the pushdown come back, labelled as taken from neighbouring movements
# the brightness rules themselves (movers at least mid-scale, computed bystanders never above them) live in app.js: bri()
# python3 fix24.py <walker>
import sys,json,re
W=sys.argv[1];p=W+'/app.js';s=open(p).read();i=s.index('const IX=');j=s.index('};',i)+1;IX=json.loads(s[i+9:j])
UP=[('rdl','gx'),('lunge','gx'),('sumo','gx')]
for m,k in UP:
    d=json.load(open(W+'/%s.json'%m));e=d['act'][k];assert e['tier']=='輔助',(m,k,e['tier'])
    e['tier']='主力';e['why']=e['why'].replace('<b>輔助','<b>主力',1).replace('</span>','這個動作就是要練它，所以列主力；數字偏低是因為論文給的是整段平均。</span>',1)
    json.dump(d,open(W+'/%s.json'%m,'w'),ensure_ascii=False,separators=(',',':'));IX[m][k][0]=1
BACK={('ohext','tb'):(75.4,'75% 是相近動作的數字：一份量的是躺著做的版本（Soncin 2014，83%），一份是四個三頭動作合在一起（Goto 2022，68%）。過頭版本身沒有人用可比的方式量過，所以當參考'),
      ('pushdown','tb'):(67.5,'68% 是四個三頭動作（含下壓）合在一起量的（Goto 2022，24 人），拆不出下壓自己的數字，所以當參考')}
for (m,k),(v,w) in BACK.items():
    d=json.load(open(W+'/%s.json'%m));e=d['act'][k];d['act'][k]=dict(c=e['c'],m=v,est=1,near=1,tier='主力',why=f"<b>主力 · 數字來自相近的動作，時機是推估</b><span>{w}。</span>")
    json.dump(d,open(W+'/%s.json'%m,'w'),ensure_ascii=False,separators=(',',':'));IX[m][k]=[1,round(v)]
s=s[:i+9]+json.dumps(IX,ensure_ascii=False,separators=(',',':'))+s[j:]
a="const lvl=(d,p)=>{const k=amp(d);return!k||d.na?-1:k==='pct'?at(d.c,p)*d.m/100:";assert s.count(a)==1
s=s.replace(a,"""// how bright a muscle is drawn. First rule: what lights up has to make sense. The movers of a movement are lit at least mid-scale whatever the number says (a study with a light load, an average over the whole repetition);
// a muscle whose size is only computed or inferred never outshines them (helpers up to 35, the rest up to 25). Measured helpers and holders keep their own number. The list beside the body always shows the real number or level.
const bri=d=>d.tier==='主力'?Math.max(d.m,45):d.calc?Math.min(d.m,d.tier==='輔助'?35:25):d.m;
const lvl=(d,p)=>{const k=amp(d);return!k||d.na?-1:k==='pct'?at(d.c,p)*bri(d)/100:""")
open(p,'w').write(s);print('movers again',UP,'numbers back',list(BACK))
