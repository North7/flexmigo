import json,re,random
src=open('check.py').read().split("tot=ok=0")[0];exec(src);random.seed(7)
rows=[]
for g in 'ABCDE':
    d=json.load(open(f'out/{g}.json'))
    for e in d['exercises']:
        for r in e['data']:
            if r.get('value') is not None:rows.append((g,e['id'],r,d['sources'][r['src']]))
A=[x for x in rows if x[1] in('leg_press','romanian_deadlift') or(x[1]=='lunge' and x[2]['src'] in('S1','S11'))];B=random.sample([x for x in rows if x not in A],14)
for g,i,r,s in A+B:
    v=r['value'];ids=[x for x in((s.get('pmcid')or''),(s.get('doi')or'').split('/')[-1]) if len(x)>5]
    for f in [f for f in P if any(q in f for q in ids)][:1]:
        t=txt(f);m=re.search(r'(?<![\d.])('+'|'.join(re.escape(q) for q in{f'{v:g}',f'{v:.1f}',f'{v:.2f}'})+r')(?!\d|\.\d)',t);
        print('##',g,i,r['m'],v,r['stat'],r['where'][:60],'\n  ',t[max(0,m.start()-230):m.end()+40] if m else 'no')
        break
    else:print('##',g,i,r['m'],v,'nofile',r['src'])
