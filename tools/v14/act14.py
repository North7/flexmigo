# muscle brightness of the 23 new movements: height from the tier table, timing guessed from the movement
import json,re,numpy as np
s=open('act.py').read();exec(s[:s.index('SH=dict(')]);G0='沒有直接量測，依它的位置和作用判斷';T3={'main':'主力','assist':'輔助','stab':'穩定',None:'出力低'}
KEYS=[g['key'] for g in json.load(open('v13/before/walk.json'))['groups']]
PUSH=lambda lo:lo+(1-lo)*np.maximum(.45*sm(.05,.3,t),sm(.42,.55,t))*(1-sm(.76,.94,t))
PULL=lambda lo:lo+(1-lo)*sm(.03,.26,t)*(1-.38*sm(.46,.60,t))*(1-sm(.78,.96,t));HOLD=lambda lo:bump(.03,.30,.70,.96,lo);STAY=.9+.1*np.cos(2*np.pi*(t-.45))
KEEP=lambda lo:bump(.03,.20,.82,.97,lo);FAR=lambda lo:bump(.05,.44,.58,.95,lo);SWING=lambda lo:lo+(1-lo)*np.abs(np.sin(2*np.pi*t))**.7
H1=lambda lo:bump(.02,.20,.30,.48,lo);H2=lambda lo:bump(.52,.70,.80,.98,lo);HB=lambda lo:np.maximum(H1(lo),H2(lo))
# movement: table entry, curve of the movers, curve of the holders, own curves by muscle. For moves with two halves the curve is the LEFT side's
EX=dict(incline=('incline_press',PUSH(.25),PUSH(.5)),dbbench=('dumbbell_press',PUSH(.25),PUSH(.5)),dip=('dip',PUSH(.30),PUSH(.6)),chinup=('chin_up',PULL(.25),PULL(.55)),dbrow=('one_arm_dumbbell_row',PULL(.22),STAY),
 invrow=('inverted_row',PULL(.28),PULL(.7)),frontraise=('front_raise',PULL(.15),HOLD(.4)),revfly=('reverse_fly',PULL(.18),STAY),facepull=('face_pull',PULL(.22),STAY),ohext=('overhead_triceps_extension',PULL(.28),HOLD(.6)),hammer=('hammer_curl',PULL(.14),STAY),
 crunch=('crunch',PULL(.12),PULL(.5)),situp=('sit_up',PULL(.12),PULL(.5),dict(ilp=bump(.16,.34,.62,.90,.10),rf=bump(.16,.34,.62,.90,.2),ra=np.maximum(bump(.03,.22,.34,.50,.12),bump(.56,.72,.80,.96,.12)))),
 legraise=('hanging_leg_raise',PULL(.15),HOLD(.6),dict(ra=bump(.10,.40,.60,.92,.15),obl=bump(.10,.40,.60,.92,.2),fcu=STAY)),plank=('front_plank',KEEP(.25),KEEP(.4)),sideplank=('side_plank',KEEP(.2),KEEP(.35)),twist=('russian_twist',SWING(.5),SWING(.75)),
 abwheel=('ab_wheel_rollout',FAR(.28),FAR(.5)),birddog=('bird_dog',HB(.3),HB(.45),dict(gx=H2(.12),gm=H1(.35),da=H1(.35),sa=H2(.4))),deadbug=('dead_bug',HB(.45),HB(.6),dict(ilp=H2(.45),rf=H2(.45),da=H1(.45))),backext=('back_extension',PUSH(.3),PUSH(.5)),
 pallof=('pallof_press',bump(.05,.36,.60,.93,.5),STAY,dict(da=HOLD(.35),tb=HOLD(.35),pec=HOLD(.4),ra=bump(.05,.36,.60,.93,.6))),climber=('mountain_climber',HB(.6),STAY,dict(ilp=H1(.18),rf=H1(.18))))
THING=dict(incline='槓鈴',dbbench='啞鈴',chinup='單槓',dbrow='啞鈴',invrow='槓子',frontraise='啞鈴',facepull='繩索',ohext='啞鈴',hammer='啞鈴',legraise='單槓')
PULLS='chinup dbrow invrow revfly facepull'.split()
WHY={}
for m in EX:
    WHY[(m,'fcu')]='握住'+THING.get(m,'')
    if m in PULLS:WHY[(m,'bra')]='彎手肘時幫忙，讓二頭肌不用全部自己來';WHY[(m,'rho')]='把肩胛骨往後夾；它在斜方肌底下，表面電極量不到';WHY[(m,'tmj')]='和背闊肌一起把上臂往下、往後帶';WHY[(m,'bb')]='幫忙彎手肘';WHY[(m,'dp')]='把上臂往後帶';WHY[(m,'ers')]='撐住上身'
    if m in('incline','dbbench','dip'):WHY[(m,'sa')]='負責穩住肩胛骨'
    if m in('plank','abwheel','birddog','climber'):WHY[(m,'sa')]='把肩胛骨貼住肋骨，不讓它翹起來'
