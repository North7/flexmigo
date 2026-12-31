import json,sys
R=sys.argv[1];d=json.load(open('tiers.json'));N=json.load(open('names.json'));E=d['exercises'];S=d['sources']
Z=dict(gas='腓腸肌',sol='比目魚肌',ta='脛前肌',fib='腓骨長肌',rf='股直肌',vl='股外側肌',vm='股內側肌',vi='股中間肌',bf='股二頭肌',st='半腱肌',sm='半膜肌',gx='臀大肌',gm='臀中肌',gn='臀小肌',tfl='闊筋膜張肌',add='內收肌群',ilp='髂腰肌',sar='縫匠肌',ers='豎脊肌',dp='三角肌後束',dm='三角肌中束',da='三角肌前束',ld='背闊肌',bb='肱二頭肌',bra='肱肌與肱橈肌',tb='肱三頭肌',fcu='前臂屈肌（握力）',ecu='前臂伸肌',ra='腹直肌',obl='腹斜肌與腹橫肌',tz='斜方肌',pec='胸大肌',sa='前鋸肌')
X={'x:multifidus':'多裂肌','x:lumbar multifidus':'多裂肌','x:gracilis':'股薄肌','x:quadratus lumborum':'腰方肌','x:tibialis posterior':'脛後肌','x:supraspinatus':'棘上肌','x:infraspinatus':'棘下肌','x:rhomboids':'菱形肌','x:teres major':'大圓肌','x:anconeus':'肘肌','x:levator scapulae':'提肩胛肌'}
P=dict(upper='上段',middle='中段',lower='下段');nm=lambda m,v:(Z.get(m) or X[m])+(P.get(v.get('part'),'') if m=='tz' else '')
BODY=[('腿','rf vl vm vi bf st sm add sar ta'),('臀','gx gm gn tfl ilp'),('小腿','gas sol fib'),('胸','pec sa'),('背','ld tz ers'),('肩','da dm dp'),('手臂','bb bra tb fcu ecu'),('核心','ra obl')]
used={}
import re
def clean(t):
    for a,b in(('S9 的股直肌','有一篇的股直肌'),('（B4）',''),('但 C8 只有','但有一篇只有'),('C8 顯示','其中一份顯示'),('：C37 臥推胸肌高 16%，C13 則沒有差異','：一篇臥推胸肌高 16%，另一篇沒有差異'),('除 C7（33%）外','除一篇（33%）外'),('在 C20 差距','在 ACE 報告裡差距'),('（C38）',''),('，要不要算主力請先統一規則',''),('脛骨前肌','脛前肌')):t=t.replace(a,b)
    assert not re.search(r'(?<![A-Za-z])[SABCDE]\d{1,2}(?!\d)',t),t;return t
def ref(k):used.setdefault(k,len(used)+1);return used[k]
def cell(e,t):
    o=[]
    for m,v in sorted(e['muscles'].items(),key=lambda q:-(q[1]['pct'] or q[1].get('like') or 0)):
        if v['tier']!=t:continue
        s=nm(m,v)+(f" {v['pct']:.0f}%" if v['pct'] is not None else '')+f"（{v['ev']}{'，不一致' if v.get('mixed') else ''}）"+(f"[{','.join(str(x) for x in sorted({ref(q.split('/')[0]) for q in v['src']}))}]" if v['src'] else '');o.append(s)
    return '、'.join(o) or '—'
G={}
for k,e in E.items():G.setdefault(N[k][2],[]).append(k)
L=[];w=L.append;W=0
order=['腿','臀','小腿','胸','背','肩','手臂','核心']
body=[]
for g in order:
    body.append(f'\n## {g}\n\n| 動作 | 器材 | 主力 | 輔助 | 穩定 |\n|---|---|---|---|---|')
    for k in G[g]:body.append(f"| {N[k][0]} | {N[k][1]} | {cell(E[k],'main')} | {cell(E[k],'assist')} | {cell(E[k],'stab')} |")
    n=[f"- **{N[k][0]}**：{clean(E[k]['notes'])}" for k in G[g] if E[k]['notes'] and not(k=='lunge_db')];body.append('\n'+'\n'.join(n) if n else '')
