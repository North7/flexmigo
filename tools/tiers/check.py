import json,glob,re,os,html
P={}
for f in glob.glob('papers/**/*',recursive=True):
    if os.path.isfile(f) and os.path.getsize(f)>300:P[f]=None
def txt(f):
    if P[f] is None:P[f]=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',open(f,errors='ignore').read())))
    return P[f]
for f in glob.glob('$FLEXMIGO',recursive=True):
    if f.endswith(('.txt','.xml','.html','.md')):P[f]=None
tot=ok=0;bad={};nof={}
for g in 'ABCDE':
    d=json.load(open(f'out/{g}.json'))
    for e in d['exercises']:
        for r in e['data']:
            v=r.get('value')
            if v is None:continue
            s=d['sources'][r['src']];ids=[x for x in((s.get('pmcid')or''),(s.get('doi')or'').split('/')[-1],re.sub(r'\D','',str(s.get('pmid')or''))) if len(x)>5];m=re.search(r'pubmed[^\d]*(\d{6,})',s.get('url')or'');ids+= [m[1]] if m else []
            fs=[f for f in P if any(i in f for i in ids)];tot+=1;hay=[f for f in fs]
            if not hay:hay=[f for f in P if s.get('doi') and s['doi'].lower() in txt(f).lower() and os.path.getsize(f)<4e6]
            if not hay:nof.setdefault(g+':'+r['src'],[]).append(e['id']);continue
            c={f'{v:g}',f'{v:.1f}',f'{v:.2f}'};hit=any(re.search(r'(?<![\d.])'+re.escape(q)+r'(?!\d|\.\d)',txt(f)) for q in c for f in hay)
            if hit:ok+=1
            else:bad.setdefault(g+':'+r['src'],[]).append((e['id'],r['m'],v,r['where'][:60],r['seen']))
print('rows',tot,'number found in the saved text',ok,'not found',sum(map(len,bad.values())),'no saved text',sum(map(len,nof.values())))
for k,v in bad.items():print('BAD',k,len(v),v[:4])
for k,v in nof.items():
    s=json.load(open(f'out/{k[0]}.json'))['sources'][k[2:]];print('NOFILE',k,len(v),s['cite'][:70],s.get('pmcid'),s.get('seen'))
