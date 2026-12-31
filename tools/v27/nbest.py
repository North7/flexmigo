# Deep muscles that surface electrodes cannot reach, in movements where the muscles they work with were measured :
# vastus intermedius takes the mean of vastus lateralis and medialis, semimembranosus takes semitendinosus, each from the same movement. Flagged nb (from neighbours), shown as 約 N %, said so in the text.
# Timing and the left/right shares come from the same neighbours. The tier stays. Safe to run again (after any act script that rewrites a movement): python3 v27/nbest.py <walker>   (also rewrites the numbers in app.js's IX)
import json,glob,os,sys,re
D=sys.argv[1]+'/';NB={'vi':['vl','vm'],'sm':['st']};ZH={'vl':'股外側肌','vm':'股內側肌','st':'半腱肌'}
meas=lambda e:bool(e) and e.get('m') and not e.get('calc') and not e.get('lv') and not e.get('na') and not e.get('nb')
def make(k,old,src):   # src: list of (key, entry)
    m=round(sum(e['m'] for _,e in src)/len(src),1);c=[sum(e['c'][i]*e['m'] for _,e in src) for i in range(60)];mx=max(c);c=[round(v/mx,3) for v in c]
    T=(old or {}).get('tier');nums='、'.join('%s %d%%'%(ZH[n],round(e['m'])) for n,e in src)
    if k=='vi':t='它在股直肌底下，貼在皮膚上的電極量不到。它和股外側肌、股內側肌一起伸直膝蓋，所以用同一個動作裡量到的'+nums+(' 取平均' if len(src)>1 else ' ')+'來推估，當參考。'
    else:t='它和半腱肌並排在大腿後內側，表面電極分不開這兩條，所以直接用同一個動作裡量到的'+nums+' 來推估，當參考。'
    e=dict(c=c,est=1,nb=1,m=m,why='<b>%s依旁邊的肌肉推估</b><span>%s</span>'%(T+' · ' if T else '',t))
    if T:e['tier']=T
    for s in('l','r'):
        v=[x.get(s) for _,x in src if x.get(s) is not None]
        if v:e[s]=round(sum(x.get(s,1) for _,x in src)/len(src),2)
    return e
IXN={};n=0
for f in sorted(glob.glob(D+'*.json')):
    mv=os.path.basename(f)[:-5]
    if mv in('walk','fem'):continue
    d=json.load(open(f));A=d.get('act')
    if not A:continue
    ch=0
    for k,nb in NB.items():
        src=[(q,A[q]) for q in nb if meas(A.get(q))]
        if src and not meas(A.get(k)):A[k]=make(k,A.get(k),src);IXN[(mv,k)]=round(A[k]['m']);ch+=1
    if ch:json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'));n+=ch
Wk=json.load(open(D+'walk.json'));G={g['key']:g for g in Wk['groups']}
for mv in('walk','squat'):
    for k,nb in NB.items():
        src=[(q,G[q][mv]) for q in nb if meas(G[q].get(mv))]
        if src and not meas(G[k].get(mv)):G[k][mv]=make(k,G[k].get(mv),src);IXN[(mv,k)]=round(G[k][mv]['m']);n+=1
json.dump(Wk,open(D+'walk.json','w'),ensure_ascii=False,separators=(',',':'))
s=open(D+'app.js').read();i=s.index('const IX={')+9;j=s.index('};\n',i)+1;IX=json.loads(s[i:j]);u=0
for (mv,k),v in IXN.items():
    if mv in IX and k in IX[mv]:IX[mv][k][1]=v;u+=1
open(D+'app.js','w').write(s[:i]+json.dumps(IX,ensure_ascii=False,separators=(',',':'))+s[j:]);print('entries',n,'IX numbers set',u,sorted('%s.%s=%d'%(a,b,v) for (a,b),v in IXN.items()))
