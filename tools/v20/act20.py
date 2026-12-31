# muscle data of the three forearm movements. Nobody measured the dumbbell versions themselves (search of 2026-12-30, 13 sources, research/健身動作資料.md), so tiers come from the nearest tasks and anatomy and carry no number; timing is our estimate.
# python v20/act20.py <walker>   then   python v20/data20.py <walker>
import json,sys,numpy as np
s=open('v14/act14.py').read();exec(s[:s.index('# movement: table entry')].replace("KEYS=[g['key'] for g in json.load(open('v13/before/walk.json'))['groups']]",""))
W=sys.argv[1]
UP=PULL(.12);REST=lambda lo:lo+0*t
TXT={
 ('wristcurl','fcu'):('主力',UP,'把手腕往上捲的就是前臂內側這一群屈腕肌，這裡用尺側屈腕肌代表。沒有人量過啞鈴腕彎舉本身；最接近的是手心朝上、用力到七成五的等長屈腕（Ikeda 2025，20 人），尺側屈腕肌約 73%'),
 ('wristcurl','ecu'):('穩定',STAY,'前臂外側的伸腕肌一起繃著，穩住手腕。同一份等長屈腕研究裡約 14–16%'),
 ('revwrist','ecu'):('主力',UP,'把手背往上抬的是前臂外側這一群伸腕肌，這裡用尺側伸腕肌代表。最接近的是手心朝下、用力到七成五的等長伸腕（Ikeda 2025，20 人），約 71%；另一份直接量啞鈴伸腕的研究（Andersen 2010）我們只看到摘要，拿不到數字'),
 ('revwrist','fcu'):('穩定',STAY,'握住啞鈴要靠屈指肌，屈腕肌也一起穩住手腕。等長伸腕研究裡約 11–12%，重量輕時可能更低'),
 ('forearmrot','fcu'):('主力',H1(.12),'重量偏在拇指那一側。手心朝上的這一半，重量想把前臂繼續往外翻，要靠旋前的肌肉拉住、再轉回來。模型沒有單獨的旋前圓肌，用前臂內側這一群代表；彈力帶旋前的研究（Fukunaga 2023，10 人）裡旋前圓肌最高約 73%、屈指淺肌約 64%，尺側屈腕肌本身只有 27%'),
 ('forearmrot','bra'):('輔助',H1(.2),'肱橈肌在旋前時會幫忙（Boland 2008，10 人，細針電極），但比彎手肘時低；肱肌沒有可用的數字，我們把兩塊畫在一起'),
 ('forearmrot','bb'):('主力',H2(.12),'手心朝下的這一半，重量想把前臂繼續往內翻，靠二頭肌和更深的旋後肌拉住、再轉回來。全力等長旋後時二頭肌約 52%（Bader 2018，11 人）；重量輕的時候主要是旋後肌在做，二頭肌會低很多'),
 ('forearmrot','ecu'):('穩定',STAY,'握住時撐住手腕，不讓它被重量帶歪')}
for m in('wristcurl','revwrist','forearmrot'):
    A={}
    for (mm,k),(T,c,w) in TXT.items():
        if mm!=m:continue
        c=np.clip(c,0,None);A[k]=dict(c=np.round(c/c.max(),3).tolist(),est=1,tier=T,why=f"<b>{T} · 依相近動作和解剖推論，沒有數字</b><span>{w}。條件和啞鈴不同，數字不能直接搬過來，所以只用斜線的亮暗表示。</span>")
    d=json.load(open(W+'/%s.json'%m));d['act']=A;json.dump(d,open(W+'/%s.json'%m,'w'),ensure_ascii=False,separators=(',',':'));print(m,list(A))