WHY.update({('dbbench','pec'):'推起時的主角。只找到和槓鈴臥推的相對比較',('dbbench','da'):'和胸大肌一起把上臂往前帶',('dbbench','tb'):'把手肘推直。和槓鈴比，它用得比較少',('dbbench','bb'):'兩手各拿一個，要多穩住手肘。和槓鈴比，它用得比較多',('dbbench','dm'):'幫忙穩住肩膀',
 ('dip','tb'):'把手肘推直，把身體撐起來',('dip','pec'):'身體往前傾時，負責把上臂往前帶回來',('dip','tzl'):'把肩胛骨往下壓住，身體才不會往下掉',('dip','ld'):'幫忙把身體往上撐',
 ('dbrow','ld'):'把上臂往後拉。沒有找到讀得到的數值',('dbrow','obl'):'只有一邊拿重量，靠它不讓身體轉過去',('invrow','gx'):'撐住髖部，身體才能成一直線',('invrow','bf'):'撐住髖部，身體才能成一直線',('invrow','st'):'撐住髖部，身體才能成一直線',('invrow','sm'):'撐住髖部，身體才能成一直線',
 ('frontraise','pec'):'上面那一段會幫忙把手往前抬',('frontraise','sa'):'讓肩胛骨跟著往上轉',('frontraise','tz'):'讓肩胛骨跟著往上轉',('frontraise','bb'):'幫忙穩住手肘和肩膀前面',
 ('revfly','dp'):'把手往兩邊打開，它是主角。有研究量過，但數值只畫在圖上',('revfly','tzm'):'把肩胛骨往後夾',('revfly','dm'):'幫忙把手往外抬',('revfly','inf'):'幫忙把手往後帶，也穩住肩關節',
 ('facepull','dp'):'手肘抬高往後拉，它是主角。沒有人直接量過臉拉，這是從相近的划船推的',('facepull','tzm'):'把肩胛骨往後夾。沒有人直接量過臉拉，這是從相近的划船推的',('facepull','inf'):'把前臂往上、往後轉',('ohext','pec'):'幫忙把上臂固定在頭旁邊。論文量的是躺著做的版本，手臂位置差很多，數值不能直接搬過來',('ohext','anc'):'在手肘旁邊幫忙伸直手臂',
 ('situp','ilp'):'後半段靠它把上身拉起來坐直。它在很深的地方，表面電極不容易量',('legraise','ilp'):'把大腿往上抬的主角。它在很深的地方，表面電極不容易量',('legraise','add'):'幫忙把大腿往前抬',('legraise','tfl'):'幫忙把大腿往前抬',
 ('sideplank','gn'):'和臀中肌一起撐住骨盆',('twist','obl'):'轉動上身的主角。沒有找到這個動作的量測',('twist','ra'):'身體往後仰，靠它撐著不倒下去',('twist','ilp'):'幫忙撐住往後仰的上身',('twist','rf'):'幫忙撐住往後仰的上身',('twist','ers'):'一起穩住上身',
 ('abwheel','ld'):'把輪子拉回來時出力。有研究說它在這類器材上用得很多，但只看得到摘要',('birddog','da'):'把手往前抬起來',('deadbug','ra'):'把腰壓在地上，不讓它拱起來。論文只說和腹斜肌差不多，都不超過 41%',('deadbug','obl'):'把腰壓在地上，不讓它拱起來。論文只說和腹直肌差不多，都不超過 41%',('deadbug','ilp'):'把懸空的腿慢慢放下、再收回來',('deadbug','rf'):'把懸空的腿慢慢放下、再收回來',('deadbug','da'):'撐住舉在空中的手',
 ('pallof','obl'):'纜繩想把身體拉過去，靠它不讓身體轉。手推得越遠越難',('pallof','ra'):'一起穩住上身',('pallof','ers'):'一起穩住上身',('pallof','da'):'把手撐在胸前',('pallof','tb'):'把手往前推直',('pallof','pec'):'把手往前推',
 ('climber','ilp'):'把膝蓋往胸口拉',('climber','rf'):'把膝蓋往胸口拉。有研究量過，但公開頁面沒有數字',('climber','ra'):'撐住腰，不讓身體往下掉',('climber','obl'):'撐住腰，不讓身體往下掉',('climber','da'):'手撐著身體',('climber','tb'):'把手肘撐直'})
