# muscle brightness of the three new movements: height from the tier table, timing guessed from the movement
import json,numpy as np
E=json.load(open('../tiers/tiers.json'))['exercises'];t=np.arange(60)/60;sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
bump=lambda a,b,c,d,lo,hi=1:lo+(hi-lo)*sm(a,b,t)*(1-sm(c,d,t))
KEYS=[g['key'] for g in json.load(open('v10/before/walk.json'))['groups']]
def lunge(k):      # left leg in front in the first half, behind in the second
    h={'q':(.09,.22,.30,.42,.12,1,.40),'g':(.12,.25,.33,.43,.10,1,.22),'h':(.10,.24,.33,.44,.15,1,.25),'s':(.08,.20,.34,.45,.30,1,.55)}[k]
    f=bump(*h[:6]);r=h[4]+(h[6]-h[4])*sm(.5+h[0],.5+h[1],t)*(1-sm(.5+h[2],.5+h[3],t));return np.maximum(f,r)
both=lambda f:np.maximum(f,np.roll(f,30))
SH=dict(lunge=dict(vl='q',vm='q',vi='q',rf='q',gx='g',add='g',bf='h',st='h',sm='h',gm='s',sol='s'),
 rdl=dict({k:bump(.04,.46,.60,.92,.30) for k in('bf','st','sm','add')},gx=bump(.10,.52,.68,.94,.18),ers=bump(.02,.40,.62,.94,.40),obl=bump(.02,.40,.62,.94,.55),vl=bump(.04,.40,.60,.92,.5),vm=bump(.04,.40,.60,.92,.5),vi=bump(.04,.40,.60,.92,.5),fcu=.92+.08*np.cos(0*t),tz=.92+0*t,ld=bump(.02,.35,.65,.95,.6)),
 press={**{k:bump(.04,.44,.66,.94,.30) for k in('vl','vm','vi','rf')},**{k:bump(.12,.50,.64,.90,.15) for k in('gx','bf','st','sm','add')},**{k:bump(.30,.56,.80,.98,.35) for k in('sol','gas')}})
q=lambda a,b,c,d,lo:bump(a,b,c,d,lo);flat=lambda x:x+0*t
def many(ks,f):return {k:f for k in ks.split()}
SH.update(bsquat={**many('vl vm vi rf',q(.04,.44,.62,.92,.25)),**many('gx add bf st sm',q(.10,.48,.66,.92,.15)),**many('ers obl ra gm sol',q(.04,.40,.68,.94,.45))},
 legext={**many('rf vl vm vi',q(.03,.38,.55,.96,.22)),**many('add ers obl bf gm ra st sm',q(.03,.34,.56,.96,.5))},
 legcurl={**many('bf gas sar st sm',q(.03,.30,.50,.95,.22)),'gx':q(.03,.30,.50,.95,.5)},
 thrust={**many('gx bf st sm add',q(.02,.38,.55,.95,.25)),**many('vl vm vi rf',q(.02,.24,.60,.97,.45)),**many('ers gm',q(.02,.34,.58,.96,.45))},
 calf=many('gas sol fib tp',q(.02,.34,.49,.92,.38)),
 hipabd=many('gm gx gn tfl sar',q(.03,.34,.50,.95,.22)),hipadd={'add':q(.03,.34,.50,.95,.22),**many('gm ra obl',q(.03,.30,.52,.96,.5))})
