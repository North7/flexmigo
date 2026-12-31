# squat: measured stays measured; what nobody measured gets the computed value and says so. python v15/data.py <walker>
import json,sys,numpy as np
D=sys.argv[1];K=json.load(open('v15/before/walk.json'));z=np.load('v15/sq0.npz');G={g['key']:g for g in K['groups']};pk=lambda k:float(z['g_'+k].max())*100
def cur(k):
    c=np.maximum(z['g_'+k],0);return [round(float(x),3) for x in c/c.max()]
LIT=dict(gx=(14.4,'三份研究、88 人徒手深蹲，平均 14–22%。徒手深蹲對臀大肌其實不重，加了重量才會明顯變高。起伏來自另一份 12 人的量測。'),
 gm=(19.2,'兩份研究、18 人徒手深蹲，平均 18–21%，主要在穩住骨盆。起伏來自另一份 12 人的量測。'),
 ers=(40.4,'一份研究、12 人徒手深蹲的平均。什麼時候高低是照動作推算，我們自己算出來的最高點是 %d%%，和實測接近。'%round(pk('ers'))),
 ra=(9.2,'一份研究、12 人徒手深蹲的平均，全程都很輕。'))
for k,(m,t) in LIT.items():
    s=G[k]['squat']=G[k].get('squat') or {};s.setdefault('c',cur(k) if k!='ra' else [1.]*60);s.update(m=m,est=1,why='<b>實測平均</b><span>'+t+'</span>')
CK='同一套算法拿有實測的肌肉核對：下背算 %d%%、量到約 40%%，大腿後側算 %d%%、量到約 8%%，都接近；大腿前側算 %d–%d%%、量到 35–43%%，偏高。'%(round(pk('ers')),round(pk('bf')),round(min(pk('vl'),pk('vm'))),round(max(pk('vl'),pk('vm'))))
HEAD='<b>推算 · 力學計算，不是量測</b><span>75 公斤的人徒手做這個深蹲，用最省力的方式撐住全身，這塊肌肉大約要出多少力。'
LEG=set('ext fib fbr tp sm tfl add ilp sar vi gn obl'.split());cal=(34.9+43.4)/(pk('vl')+pk('vm'))
for k,g in G.items():
    if (g.get('squat') or {}).get('m'):continue
    if k=='head' or 'g_'+k not in z:print('left out',k);continue
    m=pk(k);t=HEAD
    if k=='vi':m*=cal;t='<b>推算 · 力學計算，不是量測</b><span>它在大腿前側最深層，表面電極量不到。先用力學算，再照旁邊兩塊的實測比例調低。'
    t+='' if k in LEG else '手往前舉著保持平衡，肩膀和背就要出力。上半身沒有深蹲的實測可以核對，只能當參考。'
    g['squat']=dict(c=cur(k),calc=1,est=1,why=t+'</span>',**(dict(m=round(m,1)) if m>=2.5 else dict(uv=1)));print(k,g['zh'],round(m,1),end=' | ')
json.dump(K,open(D+'/walk.json','w'),ensure_ascii=False,separators=(',',':'))

open('v15/ck.txt','w').write(CK)

# depth order of the sheets, one byte per point
sys.path[:0]=['v13']
from lib import rd,mo
h=np.round(255*np.load('v15/tuck.npz')['h']).astype('u1');buf=open('v15/before/body.bin','rb').read();bl=bytearray();o=0
def enc(a):
    a=np.ascontiguousarray(a);n=len(a);raw=a.tobytes();st=len(raw)//n;q=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st));assert np.asarray(mo.decode_vertex_buffer(n,st,q)).tobytes()[:len(raw)]==raw;r=[len(bl),len(q),st];bl.extend(q+b'\0'*(-len(q)%4));return r
for L in K['layers']:
    c=rd(buf,L,'c').copy();c[:,3]=h[o:o+L['count']];o+=L['count']
    for k,v in list(L.items()):
        if k=='c':L[k]=enc(c)
        elif isinstance(v,list):L[k]=[len(bl)]+v[1:];bl.extend(buf[v[0]:v[0]+v[1]]+b'\0'*(-v[1]%4))
open(D+'/body.bin','wb').write(bl);json.dump(K,open(D+'/walk.json','w'),ensure_ascii=False,separators=(',',':'));print('body.bin',len(buf),len(bl))
