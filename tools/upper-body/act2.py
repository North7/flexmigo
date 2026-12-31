# muscle brightness of the upper-body movements: height from the tier table, timing guessed from the movement
import json,re,numpy as np
s=open('act.py').read();exec(s[:s.index('SH=dict(')]);exec(s[s.index("T3={"):s.index("SAY={")]);G0='沒有直接量測，依它的位置和作用判斷'
KEYS=[g['key'] for g in json.load(open('v11/web/walk.json'))['groups']]
# the same clock as up.py. push = lower first, then press; pull = work first, then return
PUSH=lambda lo:lo+(1-lo)*np.maximum(.45*sm(.05,.3,t),sm(.42,.55,t))*(1-sm(.76,.94,t))
PULL=lambda lo:lo+(1-lo)*sm(.03,.26,t)*(1-.38*sm(.46,.60,t))*(1-sm(.78,.96,t));HOLD=lambda lo:bump(.03,.30,.70,.96,lo);STAY=.9+.1*np.cos(2*np.pi*(t-.45))
EX=dict(bench=('bench_press',PUSH(.25),PUSH(.5)),pushup=('push_up',PUSH(.38),PUSH(.7)),fly=('chest_fly',PUSH(.25),PUSH(.5)),pullup=('pull_up',PULL(.25),PULL(.55)),pulldown=('lat_pulldown',PULL(.22),PULL(.5)),row=('seated_row',PULL(.22),PULL(.6)),
 bentrow=('bent_over_row',PULL(.25),STAY),shrug=('shrug',PULL(.30),STAY),ohp=('overhead_press',PULL(.28),HOLD(.55)),latraise=('lateral_raise',PULL(.15),HOLD(.4)),curl=('biceps_curl',PULL(.14),STAY),pushdown=('triceps_pushdown',PULL(.18),STAY))
WHY={('bench','sa'):'肩胛骨被椅面壓住，它負責穩住肩胛',('bench','bb'):'推起時幫忙穩住手肘和肩膀',('fly','bb'):'手肘維持微彎，靠它撐住',
 ('ohp','sa'):'手往上推時，讓肩胛骨跟著往上轉',('ohp','ra'):'站著推時穩住軀幹',('ohp','obl'):'站著推時穩住軀幹',('ohp','sup'):'幫忙抬手臂，也把上臂骨頭穩在關節裡',
 ('latraise','sa'):'讓肩胛骨跟著往上轉',('latraise','sup'):'幫忙把手臂往外抬',('row','dp'):'把上臂往後帶',('row','ers'):'撐住上身，不被重量往前拉',
 ('bentrow','ld'):'把上臂往後拉。有研究說它在這個動作用得多，但數值只畫在圖上',('bentrow','tzm'):'把肩胛骨往後夾。有研究把它排進前四名，但數值只畫在圖上',('bentrow','dp'):'把上臂往後帶',('bentrow','bb'):'幫忙彎手肘',('bentrow','ers'):'身體前傾時撐住上身。量測顯示比機器划船用得多，但沒有給「佔全力幾 %」',('bentrow','inf'):'穩住肩關節',
 ('shrug','lev'):'它的主要工作就是把肩胛骨往上提，但太深，表面電極量不到',('shrug','rho'):'提肩時穩住肩胛骨',('pushdown','anc'):'在手肘旁邊幫忙伸直手臂',('pushdown','ld'):'把上臂固定在身體旁邊'}
for m in EX:
    if m in('pullup','pulldown','row','bentrow'):WHY.setdefault((m,'bra'),'彎手肘時幫忙，讓二頭肌不用全部自己來');WHY.setdefault((m,'rho'),'把肩胛骨往後夾；它在斜方肌底下，表面電極量不到');WHY.setdefault((m,'tmj'),'和背闊肌一起把上臂往下、往後帶')
    WHY[(m,'fcu')]='握住'+dict(bench='槓鈴',fly='啞鈴',pullup='單槓',pulldown='拉桿',row='把手',bentrow='槓鈴',shrug='啞鈴',ohp='槓鈴',latraise='啞鈴',curl='啞鈴',pushdown='把手',pushup='').get(m,'')
SAY={('shrug','tz'):'超過 100% 不是算錯：基準是撐住不動時的全力，動起來可以更高。其中一份量的是脖子會痛的人。',('row','ld'):'量的是拉住不動 10 秒，來回拉時可能更高。',('row','tzm'):'量的是拉住不動 10 秒，來回拉時可能更高。',('pullup','dp'):'超過 100% 是因為基準是撐住不動時的全力；每個人差很多。',('ohp','tz'):'量的是機器肩推，重量偏輕。',('curl','bra'):'論文量的是肱橈肌，我們把肱肌畫在一起。',('curl','bb'):'一份用槓鈴、一份用啞鈴。'}
XK={'x:infraspinatus':'inf','x:rhomboids':'rho','x:teres major':'tmj','x:levator scapulae':'lev','x:supraspinatus':'sup','x:anconeus':'anc'};PART=dict(upper='tz',middle='tzm',lower='tzl')
if __name__=='__main__':
    for m,(x,mv_,st_) in EX.items():
        A={}
        for k,v in E[x]['muscles'].items():
            k=XK.get(k,k)
            if k=='tz':k=PART.get(v.get('part'),'tzm')
            if k not in KEYS:print('  left out',m,k);continue
            if v['pct'] is None and not v['tier']:continue
            s=st_ if v['tier'] in('stab',None) else mv_;s=np.clip(s,0,None);c=np.round(s/s.max(),3).tolist();T=T3[v['tier']]
            if v['pct'] is not None:
                lo,hi=v['range'];n=v.get('k') or 1;st=f"{n} 份研究" if n>1 else '一份研究';wide='，各研究差很多' if v.get('mixed') else ''
                say=f"{round(v['pct'])}% 是各研究的中位數（{lo}–{hi}%）{wide}。" if n>1 else f"{round(v['pct'])}% 只來自一份研究，當參考。"
                A[k]=dict(c=c,m=v['pct'],est=1,tier=T,why=f"<b>{T} · {st}量過，時機是推估</b><span>{say}{SAY.get((m,k),'')}論文給的多是平均，不是最高點，所以和走路、深蹲比會偏低。</span>")
            else:
                w=WHY.get((m,k),G0);A[k]=dict(c=c,est=1,tier=T,why=f"<b>{T} · 依解剖推論，沒有數字</b><span>{w}。{'' if '數值只' in w or '佔全力幾' in w else '沒找到「佔全力幾 %」的量測，'}所以只用斜線的亮暗表示。</span>")
        json.dump(A,open('v11/mov/%s.act.json'%m,'w'),ensure_ascii=False);print(m,{k:(v.get('m'),v['tier']) for k,v in A.items()})
