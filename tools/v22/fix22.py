# 2026-12-30 check of older numbers: the triceps figures shown for the overhead extension (Soncin 2014: it measured the LYING extension; Goto 2022: four exercises summed) and for the pushdown (Goto 2022 only) were not measured on those movements.
# They lose the number, keep the tier and get the computed level like every other unmeasured muscle.  python v22/fix22.py <walker>
import sys,json,re
src=open('v21/data21.py').read();src=src[:src.index('for m in DO:')]
i=src.index("DO=dict(");j=src.index("\n",i);src=src[:i]+"DO=dict(ohext='兩手各拿 8 公斤過頭伸展',pushdown='下壓 24 公斤')"+src[j:]
src=re.sub(r"STAND='[^']*'","STAND='ohext pushdown'",src);exec(src)
N_='沒找到「佔全力幾 %」的量測，所以只用斜線的亮暗表示。'
FIX={('ohext','tb'):'把手肘伸直的就是三頭肌。過頭版本身沒有人用可比的方式量過：先前引用的數字，一份量的是躺著做的版本（Soncin 2014），一份是四個三頭動作合在一起（Goto 2022）',
     ('ohext','da'):'把上臂固定在頭旁邊。先前引用的 44% 量的是躺著做的版本（Soncin 2014），不是舉過頭',
     ('pushdown','tb'):'把手肘伸直的就是三頭肌。先前引用的 68% 是四個三頭動作合在一起量的（Goto 2022），拆不出下壓自己的數字'}
ix={}
for (m,k),w in FIX.items():
    d=json.load(open(D+m+'.json'));A=d['act'];o=A[k];T=o['tier'];old=dict(c=o['c'],est=1,tier=T,why=f"<b>{T} · 沒有直接量測</b><span>{w}。{N_}</span>");e=entry(m,k,old);A[k]=e;print(m,k,{a:b for a,b in e.items() if a!='c'})
    json.dump(d,open(D+m+'.json','w'),ensure_ascii=False,separators=(',',':'))
p=D+'app.js';s=open(p).read()
for a,b in(('"ohext":{"tb":[1,75],"pec":[3,0],"da":[3,44]','"ohext":{"tb":[1,0],"pec":[3,0],"da":[3,0]'),('"pushdown":{"tb":[1,68]','"pushdown":{"tb":[1,0]')):
    assert s.count(a)==1,a;s=s.replace(a,b)
open(p,'w').write(s);print(dict(CNT))