T3={'main':'主力','assist':'輔助','stab':'穩定',None:'出力低'}
SAY={('calf','sol'):'論文量的是整組小腿後側，沒有把比目魚肌分開；兩份研究差很多。',('hipadd','add'):'量的是用膝蓋夾球，不是夾腿機。',('hipadd','ra'):'',('hipabd','gn'):'量的是側躺抬腿，不是這台機器。',('hipabd','tfl'):'量的是側躺抬腿，不是這台機器。',('thrust','ers'):'量的是最大重量，平常訓練會較低。',('legcurl','bf'):'取自回顧整理的平均。'}
G0='沒有直接量測，依它的位置和作用判斷'
WHY={('lunge','vi'):'表面電極量不到，跟著旁邊的股外側肌算主力',('lunge','add'):'內收大肌會幫忙把髖伸直',('lunge','sol'):'讓小腿穩穩立在前腳上',('rdl','sm'):'和旁邊的半腱肌做同一件事',('rdl','add'):'內收大肌會幫忙把髖伸直',('rdl','fcu'):'握住槓鈴',('rdl','tz'):'撐住肩胛，不讓重量把肩膀拉下去',('rdl','ld'):'把槓鈴留在腿邊',
 ('press','vi'):'表面電極量不到，跟著旁邊的股外側肌算主力',('press','gx'):'有研究練腿推 12 週，臀大肌的體積增加約 15%',('press','sol'):'腳掌推踏板時會幫忙',
 ('bsquat','vi'):'表面電極量不到，跟著旁邊的股外側肌算主力',('bsquat','sm'):'和旁邊的半腱肌做同一件事',('bsquat','add'):'從低處站起來時，內收大肌會幫忙把髖伸直',('bsquat','sol'):'小腿往前傾時，拉住腳踝',('bsquat','gm'):'讓骨盆和膝蓋不往內倒',
 ('legext','vi'):'表面電極量不到，跟著旁邊的股外側肌算主力',('legext','sm'):'和旁邊的半腱肌一樣，出力很低',
 ('legcurl','st'):'核磁共振研究裡，它是大腿後側用得最多的一塊，但那種量法不能換算成佔全力幾 %',('legcurl','sm'):'核磁共振研究也看到它明顯用力，但那種量法不能換算成佔全力幾 %',('legcurl','gas'):'它跨過膝蓋後面，會幫忙彎膝',('legcurl','sar'):'它跨過膝蓋內側，會幫忙彎膝',
 ('thrust','sm'):'和旁邊的半腱肌做同一件事',('thrust','vi'):'跟著旁邊的股外側肌，撐住膝蓋',('thrust','add'):'內收大肌會幫忙把髖伸直',
 ('calf','fib'):'在外側幫忙踮腳，也穩住腳踝',('calf','tp'):'在內側幫忙踮腳，也穩住腳踝',('hipabd','sar'):'會幫忙把大腿往外打開'}
EX=(('lunge','lunge'),('rdl','romanian_deadlift'),('press','leg_press'),('bsquat','back_squat'),('legext','leg_extension'),('legcurl','leg_curl'),('thrust','hip_thrust'),('calf','standing_calf_raise'),('hipabd','hip_abduction'),('hipadd','hip_adduction'))
for m,x in EX:
    A={}
    for k,v in E[x]['muscles'].items():
        k={'x:tibialis posterior':'tp'}.get(k,k)
        if k not in KEYS or v['pct'] is None and not v['tier']:continue
        s=SH[m].get(k);assert s is not None or m=='lunge',(m,k);s=both(bump(.05,.2,.34,.46,.5)) if s is None and m=='lunge' else lunge(s) if isinstance(s,str) else s
        c=np.round(s/s.max(),3).tolist();T=T3[v['tier']]
        if v['pct'] is not None:
            lo,hi=v['range'];n=v['k'];st=f"{n} 份研究" if n>1 else '一份研究'
            say=f"{round(v['pct'])}% 是各研究的中位數（{lo}–{hi}%）{'，各研究差很多' if v.get('mixed') else ''}。" if n>1 else f"{round(v['pct'])}% 只來自一份研究，當參考。"
            side='這個數字量的是很像的直腿硬舉。' if m=='rdl' and k in('vl','vm') else SAY[(m,k)] if (m,k) in SAY else '後腿沒有人量過，畫得比前腿低是推估。' if m=='lunge' and k in SH['lunge'] else ''
            A[k]=dict(c=c,m=v['pct'],est=1,tier=T,why=f"<b>{T} · {st}量過，時機是推估</b><span>{say}{side}論文給的多是平均，不是最高點，所以和走路、深蹲比會偏低。</span>")
        else:A[k]=dict(c=c,est=1,tier=T,why=f"<b>{T} · 依解剖推論，沒有數字</b><span>{WHY.get((m,k),G0)}。{'' if '佔全力幾' in WHY.get((m,k),G0) else '沒找到「佔全力幾 %」的量測，'}所以只用斜線的亮暗表示。</span>")
    json.dump(A,open('mov/%s.act.json'%m,'w'),ensure_ascii=False);print(m,{k:(v.get('m'),v['tier']) for k,v in A.items()})