mu=[(e,m,v) for e in E.values() for m,v in e['muscles'].items() if v['tier']];c={x:sum(v['ev']==x for _,_,v in mu) for x in 'ABC'};mix=sum(bool(v.get('mixed')) for _,_,v in mu)
C=[N[k][0] for k,e in E.items() if not any(v['ev']!='C' and v['tier']=='main' for v in e['muscles'].values())]
w('# 動作肌肉分級表\n\n2026-12-30 整理。分級方法寫在 [動作肌肉分級規則](動作肌肉分級規則.md)。')
w(f"\n**{len({k for k in E if k!='lunge_db'})} 個動作，{len(mu)} 筆「動作 × 肌肉」分級。** 其中 {c['A']} 筆有兩份以上研究直接量過（A），{c['B']} 筆有一份（B），{c['C']} 筆是推論（C）。{mix} 筆的研究結果分到不同級，標「不一致」。")
w(f"\n主力肌肉還沒有直接實測的動作（{len(C)} 個）：{'、'.join(C)}。這些只能說「依解剖推論」，不能顯示百分比。")
w('\n## 怎麼讀\n\n- 百分比是各研究平均值的中位數（佔那塊肌肉全力收縮的 %），**只用來分級，不能跨動作比大小**：每份研究的重量、姿勢和受試者都不同。\n- A、B、C 是依據等級：A 有兩份以上研究直接量過，B 有一份，C 是推論。C 不寫百分比。方括號是來源編號，列在最後。\n- 弓箭步分成徒手和負重兩列，因為出力差很多，不能混在一起平均。')
L+=body
w('\n## 從肌肉找動作\n\n只列主力。')
for g,ms in BODY:
    w(f'\n**{g}**\n\n| 肌肉 | 以它為主力的動作 |\n|---|---|')
    for m in ms.split():
        a=sorted([(v['ev'],-(v['pct'] or 0),N[k][0]) for k,e in E.items() for q,v in e['muscles'].items() if q==m and v['tier']=='main'])
        w(f"| {Z[m]} | {'、'.join(f'{x[2]}（{x[0]}）' for x in a) or '目前沒有'} |")
w('\n## 核對\n\n- 查到的數字共 666 筆。其中 637 筆用程式在論文原文裡找到同樣的數字（這只確認數字存在，不保證每一筆的列和欄都對）；美國運動委員會（ACE）肩部報告的 15 筆是對著它的表格圖片看的。\n- 沒有核對到的 14 筆：登階的 3 筆只來自搜尋摘要，側躺髖外展的 1 筆只看到論文摘要，ACE 胸部和三頭報告的 10 筆是相對值，沒有用來算百分比。\n- 弓箭步、羅馬尼亞硬舉、腿推的數字另外逐筆看過上下文，沒有發現抄錯列或欄。\n- 很多數字引自回顧論文的整理表，沒有逐篇回到最原始的研究。')
w('\n## 來源\n')
for k,i in sorted(used.items(),key=lambda q:q[1]):
    s=S[k];w(f"{i}. {s['cite'].rstrip('.')}. {s.get('url') or ('https://doi.org/'+s['doi'] if s.get('doi') else '')}")
open(R+'/動作肌肉分級表.md','w').write('\n'.join(L)+'\n')
for k,e in E.items():e.update(zh=N[k][0],equip=N[k][1],area=N[k][2])
json.dump(dict(exercises=E,muscles=Z|X,sources={k:S[k] for k in used}),open(R+'/動作肌肉分級表.json','w'),ensure_ascii=False,indent=1)
print(len(used),'sources used',c,mix,C)
