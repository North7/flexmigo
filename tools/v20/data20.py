# computed levels for the three forearm movements only; the same rules as v16/data.py, read from and written to the walker folder. python v20/data20.py <walker>
# fill what nobody measured: legs, hips and back get a rounded number, chest shoulders and arms only low / middle / high. python v16/data.py <walker>
import sys,json,re,collections,numpy as np;sys.path[:0]=['v16'];from pick import curve
D=sys.argv[1]+'/';K=json.load(open('v16/before/walk.json'));KEYS=[g['key'] for g in K['groups'] if g['key']!='head'];ZH={g['key']:g['zh'] for g in K['groups']}
NUM=set('gas sol ta ext fib fbr tp rf vl vm vi bf st sm gx gm gn tfl add ilp sar ers'.split());SHIN=set('ta ext fib fbr'.split());SHY=set('ra obl gm gn'.split())
DO=dict(wristcurl='兩手各拿 8 公斤做腕彎舉',revwrist='兩手各拿 5 公斤做反握腕彎舉',forearmrot='兩手各拿 4 公斤、重量偏在拇指側轉前臂')
STAND='squat lunge calf bsquat rdl bentrow shrug ohp latraise frontraise revfly curl hammer pushdown ohext facepull pallof'.split()
CNT=collections.Counter();LOG=[]
ARMS=set('fcu ecu bra bb tb anc da dm dp pec ld tz tzm tzl sa inf sup lev rho tmj'.split())   # these three movements: the trunk and legs only prop the body up, and how much the forearms carry is anybody's guess
def entry(m,k,old):
    c=curve(m,k)
    if c is None:return old
    p=float(c.max())*100;c=np.round(c/c.max(),3).tolist();T=(old or {}).get('tier')
    if T=='出力低':T=None
    say='照 75 公斤的人%s、用最省力的方式算。'%DO[m]
    def why(h,x):return'<b>%s</b><span>%s</span>'%(h,x)
    def na(t):CNT['not reliable']+=1;return dict(c=c,est=1,calc=1,na=1,why=why('推算算不準，所以不給大小',t))
    if k not in ARMS and p>=5 and not T:return na('這個動作裡它只是幫忙撐住坐姿。上身前傾、前臂撐在大腿上，撐多少力因人而異，算不出穩定的大小。')
    LOW='算出來幾乎用不到它。和有實測的肌肉核對過，這種大約四塊有一塊其實超過 20%，所以別當成完全沒出力。';MID='算出來在 5–40% 之間；和實測核對過，再細就分不準，所以只寫「低到中」。';HI='算出來超過 40%；和實測核對過，這種幾乎都在 20% 以上，所以寫「中到高」。'
    if T:
        ok={'主力':p>=20,'輔助':5<=p<90,'穩定':3<=p<70}[T] and not(m in STAND and k in SHIN) and k not in('ra','obl')
        if not ok:CNT['tier kept, no size']+=1;LOG.append('%s %s %s %.0f'%(m,ZH[k],T,p));return old
        r=re.search(r'<span>(.*)</span>',old['why'])[1];r=re.sub(r'(沒找到「佔全力幾 %」的量測，)?所以只用斜線的亮暗表示。','',r)
        o=dict(c=c,est=1,calc=1,tier=T,why=why(T+' · 大小是推算，不是量測',r+say+(MID if p<40 else HI)))
    else:
        if k in('ra','obl'):return na('腹部主要是把身體繃緊，最省力的算法抓不到：有實測的動作裡，算出來平均只有量到的四分之一。')
        if m in STAND and k in SHIN and p<15:return na('站著時它要穩住腳踝，最省力的算法抓不到：深蹲時脛前肌實測有 56%，算出來卻接近 0。')
        if k in SHY and p<10:return na('它要穩住骨盆，最省力的算法常常漏掉：髖外展時臀小肌實測有 41%，算出來只有 1%。')
        if p>=(60 if k in NUM else 70):LOG.append('%s %s na %.0f'%(m,ZH[k],p));return na('算出來的力氣大得不合理，也沒有研究提到它在這個動作特別出力，所以先不採用。')
        o=dict(c=c,est=1,calc=1,why=why('推算 · 力學計算，不是量測',say+(LOW if p<5 else MID if p<40 else HI)))
    if p<5:CNT['very low']+=1;o['uv']=1;return o
    o['lv'],o['m']=('低到中',25) if p<40 else ('中到高',50);CNT[o['lv']]+=1;return o
for m in DO:
    d=json.load(open(D+m+'.json'));A=d['act']
    for k in KEYS:
        if A.get(k,{}).get('m'):continue
        e=entry(m,k,A.get(k))
        if e:A[k]=e
    json.dump(d,open(D+m+'.json','w'),ensure_ascii=False,separators=(',',':'))
print(dict(CNT));print(' | '.join(LOG))
