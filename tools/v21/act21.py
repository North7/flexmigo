# muscle data of the eight movements added 2026-12-30. Tiers and numbers from the literature search of that day (research/健身動作資料.md, two reports, 43 sources); timing is our estimate.
# A number is shown only where a peer-reviewed study gives %MVIC for this movement itself; everything else carries a tier and no number.  python v21/act21.py <walker>   then   run21.py, data21.py
import json,sys,numpy as np
s=open('v14/act14.py').read();exec(s[:s.index('# movement: table entry')].replace("KEYS=[g['key'] for g in json.load(open('v13/before/walk.json'))['groups']]",""))
W=sys.argv[1]
SQ=PUSH(.25);SQH=PUSH(.5);UP=PULL(.2);UPH=PULL(.5)
SW=lambda lo:lo+(1-lo)*np.where(t<.5,(.55+.45*sm(0,.12,t))*(1-sm(.24,.40,t)),.55*sm(.72,.96,t))   # swing: the hips snap forward right after the bottom, rest at the top, then catch the bell on the way down
TOP=bump(.30,.44,.56,.70,.25);BACK_=lambda lo:lo+(1-lo)*np.where(t<.5,1-sm(.08,.30,t),sm(.68,.92,t));RISE=bump(.14,.34,.52,.66,.15)
N_='沒找到「佔全力幾 %」的量測，所以只用斜線的亮暗表示。'
# (move, muscle): (tier, curve, % or None, studies, text)
TXT={
 ('frontsquat','vl'):('主力',SQ,None,0,'蹲下去和站起來都靠大腿前側。前蹲本身找不到讀得到的數字；有研究直接比過，股外側肌在前蹲和背蹲差不多（Contreras 2016，13 人，只看到摘要）'),
 ('frontsquat','vm'):('主力',SQ,None,0,'和股外側肌一起伸直膝蓋。有研究說站起來那一段前蹲比背蹲高（Yavuz 2015，12 人，只看到摘要），但沒有可以引用的數字'),
 ('frontsquat','vi'):('主力',SQ,None,0,'在股直肌底下，一起伸直膝蓋；表面電極量不到它'),
 ('frontsquat','rf'):('輔助',SQ,19.8,1,'20% 來自一份研究（Bozkurt 2025，12 人，70–100% 最大重量），量的是往下蹲那一段的平均；站起來那段更高，但另一份研究只把數字畫在圖上'),
 ('frontsquat','gx'):('主力',PUSH(.18),40.5,1,'41% 來自一篇回顧文章轉述的研究（Neto 2020），是平均還是最高點沒有寫清楚'),
 ('frontsquat','ers'):('穩定',SQH,53.9,2,'54% 是兩份研究的中位數（共 19 人）。槓在身體前面，背要一直撐住才不會被往前拉倒'),
 ('frontsquat','ra'):('穩定',SQH,12.6,1,'13% 來自一份研究（Bautista 2020，7 人）'),
 ('frontsquat','obl'):('穩定',SQH,15.1,1,'15% 來自一份研究（Bautista 2020，7 人）'),
 ('frontsquat','bf'):('輔助',PUSH(.3),None,0,'幫忙伸髖，也穩住膝蓋。前蹲本身沒有數字；背蹲站起來時約 20%'),
 ('frontsquat','add'):('輔助',PUSH(.3),None,0,'蹲得深時幫忙把髖伸直。有研究量過，但數字只畫在圖上'),
 ('frontsquat','da'):('穩定',STAY,None,0,'手肘抬高，把槓架在肩膀前面。有研究量過，但只給原始電壓'),
 ('splitsquat','vl'):('主力',SQ,72.3,3,'72% 是三份研究的中位數（58–105%，共 63 人），量的都是徒手。拿重量做的一份（McCurdy 2021，20 人）整段平均 59%，只看到摘要'),
 ('splitsquat','vm'):('主力',SQ,69.0,3,'69% 是三份研究的中位數（65–176%，共 63 人），量的都是徒手，各研究差很多'),
 ('splitsquat','vi'):('主力',SQ,None,0,'在股直肌底下，一起伸直膝蓋；表面電極量不到它'),
 ('splitsquat','rf'):('輔助',SQ,32.7,3,'33% 是三份研究的中位數（22–52%），量的都是徒手，各研究不一致'),
 ('splitsquat','gx'):('主力',PUSH(.18),None,0,'徒手時量到只有 16–27%（兩份研究）。拿重量的版本有一份量到約 66%（McCurdy 2018，18 人），但我們只看到摘要、動作的定義沒核實到原文，所以不寫數字'),
 ('splitsquat','bf'):('輔助',PUSH(.3),14.5,3,'15% 是三份研究的中位數（11–24%），量的都是徒手。拿重量做到力竭時高很多（Mausehund 2019，最高點 76%，只看到摘要）'),
 ('splitsquat','st'):('輔助',PUSH(.3),27.5,2,'28% 是兩份研究的中位數（14–41%），量的都是徒手'),
 ('splitsquat','gm'):('穩定',SQH,38.8,2,'39% 是兩份研究的中位數（31–47%）。幾乎單腳站，靠它不讓骨盆歪掉'),
 ('splitsquat','ers'):('穩定',SQH,29.9,1,'30% 來自一份研究（Aygun-Polat 2025，21 人，徒手）'),
 ('splitsquat','add'):('輔助',PUSH(.3),None,0,'幫忙把髖伸直，也穩住前腿不往外倒'),
 ('splitsquat','obl'):('穩定',SQH,None,0,'重心在一隻腳上，靠它穩住上身。有研究說比雙腳深蹲高很多，但只有相對比較'),
 ('splitsquat','fcu'):('穩定',STAY,None,0,'握住啞鈴'),
 ('deadlift','gx'):('主力',PUSH(.18),45.2,3,'45% 是三份研究的中位數（35–86%，共 56 人），各研究差很多'),
 ('deadlift','bf'):('主力',PUSH(.25),51.7,3,'52% 是三份研究的中位數（28–74%，共 56 人），各研究差很多'),
 ('deadlift','st'):('輔助',PUSH(.25),27.0,1,'27% 來自一份研究（Escamilla 2002，13 人，經回顧文章轉述）'),
 ('deadlift','sm'):('輔助',PUSH(.25),None,0,'和另外兩條大腿後側肌肉一起伸髖；它在深處，表面電極不容易分開量'),
 ('deadlift','vl'):('輔助',SQ,36.5,2,'37% 是兩份研究的中位數（33–40%，共 41 人）。槓離地那一段靠它把膝蓋伸直'),
 ('deadlift','vm'):('輔助',SQ,33.8,2,'34% 是兩份研究的中位數（32–36%，共 41 人）'),
 ('deadlift','vi'):('輔助',SQ,None,0,'在股直肌底下，一起伸直膝蓋；表面電極量不到它'),
 ('deadlift','ers'):('穩定',SQH,80.4,2,'80% 是兩份研究的中位數（79–82%，共 43 人）。它不負責動，但整段都要把背撐成一直線，所以很高'),
 ('deadlift','gm'):('穩定',SQH,59.3,1,'59% 來自一份研究（Diamant 2021，15 人）'),
 ('deadlift','add'):('輔助',PUSH(.3),None,0,'從低處起來時幫忙伸髖'),
 ('deadlift','ld'):('穩定',SQH,None,0,'把槓留在腿邊，不讓它往前飄。有研究量過，但單位是電壓，而且是不動的拉'),
 ('deadlift','tz'):('穩定',STAY,None,0,'吊住肩膀，不讓重量把它往下扯。有研究量過，但算法不能和其他肌肉比'),
 ('deadlift','tzm'):('穩定',STAY,None,0,'把肩胛骨固定在背上'),
 ('deadlift','fcu'):('穩定',STAY,None,0,'握住槓鈴。有研究直接量過前臂（Pratt 2020，29 人），但摘要沒有數字'),
 ('kbswing','gx'):('主力',SW(.12),53.3,3,'53% 是三份研究的中位數（46–93%，共 47 人）。臀部往前頂的那一下最高，有研究量到約 80%'),
 ('kbswing','bf'):('主力',SW(.12),67.5,2,'68% 是兩份研究的中位數（53–82%，共 40 人）'),
 ('kbswing','st'):('主力',SW(.12),None,0,'兩份研究都說它比股二頭肌還高（Zebis 2013、Del Monte 2020），但我們只看到摘要，拿不到可以引用的數字'),
 ('kbswing','sm'):('輔助',SW(.12),None,0,'和另外兩條大腿後側肌肉一起伸髖'),
 ('kbswing','ers'):('穩定',SW(.3),43.5,4,'44% 是四份研究的中位數（33–61%，共 58 人）。屁股往後時背要撐直'),
 ('kbswing','ld'):('穩定',BACK_(.3),44.5,1,'45% 來自一份研究（Gulgosteren 2025，21 人）。壺鈴落下時把手臂貼回身體'),
 ('kbswing','gm'):('穩定',SW(.3),35.3,1,'35% 來自一份研究（Van Gelder 2015，19 人）'),
 ('kbswing','ra'):('穩定',TOP,25.9,1,'26% 來自一份研究（Andersen 2016，16 人，16 公斤）。壺鈴飄到最高時把身體繃住，不往後仰'),
 ('kbswing','obl'):('穩定',TOP,17.4,2,'17% 是兩份研究的中位數（16–19%，共 30 人）'),
 ('kbswing','vl'):('輔助',SW(.2),None,0,'膝蓋只彎一點，站直時幫忙。有研究量過，但摘要沒有數字'),
 ('kbswing','vm'):('輔助',SW(.2),None,0,'膝蓋只彎一點，站直時幫忙'),
 ('kbswing','da'):('穩定',RISE,None,0,'手只是跟著壺鈴往上，不是用肩膀舉。有研究量過（Abuwarda 2025，24 人），但數字只畫在圖上'),
 ('kbswing','fcu'):('穩定',STAY,None,0,'握住壺鈴，往下甩時拉力最大'),
 ('cablefly','pec'):('主力',UP,None,0,'把張開的手臂往身體前面抱，就是胸大肌的工作。沒有同儕審查的研究量過繩索夾胸；只有一份學位論文說它和臥推差不多（臥推的 93%）'),
 ('cablefly','da'):('輔助',UP,None,0,'和胸大肌一起把上臂往前帶。相近的啞鈴飛鳥量到 19–76%，各研究差很多'),
 ('cablefly','sa'):('輔助',PULL(.3),None,0,'夾到最緊時把肩胛骨往前推'),
 ('cablefly','bb'):('穩定',UPH,None,0,'手肘一直微彎，靠它固定角度'),
 ('cablefly','ra'):('穩定',UPH,None,0,'纜繩想把上身往後拉，靠腹部撐住'),
 ('cablefly','obl'):('穩定',UPH,None,0,'和腹直肌一起撐住上身'),
 ('cablefly','fcu'):('穩定',STAY,None,0,'握住把手'),
 ('sapulldown','ld'):('主力',UP,18.0,1,'18% 來自唯一一份研究（Muyor 2022，20 人）。他們只用體重 30% 的重量（約 22 公斤），所以數字偏低；重量加上去會高很多'),
 ('sapulldown','tb'):('輔助',UP,19.0,1,'19% 來自同一份研究。手肘沒有動，是三頭肌的長頭幫忙把上臂往下帶'),
 ('sapulldown','tmj'):('輔助',UP,None,0,'和背闊肌一起把上臂往下、往後帶'),
 ('sapulldown','dp'):('輔助',PULL(.3),None,0,'把上臂往後帶。研究量的是肩膀前側，沒有量這裡'),
 ('sapulldown','pec'):('輔助',bump(.03,.20,.30,.50,.15),None,0,'手還在高處時，胸大肌下面那一段會幫忙把手臂往下拉。有研究量過，但只給原始電壓'),
 ('sapulldown','ra'):('穩定',UPH,None,0,'纜繩想把上身往上往前拉，靠腹部撐住。有研究量過，但只給原始電壓'),
 ('sapulldown','fcu'):('穩定',STAY,None,0,'握住橫桿'),
 ('dbpress','da'):('主力',UP,63.3,1,'63% 來自一份研究（Dicus 2018，21 人），量的是單手、很輕的重量、每一下最高點的平均。另一份研究說啞鈴比槓鈴高 11–15%，只看到摘要'),
 ('dbpress','dm'):('主力',UP,None,0,'把手臂往上、往外抬。啞鈴版本身找不到數字；站著用啞鈴時它最高（Saeterbakken 2013，只有相對比較）'),
 ('dbpress','tb'):('輔助',PULL(.25),None,0,'把手肘推直。站著用啞鈴時比槓鈴低不少（Saeterbakken 2013，只看到摘要），所以標輔助'),
 ('dbpress','tz'):('輔助',PULL(.3),None,0,'讓肩胛骨跟著往上轉，手才舉得過頭'),
 ('dbpress','sa'):('輔助',PULL(.3),None,0,'讓肩胛骨跟著往上轉。有研究量過，但算法不能和其他肌肉比'),
 ('dbpress','pec'):('穩定',bump(.03,.18,.28,.46,.2),31.0,1,'31% 來自同一份研究（Dicus 2018），個人差異很大。剛推起來時上面那一段會幫忙'),
 ('dbpress','ra'):('穩定',UPH,None,0,'站著推，靠腹部不讓腰往後折。坐著做會低很多'),
 ('dbpress','obl'):('穩定',UPH,None,0,'和腹直肌一起穩住上身'),
 ('dbpress','fcu'):('穩定',STAY,None,0,'握住啞鈴'),
 ('skull','tb'):('主力',PUSH(.25),83.3,1,'83% 來自一份研究（Soncin 2014，10 人，43 公斤做 8 下的重量），量的是三頭肌長頭的整段平均'),
 ('skull','anc'):('輔助',PUSH(.25),None,0,'在手肘旁邊幫忙把手伸直'),
 ('skull','pec'):('穩定',SQH,72.1,1,'72% 來自同一份研究（Soncin 2014）。它不負責動，是把上臂固定在胸口上方；只有一份研究，數字偏高'),
 ('skull','da'):('穩定',SQH,44.1,1,'44% 來自同一份研究（Soncin 2014），做的順序不同差很多（34% 對 54%）'),
 ('skull','ld'):('穩定',SQH,None,0,'槓往頭的方向放時，拉住上臂不讓它跟著倒過去'),
 ('skull','fcu'):('穩定',STAY,None,0,'握住槓')}
MV8='frontsquat splitsquat deadlift kbswing cablefly sapulldown dbpress skull'.split();TN={'主力':1,'輔助':2,'穩定':3};IX={}
for m in MV8:
    A={};IX[m]={}
    for (mm,k),(T,c,p,n,w) in TXT.items():
        if mm!=m:continue
        c=np.clip(c+0*t,0,None);e=dict(c=np.round(c/c.max(),3).tolist(),est=1,tier=T)
        if p:e['m']=p;e['why']=f"<b>{T} · {n} 份研究量過，時機是推估</b><span>{w}。論文給的多是平均，不是最高點，所以和走路、深蹲比會偏低。</span>"
        else:e['why']=f"<b>{T} · 沒有直接量測</b><span>{w}。{N_}</span>"
        A[k]=e;IX[m][k]=[TN[T],round(p) if p else 0]
    d=json.load(open(W+'/%s.json'%m));d['act']=A;json.dump(d,open(W+'/%s.json'%m,'w'),ensure_ascii=False,separators=(',',':'));print(m,len(A),[k for k in A if 'm' in A[k]])
json.dump(IX,open('v21/ix.json','w'),separators=(',',':'))
