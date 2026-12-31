# muscle data of the second eight movements added 2026-12-30. Goblet squat, sumo deadlift and glute bridge come from the tier table (research/動作肌肉分級表.json); the other five from the search of that day (research/健身動作資料.md).
# A number is shown only where a peer-reviewed study gives %MVIC for this movement itself.  python v22/act22.py <walker>   then   run22.py, data22.py
import json,sys,numpy as np
s=open('v14/act14.py').read();exec(s[:s.index('# movement: table entry')].replace("KEYS=[g['key'] for g in json.load(open('v13/before/walk.json'))['groups']]",""))
W=sys.argv[1]
SQ=PUSH(.25);SQH=PUSH(.5);UP=PULL(.15);UPH=PULL(.45);HM=bump(.04,.46,.60,.92,.30);GX=bump(.10,.52,.68,.94,.18);ER=bump(.02,.40,.62,.94,.40)
N_='沒找到「佔全力幾 %」的量測，所以只用斜線的亮暗表示。'
TXT={
 ('goblet','vl'):('主力',SQ,None,0,'蹲下去和站起來都靠大腿前側。只有一份研究直接量過高腳杯深蹲（Collins 2021），說它比地雷管深蹲更用到股四頭肌，但摘要沒有數字'),
 ('goblet','vm'):('主力',SQ,None,0,'和股外側肌一起伸直膝蓋；同一份研究的結論相同，沒有數字'),
 ('goblet','vi'):('主力',SQ,None,0,'在股直肌底下，一起伸直膝蓋；表面電極量不到它'),
 ('goblet','rf'):('輔助',SQ,None,0,'也伸膝蓋，但它同時跨過髖關節，深蹲時出的力比另外三塊少'),
 ('goblet','gx'):('主力',PUSH(.18),None,0,'把髖伸直、站起來的主角。高腳杯深蹲沒有量過臀部，這是依深蹲的研究推的'),
 ('goblet','add'):('輔助',PUSH(.3),None,0,'蹲得深時幫忙把髖伸直'),
 ('goblet','bf'):('輔助',PUSH(.3),None,0,'幫忙伸髖，也穩住膝蓋；深蹲時它出力不高'),
 ('goblet','ers'):('穩定',SQH,None,0,'重量抱在前面，背要一直撐住才不會往前倒。相近的前蹲量到約 54%'),
 ('goblet','gm'):('穩定',SQH,None,0,'穩住骨盆，膝蓋才不會往內倒'),
 ('goblet','bb'):('穩定',STAY,None,0,'彎著手肘，把壺鈴抱在胸前'),
 ('goblet','bra'):('穩定',STAY,None,0,'和二頭肌一起把壺鈴抱在胸前'),
 ('goblet','da'):('穩定',STAY,None,0,'把抱在前面的重量撐住，不讓手臂往下掉'),
 ('sumo','vl'):('主力',SQ,48.0,1,'48% 來自一份研究（Escamilla 2002，13 人，經回顧文章轉述）。兩腳站寬，上身比較直，膝蓋伸直的工作比傳統硬舉多'),
 ('sumo','vm'):('主力',SQ,44.0,1,'44% 來自同一份研究（Escamilla 2002，13 人）'),
 ('sumo','vi'):('主力',SQ,None,0,'在股直肌底下，一起伸直膝蓋；表面電極量不到它'),
 ('sumo','gx'):('輔助',PUSH(.18),37.0,1,'37% 來自同一份研究（Escamilla 2002，13 人）'),
 ('sumo','bf'):('輔助',PUSH(.25),29.0,1,'29% 來自同一份研究（Escamilla 2002，13 人）'),
 ('sumo','st'):('輔助',PUSH(.25),31.0,1,'31% 來自同一份研究（Escamilla 2002，13 人）'),
 ('sumo','sm'):('輔助',PUSH(.25),None,0,'和半腱肌一起伸髖；表面電極分不開這兩條'),
 ('sumo','add'):('輔助',PUSH(.3),None,0,'常聽說相撲硬舉特別練內收肌，但直接比過的研究（30 人）兩種硬舉沒有明顯差別；它幫忙伸髖是確定的'),
 ('sumo','ers'):('穩定',SQH,None,0,'把背撐成一直線。相撲版只有和傳統硬舉的相對比較'),
 ('sumo','tz'):('穩定',STAY,None,0,'吊住肩膀，不讓重量把它往下扯'),
 ('sumo','obl'):('穩定',SQH,None,0,'把身體繃緊。有研究量過，但摘要沒有數字'),
 ('sumo','fcu'):('穩定',STAY,None,0,'握住槓鈴'),
 ('bridge','gx'):('主力',UP,21.3,1,'21% 來自一份研究（11 人）。徒手、雙腳的橋式整體強度不高，沒有一塊肌肉超過約 35%；單腳做會高很多'),
 ('bridge','bf'):('主力',UP,17.8,1,'18% 來自一份研究（30 人）。腳離屁股越遠，大腿後側出的力越多'),
 ('bridge','st'):('輔助',UP,None,0,'和股二頭肌一起伸髖；雙腳橋式沒有量過它'),
 ('bridge','sm'):('輔助',UP,None,0,'和股二頭肌一起伸髖；雙腳橋式沒有量過它'),
 ('bridge','ers'):('穩定',UPH,27.5,2,'28% 是兩份研究的中位數（23–32%，共 50 人）。臀部頂起來後撐住腰'),
 ('bridge','gm'):('穩定',UPH,15.0,3,'15% 是三份研究的中位數（12–21%，共 57 人）'),
 ('bridge','tfl'):('穩定',UPH,10.9,1,'11% 來自一份研究（11 人）'),
 ('goodmorning','st'):('主力',HM,37.3,1,'37% 來自一份研究（Vigotsky 2015，15 人，最大重量的 80%），是整個動作的平均；最高點有 90% 以上'),
 ('goodmorning','bf'):('主力',HM,34.7,2,'35% 是兩份研究的中位數（26–43%，共 49 人）。其中一份的數字來自研討會論文'),
 ('goodmorning','sm'):('主力',HM,None,0,'和半腱肌在同一側，表面電極分不開這兩條'),
 ('goodmorning','gx'):('輔助',GX,None,0,'幫忙把髖伸直。沒有研究量過早安的臀大肌；用模型算的研究說它比硬舉時低不少'),
 ('goodmorning','add'):('輔助',HM,None,0,'內收大肌後面那一段幫忙伸髖'),
 ('goodmorning','ers'):('穩定',ER,71.4,1,'71% 來自同一份研究（Vigotsky 2015）。它不負責動，但槓在背上、上身倒到快水平，整段都要把背撐直'),
 ('goodmorning','gm'):('穩定',ER,None,0,'穩住骨盆。有研究量過，但沒有換算成佔全力的比例'),
 ('goodmorning','obl'):('穩定',ER,None,0,'把身體繃緊'),
 ('incdb','pec'):('主力',SQ,None,0,'把手臂往上、往中間推。沒有研究用可比的方式量過上斜啞鈴推；唯一直接量的一份（Luczak 2013，24 位女性，很輕的啞鈴）只說上半部胸肌比平板時高'),
 ('incdb','da'):('主力',SQ,None,0,'椅背越斜，肩膀前側做得越多。同一份研究說它約是平板啞鈴推的兩倍，但不是佔全力的比例'),
 ('incdb','tb'):('輔助',SQ,None,0,'把手肘推直。上斜啞鈴推沒有人量過三頭肌'),
 ('incdb','sa'):('穩定',SQH,None,0,'穩住肩胛骨'),
 ('incdb','bb'):('穩定',SQH,None,0,'兩手各拿一個，要多穩住手肘'),
 ('incdb','dm'):('穩定',SQH,None,0,'幫忙穩住肩膀。有研究量過，各種推法它都低於前側，摘要沒有數字'),
 ('incdb','fcu'):('穩定',STAY,None,0,'握住啞鈴'),
 ('cgbench','tb'):('主力',SQ,72.2,2,'72% 是兩份研究的中位數（70–74%，共 42 人）。和一般握距比幾乎一樣（70% 對 69%），要握得很寬才明顯變低；所以「窄握更練三頭」只有弱的支持'),
 ('cgbench','pec'):('主力',SQ,72.8,2,'73% 是兩份研究的中位數（52–94%，共 42 人），各研究差很多。和一般握距、寬握沒有明顯差別'),
 ('cgbench','da'):('主力',SQ,90.0,1,'90% 來自一份研究（Saeterbakken 2021，28 人，只能做 6 下的重量），比一般握距略低'),
 ('cgbench','anc'):('輔助',SQ,None,0,'在手肘旁邊幫忙把手伸直'),
 ('cgbench','dm'):('穩定',SQH,29.4,1,'29% 來自同一份研究（Saeterbakken 2021），握寬握窄沒有差別'),
 ('cgbench','ld'):('穩定',SQH,21.4,1,'21% 來自同一份研究，握寬握窄沒有差別'),
 ('cgbench','bb'):('穩定',SQH,12.6,1,'13% 來自同一份研究；握得越寬它越高'),
 ('cgbench','dp'):('穩定',SQH,11.6,1,'12% 來自同一份研究'),
 ('cgbench','sa'):('穩定',SQH,None,0,'穩住肩胛骨'),
 ('cgbench','fcu'):('穩定',STAY,None,0,'握住槓鈴'),
 ('uprow','dm'):('主力',UP,None,0,'把手臂往兩邊抬高的主角。槓鈴直立划船有一份研究量過（McAllister 2013，16 人），握得越寬它越高，但我們只看到摘要，沒有數字'),
 ('uprow','tz'):('主力',UP,None,0,'動作的上半段就是聳肩。有一份量到 85%，但那是啞鈴、很輕的重量、頸部會痛的女性，而且只看到摘要，所以不寫數字'),
 ('uprow','da'):('輔助',UP,None,0,'幫忙把手臂抬起來'),
 ('uprow','dp'):('輔助',PULL(.3),None,0,'手肘往外往上時幫忙；握得越寬它越高'),
 ('uprow','bb'):('輔助',UP,None,0,'彎手肘。有研究說直立划船的二頭肌比其他划船高，沒有數字'),
 ('uprow','bra'):('輔助',UP,None,0,'手心朝下彎手肘時，肱肌和肱橈肌做得比二頭肌多'),
 ('uprow','sa'):('輔助',PULL(.3),None,0,'讓肩胛骨跟著往上轉'),
 ('uprow','sup'):('輔助',UP,None,0,'剛開始把手臂往外抬時幫忙；它在深處，表面電極量不到'),
 ('uprow','tzm'):('穩定',UPH,None,0,'把肩胛骨固定在背上'),
 ('uprow','fcu'):('穩定',STAY,None,0,'握住槓鈴'),
 ('bbcurl','bb'):('主力',UP,59.6,1,'60% 來自一份研究（Uysal 2026，12 人，直槓、最大重量的 65%），是往上彎那一段；放下時約 28%。直槓、曲槓差不多'),
 ('bbcurl','bra'):('主力',UP,67.4,1,'67% 來自同一份研究，量的是肱橈肌；肱肌在深處量不到，我們把兩塊畫在一起'),
 ('bbcurl','da'):('穩定',UPH,None,0,'上臂貼住身體時它只是穩住肩膀；手臂往前抬它就明顯增加。有研究量過，數字只畫在圖上'),
 ('bbcurl','fcu'):('穩定',STAY,None,0,'握住槓，也撐住手腕不被壓彎'),
 ('bbcurl','tz'):('穩定',STAY,None,0,'吊住肩膀，不讓槓鈴把它往下拉'),
 ('bbcurl','ers'):('穩定',UPH,None,0,'重量在身體前面，靠背撐住不往前倒')}
MV8='goblet sumo bridge goodmorning incdb cgbench uprow bbcurl'.split();TN={'主力':1,'輔助':2,'穩定':3};IX={}
for m in MV8:
    A={};IX[m]={}
    for (mm,k),(T,c,p,n,w) in TXT.items():
        if mm!=m:continue
        c=np.clip(c+0*t,0,None);e=dict(c=np.round(c/c.max(),3).tolist(),est=1,tier=T)
        if p:e['m']=p;e['why']=f"<b>{T} · {n} 份研究量過，時機是推估</b><span>{w}。論文給的多是平均，不是最高點，所以和走路、深蹲比會偏低。</span>"
        else:e['why']=f"<b>{T} · 沒有直接量測</b><span>{w}。{N_}</span>"
        A[k]=e;IX[m][k]=[TN[T],round(p) if p else 0]
    d=json.load(open(W+'/%s.json'%m));d['act']=A;json.dump(d,open(W+'/%s.json'%m,'w'),ensure_ascii=False,separators=(',',':'));print(m,len(A),[k for k in A if 'm' in A[k]],'cloth' in d)
json.dump(IX,open('v22/ix.json','w'),separators=(',',':'))
