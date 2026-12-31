# whole numbers can turn up anywhere, so they must stand like a table value: "27 ± 17", "~27%", "27 (12", "| 27 |"
import json,re
exec(open('check.py').read().split("tot=ok=0")[0]);weak={};n=0
for g in 'ABCDE':
    d=json.load(open(f'out/{g}.json'))
    for e in d['exercises']:
        for r in e['data']:
            v=r.get('value')
            if v is None or v!=int(v):continue
            s=d['sources'][r['src']];ids=[x for x in((s.get('pmcid')or''),(s.get('doi')or'').split('/')[-1]) if len(x)>5];fs=[f for f in P if any(i in f for i in ids)] or [f for f in P if s.get('doi') and s['doi'].lower() in txt(f).lower() and os.path.getsize(f)<4e6]
            if not fs:continue
            n+=1;q=f'{int(v)}(?:\\.0+)?';ok=any(re.search(r'(?:(?<![\d.])'+q+r'\s?(?:±|\+/|%|\(|\[|\|))|[~|≈]\s?'+q+r'(?![\d.])',txt(f)) for f in fs)
            if not ok:weak.setdefault(g+':'+r['src'],[]).append((e['id'],r['m'],v,r['where'][:50]))
print('whole numbers',n,'weak',sum(map(len,weak.values())))
for k,v in weak.items():print(k,len(v),v[:5])
t=[f for f in P if 'PMC7345922' in f];
f=[f for f in P if 'PMC7369968' in f or 'ijerph17134626' in f] or [f for f in P if 'Da Silva' in txt(f) and 'Leg press inclined 45' in txt(f)]
x=txt(f[0]);i=x.find('Gonzalez et al. (2017)');
for m in re.finditer(r'Gonzalez et al\. \(2017\)',x):print(x[m.start():m.start()+420],'\n')