BACK='量的是躺在地上抬腿，不是吊著；吊著做會更吃力。'
SAY={('incline','pec'):'兩份研究差三倍以上（上胸約 30% 對 122%）。',('ohext','da'):'量的是躺著做的版本，不是舉過頭。',('ohext','tb'):'量的是躺著做的版本，不是舉過頭。',
 ('chinup','ld'):'超過 100% 不是算錯：基準是撐住不動時的全力，動起來可以更高。論文只給三種握法合在一起的範圍，這裡取低的那頭。',('chinup','bb'):'論文只給三種握法合在一起的範圍，這裡取低的那頭。',('chinup','pec'):'論文只給三種握法合在一起的範圍，這裡取低的那頭。',('hammer','bra'):'論文量的是肱橈肌，我們把肱肌畫在一起。用的是中立握的槓，不是啞鈴。',('hammer','bb'):'用的是中立握的槓，不是啞鈴。',
 ('dbrow','tzm'):'這個數字是別篇論文引用的，原文的表格我們沒看到。',('dip','da'):'論文沒寫是哪一種撐體。',('dip','dp'):'論文沒寫是哪一種撐體。',('legraise','ra'):BACK+'到頂時要把骨盆往上捲，才會真的練到它。',('legraise','obl'):BACK,('legraise','rf'):BACK,('legraise','ers'):BACK,
 ('abwheel','ra'):'量的是跪著往前滾和瑞士球，不是健腹輪本身。',('abwheel','obl'):'量的是跪著往前滾和瑞士球，不是健腹輪本身。',('sideplank','gm'):'量的是髖外側比較弱的年輕女性，一般人可能低一點。',('sideplank','obl'):'最用力的其實還有更深的腰方肌（約 88%），這個模型沒有畫它。',('birddog','gx'):'是抬起來那條腿的數字，取自別篇論文的整理。',('birddog','gm'):'取自別篇論文的整理。',('backext','ers'):'椅子的角度不同，從 19% 到 69% 都有。',('plank','sa'):'常被忽略，但它一直在用力。'}
XK={'x:infraspinatus':'inf','x:rhomboids':'rho','x:teres major':'tmj','x:levator scapulae':'lev','x:supraspinatus':'sup','x:anconeus':'anc'};PART=dict(upper='tz',middle='tzm',lower='tzl');TZ=dict(frontraise='tz',dip='tzl')
G_=set()
for m,q in EX.items():
    x,mv_,st_=q[:3];own=q[3] if len(q)>3 else {};A={}
    for k,v in E[x]['muscles'].items():
        k=XK.get(k,k)
        if (m,k)==('ohext','pec'):v=dict(v,pct=None)  # 72% was lying down; the table says it must not be used overhead
        if k=='tz':k=PART.get(v.get('part'),TZ.get(m,'tzm'))
        if k not in KEYS:print('  left out',m,k);continue
        if v['pct'] is None and not v['tier']:continue
        c=own.get(k,st_ if v['tier'] in('stab',None) else mv_);c=np.clip(c,0,None);c=np.round(c/c.max(),3).tolist();T=T3[v['tier']]
        if v['pct'] is not None:
            lo,hi=v['range'];n=v.get('k') or 1;st=f"{n} 份研究" if n>1 else '一份研究';wide='，各研究差很多' if v.get('mixed') else ''
            p=v['pct'];say=f"{int(p+.5)}% 是各研究的中位數（{lo}–{hi}%）{wide}。" if n>1 else f"{int(p+.5)}% 只來自一份研究，當參考。"
            A[k]=dict(c=c,m=p,est=1,tier=T,why=f"<b>{T} · {st}量過，時機是推估</b><span>{say}{SAY.get((m,k),'')}論文給的多是平均，不是最高點，所以和走路、深蹲比會偏低。</span>")
        else:
            w=WHY.get((m,k));G_.add((m,k)) if not w else 0;w=w or G0
            A[k]=dict(c=c,est=1,tier=T,why=f"<b>{T} · 依解剖推論，沒有數字</b><span>{w}。{'' if re.search('數值|數字|沒有人|沒有找到|論文|只看得到|只找到',w) else '沒找到「佔全力幾 %」的量測，'}所以只用斜線的亮暗表示。</span>")
    json.dump(A,open('v14/mov/%s.act.json'%m,'w'),ensure_ascii=False)
print('no reason written:',G_)
