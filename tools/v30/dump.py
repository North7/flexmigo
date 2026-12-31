# every movement measured at six moments, for checking against the teaching points -> research/動作量測表.md      python v30/dump.py <walker> <out file>
import sys,re,json;sys.path[:0]=['v30'];sys.argv=[sys.argv[0],sys.argv[1],'x']+sys.argv[2:]
import form
D=sys.argv[1].rstrip('/')+'/';out=sys.argv[3];app=open(D+'app.js').read();PH=[0,.125,.25,.375,.5,.75]
ids=re.findall(r"\{id:'(\w+)'",app);zh=dict(re.findall(r"\{id:'(\w+)'[^}]*?zh:'([^']+)'",app));o=['# 動作量測表（自動產生，v30/dump.py）','',
 '每個動作在一個循環的六個時刻（0、0.125、0.25、0.375、0.5、0.75；多數動作 0 是起始姿勢、0.5 是動作頂點或最低點）量到的關節角度和位置。左右相同時只列左邊（L）。',
 '','量法說明：','- knee bend：膝屈曲，0° 是伸直。hip bend：大腿相對骨盆往前抬的角度（站直 0°）。hip out：大腿往外開的角度。thigh from level：大腿和水平面的夾角（90° 是垂直往下，0° 是水平）。',
 '- ankle bend：小腿往腳尖方向前傾的角度（背屈為正），相對站姿。heel up / ball up：腳跟、前腳掌離地高度。foot turn-out：腳尖相對骨盆正前方外開的角度。',
 '- knee ahead of toes / ankle：膝關節在腳尖／腳踝前方多少（沿腳的方向，正值表示超過）。knee in/out of foot line：膝偏到腳的方向線內側多少（正值＝內扣）。',
 '- trunk from upright：骨盆到胸椎連線和鉛直線的夾角（0° 直立，90° 水平）。spine bend：胸廓相對骨盆前彎（正）或後仰（負）。spine twist：胸廓相對骨盆扭轉。',
 '- arm lift：上臂相對軀幹垂下方向抬起的角度（0° 垂在身側，90° 平舉，180° 過頭）。arm plane：上臂抬起的方向（90° 正前，0° 正側，負值在背後）。elbow bend：肘屈曲（0° 伸直）。elbow from side：上臂在水平面上和身體側向的夾角。',
 '- wrist bend：前臂和手指方向的夾角（含手自然的彎度，約 0–20° 算中立）。palm faces：掌心朝向（相對骨盆：ahead 前、back 後、in 內、out 外、up、down）。forearm from upright：前臂和鉛直線的夾角。',
 '- feet apart (x hip width)：兩踝水平距離 ÷ 髖關節中心間距（0.16 m）。feet apart (x leg length)：÷ 腿長（0.82 m）。hands apart (x shoulder width)：兩腕距離 ÷ 肩關節中心間距（%.2f m；肩峰寬大約再多 5 cm）。'%float(__import__('numpy').linalg.norm(form.C[form.I('humL')]-form.C[form.I('humR')])),
 '- bar …：槓（或握把中心）的高度、相對足中／肩／膝／髖的前後和上下位置。hip joint above knee joint：髖關節比膝關節高多少（負值＝髖低於膝）。','- 人物身高 1.75 m。所有長度單位 mm。','']
for m in ids:
    try:S=form.sheet(m,PH)
    except Exception as e:o.append('## %s — %s\n讀不到：%s\n'%(m,zh.get(m,''),e));continue
    say=re.search(m+r":(\[\[\.0\d*,'.*?\]\])",app);cue=re.findall(r"\[([\d.]+),'([^']*)'\]",say.group(1)) if say else []
    o.append('## %s — %s'%(m,zh.get(m,'')));o.append('頁面上的步驟提示：'+'；'.join('%s 前「%s」'%(a,b) for a,b in cue));o.append('');o.append('| 量測 | '+' | '.join('t=%.3g'%t for t in PH)+' |');o.append('|---|'+'---|'*len(PH))
    def fmt(k,x):
        if isinstance(x,str):return x
        if x!=x:return '–'
        return '%.0f'%(x*1e3) if any(w in k for w in(' up ','height','ahead','in/out','under','floor at','above')) else '%.2f'%x if '(x ' in k else '%.0f°'%x
    for k in S[0]:
        if k in('t','floor at'):continue
        if k.endswith(' R'):
            kl=k[:-1]+'L';same=all((isinstance(s[k],str) and s[k]==s[kl]) or (not isinstance(s[k],str) and (abs(s[k]-s[kl])<(.004 if any(w in k for w in(' up ','height','ahead','in/out')) else 3) or (s[k]!=s[k] and s[kl]!=s[kl]))) for s in S)
            if same:continue
        o.append('| %s | '%k+' | '.join(fmt(k,s[k]) for s in S)+' |')
    o.append('')
open(out,'w').write('\n'.join(o));print(len(ids),'movements,',len(o),'lines')
