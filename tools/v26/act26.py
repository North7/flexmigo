# muscle data of the six yoga poses (2026-12-31). Tiers and numbers: research/build-scripts/v26/yoga_emg.md (three open studies give % of full effort; everything else is a tier only).
# What nobody measured gets a level from the mechanics run (v26/run26.py), by the same rules as v22/data22.py; a tier the mechanics cannot back is lit by its tier alone (inf), as fix23.py does.
# New here: a pose can differ left and right muscle by muscle. Each entry may carry l and r, the share of its size shown on the left and on the right (the page falls back to the movement's solo for the right).
# Left is the standing leg of the tree and the front leg of the warriors.     python v26/act26.py <walker>     (after run26.py; writes act into <walker>/<pose>.json and v26/ix.json)
import json,sys,numpy as np
W=sys.argv[1];t=np.arange(60)/60
def sm(a,b,x):u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
H=lambda lo:lo+(1-lo)*sm(.05,.30,t)*(1-sm(.70,.95,t))          # into the pose, held, out again; lo = how much of it is already there at the start
LEG,ARM,BACK,PLK=H(.12),H(.04),H(.18),H(.60)                   # legs from standing, arms from hanging, the back, and what already works in the plank the dog starts from
K=json.load(open(W+'/walk.json'));KEYS=[g['key'] for g in K['groups'] if g['key']!='head'];ZH={g['key']:g['zh'] for g in K['groups']}
NUM=set('gas sol ta ext fib fbr tp rf vl vm vi bf st sm gx gm gn tfl add ilp sar ers'.split());SHIN=set('ta ext fib fbr'.split());SHY=set('ra obl gm gn'.split());LEGK=NUM-{'ers'}
STAND='chair tree warrior2 warrior1'.split();SIDED=dict(tree=('站立腳','抬起的腳'),warrior2=('前腳','後腳'),warrior1=('前腳','後腳'))
DO=dict(chair='停在幻椅式',tree='單腳停在樹式',warrior2='停在戰士二式',warrior1='停在戰士一式',downdog='停在下犬式',cobra='停在眼鏡蛇式、手只輕輕扶地')
LIU='Liu 2021，11 位瑜伽老師，停留時的平均';LEH='Lehecka 2021，31 人，多數沒練過，停留時的最高點';MUL='Mullerpatan 2020，8 人，拜日式裡只停 1 秒'
# (pose, muscle): (tier or None, timing, % or None, text, l, r)
TXT={
 ('chair','vl'):('主力',LEG,47.2,f'47% 來自一份研究（{LIU}）。膝蓋彎著不往下掉，靠大腿前側外面這塊撐住',1,1),
 ('chair','vm'):('主力',LEG,35.0,'35% 來自同一份研究（Liu 2021）。和外側那塊一起撐住膝蓋',1,1),
 ('chair','vi'):('主力',LEG,None,'藏在大腿前側深處，一起撐住膝蓋；表面電極量不到它',1,1),
 ('chair','rf'):('輔助',LEG,33.0,'33% 來自同一份研究（Liu 2021）。大腿正前方那條，幫忙撐膝蓋',1,1),
 ('chair','gx'):('輔助',LEG,None,'屁股往後坐時，臀部撐住骨盆，不讓身體往前倒。兩份研究量過（Ni 2014、Beazley 2017），說幻椅式的臀大肌有出力但不特別高；我們只看到摘要，沒有數字',1,1),
 ('chair','ers'):('輔助',BACK,None,'上半身往前傾又舉著手，背要用力才不會駝下去。兩份研究的摘要都說，幻椅式的下背肌肉是所測姿勢裡最高的，但沒有數字',1,1),
 ('chair','add'):('輔助',LEG,None,'大腿內側幫忙把髖撐住，也讓兩個膝蓋不往外開',1,1),
 ('chair','da'):('輔助',ARM,None,'把手臂舉過頭停住。有研究量過（Ni 2014），只看到摘要',1,1),
 ('chair','st'):('穩定',LEG,10.6,'11% 來自同一份研究（Liu 2021）。大腿後側輕輕出力，和前側一起把膝蓋夾穩',1,1),
 ('chair','bf'):('穩定',LEG,9.5,'10% 來自同一份研究（Liu 2021）。大腿後側輕輕出力，和前側一起把膝蓋夾穩',1,1),
 ('chair','sm'):('穩定',LEG,None,'和半腱肌在同一側，表面電極分不開這兩條',1,1),
 ('chair','ta'):('穩定',LEG,None,'重心放腳跟時，小腿前面拉住，人才不會往後倒。有一份研究（Kelley 2018）說幻椅式裡它是所測五塊腿部肌肉中最高的，只看到摘要',1,1),
 ('chair','sol'):('穩定',LEG,None,'小腿深層撐住往前傾的小腿',1,1),
 ('chair','obl'):('穩定',BACK,None,'收住肚子，不讓腰往前塌',1,1),
 ('chair','sa'):('穩定',ARM,None,'手舉高時把肩胛骨轉上去',1,1),
 ('chair','tz'):('穩定',ARM,None,'托住舉高的手臂',1,1),

 ('tree','gm'):('主力',LEG,None,'單腳站時把骨盆拉平，不讓另一邊屁股掉下去。量關節受力的研究（Wang 2013）說樹式的髖外側負擔是站姿裡最大的；唯一量肌電的一份（Lehecka 2021，多數沒練過、腳踩小腿）最高只有 12%，作者自己也說比預期低，所以不寫數字。抬起那隻腳的臀中肌把大腿撐在外開的位置',1,.6),
 ('tree','gn'):('輔助',LEG,None,'在臀中肌底下，一起把骨盆拉平',1,.5),
 ('tree','vl'):('主力',LEG,31.4,f'31% 來自一份研究（{LIU}），量的是站立腳：膝蓋打直不軟掉。這份研究量的肌肉裡它最高，所以列主力。抬起那隻腳沒有人量過，畫得低是推估',1,.2),
 ('tree','vm'):('主力',LEG,27.9,'28% 來自同一份研究（Liu 2021），站立腳。抬起那隻腳沒有人量過，畫得低是推估',1,.2),
 ('tree','vi'):('主力',LEG,None,'藏在大腿前側深處，和外側那塊一起把站立腳的膝蓋撐直；表面電極量不到它',1,.2),
 ('tree','rf'):('輔助',LEG,25.7,'26% 來自同一份研究（Liu 2021），站立腳：幫忙把膝蓋撐直。抬起那隻腳靠它幫忙把大腿抬高，沒有人量過',1,.6),
 ('tree','gas'):('輔助',LEG,None,'身體往前晃時，站立腳的小腿把人拉回來。兩份研究（Kelley 2018、2019）的摘要都說，單腳站的姿勢腳踝周圍的肌肉比大腿肌肉更忙，但沒有佔全力的數字',1,.1),
 ('tree','sol'):('輔助',LEG,None,'站著時一直在出力的那塊小腿肌肉，和腓腸肌一起管前後的晃動',1,.1),
 ('tree','ta'):('穩定',LEG,None,'身體往後晃時，站立腳的小腿前面把人拉回來',1,.1),
 ('tree','fib'):('穩定',LEG,None,'站立腳的腳踝外側出力，不讓腳往外側倒',1,.1),
 ('tree','tp'):('穩定',LEG,None,'撐住站立腳的足弓，不讓腳往內側倒',1,.1),
 ('tree','bf'):('穩定',LEG,11.0,'11% 來自同一份研究（Liu 2021），站立腳：大腿後側輕輕出力，幫忙穩住膝蓋和骨盆',1,.5),
 ('tree','st'):('穩定',LEG,11.1,'11% 來自同一份研究（Liu 2021），站立腳',1,.5),
 ('tree','sm'):('穩定',LEG,None,'和半腱肌在同一側，表面電極分不開這兩條',1,.5),
 ('tree','tfl'):('穩定',LEG,None,'髖部外側前面，幫忙穩住骨盆',1,.6),
 ('tree','gx'):('輔助',LEG,29.0,f'29% 是抬起那隻腳的數字（{LEH}，腳踩小腿的版本）：把膝蓋往外打開。站立腳只有 13%',.44,1),
 ('tree','add'):('輔助',LEG,None,'抬起那隻腳把腳掌用力踩進站立腳的大腿；站立腳的大腿內側頂回去',.5,1),
 ('tree','sar'):('輔助',LEG,None,'把腳抬起來、膝蓋朝外、腳掌擺到大腿上，正好是這條肌肉的作用；所以只有抬起那隻腳在用',.12,1),
 ('tree','ilp'):('輔助',LEG,None,'把抬起那隻腳的大腿抬高停住；它在深處，量不到',.12,1),
 ('tree','obl'):('穩定',BACK,None,'收住肚子，身體不左右歪',1,1),
 ('tree','ers'):('穩定',BACK,None,'讓上半身站直',1,1),

 ('warrior2','vl'):('主力',LEG,47.7,f'48% 來自一份研究（{LIU}），量的是彎著的前腳：靠它撐住不往下沉。伸直的後腳只有 9%',1,.18),
 ('warrior2','vm'):('主力',LEG,32.9,'同一份研究（Liu 2021）：前腳 32%，後腳 33%。後腳靠它把膝蓋打直繃緊',.97,1),
 ('warrior2','vi'):('主力',LEG,None,'藏在大腿前側深處，跟著股外側肌一起撐住前膝；表面電極量不到它',1,.25),
 ('warrior2','rf'):('輔助',LEG,21.7,'同一份研究（Liu 2021）：前腳 20%，後腳 22%',.91,1),
 ('warrior2','add'):('輔助',LEG,None,'兩腳開得很大，大腿內側夾住，腳才不會滑開。量關節受力的兩份研究都說，戰士二髖部往內夾的負擔是站姿裡最大的；沒有人量它的肌電',1,1),
 ('warrior2','st'):('輔助',LEG,30.6,'31% 是後腳的數字（Liu 2021）：大腿後內側用力，把腳往地板踩穩。前腳只有 11%',.35,1),
 ('warrior2','sm'):('輔助',LEG,None,'和半腱肌在同一側，表面電極分不開這兩條',.35,1),
 ('warrior2','bf'):('穩定',LEG,13.0,'同一份研究（Liu 2021）：前腳 13%，後腳 13%。輕輕出力，把膝蓋夾穩',.96,1),
 ('warrior2','sol'):('穩定',LEG,None,'小腿深層撐住前腳往前傾的小腿',1,.3),
 ('warrior2','fib'):('穩定',LEG,None,'把後腳的外側邊緣壓在地上。量關節受力的研究說，只有戰士二的後腳有這個方向的負擔',.3,1),
 ('warrior2','gx'):(None,LEG,12.9,f'有研究量過（{LEH}）：前腳最高 13%，後腳 12%。教學上常說前腳臀部要用力把膝蓋往外推，但實測不高',1,.91),
 ('warrior2','gm'):(None,LEG,10.5,'同一份研究（Lehecka 2021，最高點）：後腳 11%，前腳 8%',.73,1),
 ('warrior2','dm'):('輔助',ARM,None,'兩手平舉停住，主要靠它。沒有研究量過這個姿勢的三角肌',1,1),
 ('warrior2','da'):('穩定',ARM,None,'幫忙托住平舉的手臂',1,1),
 ('warrior2','dp'):('穩定',ARM,None,'讓平舉的手臂不往前跑',1,1),
 ('warrior2','sup'):('穩定',ARM,None,'把上臂的骨頭穩在肩窩裡；它在深處，量不到',1,1),
 ('warrior2','tz'):('穩定',ARM,None,'托住肩胛骨。有一份研究（Chopp-Hurley 2018）說戰士二的斜方肌和前鋸肌都在 16% 以下，只看到摘要',1,1),
 ('warrior2','ers'):('穩定',BACK,None,'讓上半身立直。有一份研究（Dewan 2023）說戰士姿勢的背肌和腹肌都低於 20%，只看到摘要',1,1),
 ('warrior2','obl'):('穩定',BACK,None,'收住肚子，身體不往前腳倒',1,1),

 ('warrior1','vl'):('主力',LEG,38.9,f'39% 來自一份研究（{LIU}），量的是彎著的前腳：靠它撐住不往下沉。伸直的後腳只有 15%',1,.38),
 ('warrior1','vm'):('主力',LEG,50.4,'50% 是後腳的數字（Liu 2021）：把後腳膝蓋打直、往後踩，是這份研究所有姿勢裡最高的一筆。前腳 28%',.55,1),
 ('warrior1','vi'):('主力',LEG,None,'藏在大腿前側深處，跟著股外側肌一起撐住前膝；表面電極量不到它',1,.4),
 ('warrior1','gx'):('主力',LEG,None,'前腳的臀部撐住骨盆，身體才不會往前趴；後腳的臀部把大腿往後送。同一份研究量到前腳髖部的負擔是五個站姿裡最大的；兩份量肌電的研究（Ni 2014、Beazley 2017）我們只看到摘要，沒有數字',1,.6),
 ('warrior1','rf'):('輔助',LEG,32.5,'同一份研究（Liu 2021）：後腳 33%，髖部前面被拉開，它一邊被拉長一邊出力；前腳 25%',.75,1),
 ('warrior1','add'):('輔助',LEG,None,'大腿內側幫忙撐住前腳的髖，膝蓋不往內倒',1,.6),
 ('warrior1','st'):('穩定',LEG,19.1,'同一份研究（Liu 2021）：後腳 19%，幫忙把腳往後踩穩；前腳 14%',.72,1),
 ('warrior1','bf'):('穩定',LEG,13.8,'同一份研究（Liu 2021）：後腳 14%，前腳 11%',.78,1),
 ('warrior1','sm'):('穩定',LEG,None,'和半腱肌在同一側，表面電極分不開這兩條',.72,1),
 ('warrior1','sol'):('穩定',LEG,None,'小腿深層撐住前腳往前傾的小腿',1,.4),
 ('warrior1','ilp'):('穩定',LEG,None,'後腳的髖部前面被拉開，它拉住，腰才不會往前塌；它在深處，量不到',.25,1),
 ('warrior1','da'):('輔助',ARM,None,'把手臂舉過頭停住。有研究量過（Ni 2014），只看到摘要',1,1),
 ('warrior1','sa'):('穩定',ARM,None,'手舉高時把肩胛骨轉上去',1,1),
 ('warrior1','tz'):('穩定',ARM,None,'托住舉高的手臂',1,1),
 ('warrior1','ers'):('穩定',BACK,None,'讓上半身立直、微微後仰',1,1),
 ('warrior1','obl'):('穩定',BACK,None,'收住肚子，把骨盆轉正朝前',1,1),

 ('downdog','da'):('主力',PLK,None,'手臂伸過頭把地板推開，臀部才能往後上方送。瑜伽教學公認下犬式練肩膀，但沒有打得開的研究量過它的肩膀；最可能有數字的一篇（Ni 2014）只看到摘要',1,1),
 ('downdog','tb'):('主力',PLK,None,'把手肘打直，撐住上半身的重量。沒有研究量過',1,1),
 ('downdog','anc'):('輔助',PLK,None,'在手肘旁邊，幫三頭肌把手肘鎖直',1,1),
 ('downdog','sa'):('輔助',PLK,None,'把肩胛骨往外往上轉，肩膀才不會擠到耳朵',1,1),
 ('downdog','ers'):('輔助',H(.45),27.3,f'27% 來自一份研究（{MUL}）：把背拉長拉平，不讓背拱起來。另外兩份研究的摘要說下犬式的背肌偏低，所以這個數字可能偏高',1,1),
 ('downdog','obl'):('輔助',H(.75),None,'肚子收住、肋骨不外翻，把身體折成倒 V。兩份研究（Ni 2014、Okubo 2024）的摘要說下犬式的腹斜肌明顯，沒有數字',1,1),
 ('downdog','ld'):('穩定',H(.45),19.2,'19% 來自同一份研究（Mullerpatan 2020）。手臂伸過頭時它被拉長，同時出力把肩膀穩住',1,1),
 ('downdog','vl'):('穩定',H(.55),17.2,'17% 來自同一份研究（Mullerpatan 2020）。把膝蓋打直',1,1),
 ('downdog','vm'):('穩定',H(.55),None,'和股外側肌一起把膝蓋打直',1,1),
 ('downdog','vi'):('穩定',H(.55),None,'和股外側肌一起把膝蓋打直；表面電極量不到它',1,1),
 ('downdog','gas'):('穩定',H(.5),15.0,'15% 來自同一份研究（Mullerpatan 2020）。腳跟往下踩時小腿被拉長，帶一點出力',1,1),
 ('downdog','ra'):('穩定',H(.9),15.0,'15% 來自同一份研究（Mullerpatan 2020）。輕輕收住肚子',1,1),
 ('downdog','gx'):('穩定',H(.7),14.0,'14% 來自同一份研究（Mullerpatan 2020）。輕輕出力穩住骨盆',1,1),
 ('downdog','tzl'):('穩定',PLK,14.0,'14% 來自同一份研究（Mullerpatan 2020）。把肩胛骨往下收，脖子才有空間',1,1),
 ('downdog','tz'):('穩定',PLK,None,'幫忙把肩胛骨轉上去',1,1),
 ('downdog','ta'):('穩定',H(.4),None,'把腳背往小腿勾，腳跟才踩得下去。有一份研究（Kelley 2018）說下犬式裡它是所測五塊腿部肌肉中最高的，只看到摘要',1,1),
 ('downdog','rf'):('穩定',H(.4),None,'幫忙把髖折起來。有一份研究（Okubo 2024）說下犬式的股直肌比一般棒式高，只看到摘要',1,1),
 ('downdog','inf'):('穩定',PLK,None,'把上臂往外轉，肩膀打開不內夾',1,1),
 ('downdog','fcu'):('穩定',PLK,None,'手掌壓地時撐住手腕',1,1),

 ('cobra','ers'):('主力',H(.05),22.6,f'23% 來自一份研究（{MUL}）：脊椎兩旁的肌肉收縮，把胸口從地上抬起來。那份量的是手撐得比較直的版本，手推得越多、背自己出的力越少；這裡手只輕輕扶地，背應該更用力，但沒有人量過',1,1),
 ('cobra','ld'):('輔助',H(.05),30.8,'31% 來自同一份研究（Mullerpatan 2020），是那份研究在這個姿勢量到最高的一塊：手往後下方壓地，把胸口往前上方帶',1,1),
 ('cobra','tzl'):('輔助',H(.05),26.8,'27% 來自同一份研究（Mullerpatan 2020）。把肩胛骨往下往後收，肩膀離開耳朵',1,1),
 ('cobra','tb'):('輔助',H(.05),None,'手推地板，幫忙把上半身撐起來。沒有研究量過',1,1),
 ('cobra','vl'):('穩定',H(.1),17.1,'17% 來自同一份研究（Mullerpatan 2020）。大腿繃緊，膝蓋打直貼地',1,1),
 ('cobra','vm'):('穩定',H(.1),None,'和股外側肌一起把大腿繃緊',1,1),
 ('cobra','vi'):('穩定',H(.1),None,'和股外側肌一起把大腿繃緊；表面電極量不到它',1,1),
 ('cobra','gx'):('穩定',H(.1),14.3,'14% 來自同一份研究（Mullerpatan 2020）。屁股輕輕夾住，保護下背',1,1),
 ('cobra','ra'):('穩定',H(.1),14.0,'14% 來自同一份研究（Mullerpatan 2020）。肚子被拉長，帶一點出力控制後仰的幅度',1,1),
 ('cobra','obl'):('穩定',H(.1),None,'收住肚子，不讓腰整個掛下去。相近的上犬式有兩份研究說腹斜肌明顯，只看到摘要',1,1),
 ('cobra','tzm'):('穩定',H(.05),None,'把兩片肩胛骨往中間夾，胸口打開',1,1),
 ('cobra','rho'):('穩定',H(.05),None,'在斜方肌底下，一起把肩胛骨往中間夾',1,1),
 ('cobra','gas'):(None,H(.1),4.3,'有研究量過（Mullerpatan 2020），只有 4%',1,1)}
LV={'主力':50,'輔助':25,'穩定':12};TN={'主力':1,'輔助':2,'穩定':3};IX={}
MID='算出來在 5–40% 之間；和實測核對過，再細就分不準，所以只寫「低到中」。';HI='算出來超過 40%；和實測核對過，這種幾乎都在 20% 以上，所以寫「中到高」。';LOW='算出來幾乎用不到它。和有實測的肌肉核對過，這種大約四塊有一塊其實超過 20%，所以別當成完全沒出力。'
AVG='論文給的是停留時的數字，不是整段最高點，所以和走路、深蹲比會偏低。'
def why(h,x):return'<b>%s</b><span>%s</span>'%(h,x)
def mech(m,k):   # computed level of this muscle: per side, 60 samples over the cycle, or None
    z=np.load('v16/out/%s.npz'%m)
    if 'g_'+k+'_L' not in z:return None
    o=[]
    for s in 'LR':
        v=z['g_'+k+'_'+s];n=len(v);w=np.interp(np.arange(60)/60*n,np.arange(n+1),np.r_[v,v[0]]);F=np.fft.rfft(w);F[max(3,n//2):]=0;o.append(np.clip(np.fft.irfft(F,60),.005,1))
    return o
for m in DO:
    A={};IX[m]={};cnt=dict(measured=0,computed=0,tier_only=0,na=0,low=0);say='照 75 公斤的人%s、用最省力的方式算。'%DO[m]
    for k in KEYS:
        ent=TXT.get((m,k));mc=mech(m,k);sided=m in SIDED
        if mc is not None:
            pl,pr=float(mc[0].max())*100,float(mc[1].max())*100
            if m=='tree':pr=0.        # the lifted leg rests its foot on the other thigh, which the mechanics run does not know: its numbers for that leg are not used
            p=max(pl,pr) if sided else (pl+pr)/2
        if ent:
            T,c,pct,w,l,r=ent;c=np.round(np.clip(c,0,None)/c.max(),3).tolist();e=dict(c=c,est=1)
            if T:e['tier']=T;IX[m][k]=[TN[T],round(pct) if pct else 0]
            if pct:e.update(m=pct,why=why((T+' · ' if T else '')+'一份研究量過，時機是推估',w+'。'+AVG));cnt['measured']+=1
            else:
                ok=mc is not None and {'主力':p>=20,'輔助':5<=p<90,'穩定':3<=p<70}[T] and not(m in STAND and k in SHIN) and k not in('ra','obl')
                if ok:e.update(calc=1,why=why(T+' · 大小是推算，不是量測',w+'。'+say+(MID if p<40 else HI)));e['lv'],e['m']=('低到中',25) if p<40 else('中到高',50);cnt['computed']+=1
                else:e.update(calc=1,inf=1,lv=T,m=LV[T],why=why(T+' · 沒有直接量測',w+'。依這個姿勢的教法和肌肉的作用推論，所以只有等級、沒有數字。'));cnt['tier_only']+=1
            if sided and (l!=1 or r!=1):e['l'],e['r']=l,r
            elif sided:e['r']=1
            A[k]=e;continue
        if mc is None:continue
        c=mc[0] if (m=='tree' or (sided and pl>=pr)) else mc[1] if sided else (mc[0]+mc[1])/2;c=np.round(c/c.max(),3).tolist()
        def na(x):cnt['na']+=1;return dict(c=c,est=1,calc=1,na=1,why=why('推算算不準，所以不給大小',x))
        if k in('ra','obl'):e=na('腹部主要是把身體繃緊，最省力的算法抓不到：有實測的動作裡，算出來平均只有量到的四分之一。')
        elif m in STAND and k in SHIN and p<15:e=na('站著時它要穩住腳踝，最省力的算法抓不到：深蹲時脛前肌實測有 56%，算出來卻接近 0。')
        elif k in SHY and p<10:e=na('它要穩住骨盆，最省力的算法常常漏掉：髖外展時臀小肌實測有 41%，算出來只有 1%。')
        elif p>=(60 if k in NUM else 70):e=na('算出來的力氣大得不合理，也沒有研究提到它在這個姿勢特別出力，所以先不採用。')
        else:
            e=dict(c=c,est=1,calc=1,why=why('推算 · 力學計算，不是量測',say+(LOW if p<5 else MID if p<40 else HI)+('左右兩邊算出來不一樣，所以分開顯示。' if sided and k in LEGK and m!='tree' and p>=5 else '')))
            if p<5:e['uv']=1;cnt['low']+=1
            else:e['lv'],e['m']=('低到中',25) if p<40 else('中到高',50);cnt['computed']+=1
        if sided:
            if m=='tree':e['r']=.3 if k in LEGK else 1
            elif k in LEGK and p>=5:e['l'],e['r']=round(max(pl/p,.1),2),round(max(pr/p,.1),2)
            else:e['r']=1
        A[k]=e
    d=json.load(open(W+'/%s.json'%m));d['act']=A;json.dump(d,open(W+'/%s.json'%m,'w'),ensure_ascii=False,separators=(',',':'));print(m,len(A),cnt,'cloth' in d)
json.dump(IX,open('v26/ix.json','w'),separators=(',',':'));print({m:sum(1 for v in x.values() if v[0]==1) for m,x in IX.items()})
