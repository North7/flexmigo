import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
I=[]
for g,ks in dict(A='S2 S3 S4 S8 S21',B='B1 B4 B11 B12 B14 B24 B27 B29 B36',C='C4 C8 C17',D='D14 D19',E='E14 E15').items():
    d=json.load(open(f'out/{g}.json'))['sources']
    for k in ks.split():
        p=d[k].get('pmcid')
        if p:I.append((g+':'+k,'PMC'+p.replace('PMC','')))
        else:print(g,k,'no pmcid',d[k].get('url'))
def go(x):
    k,p=x;f=f'papers/R/{p}.xml';best=0
    for u in(f'https://www.ebi.ac.uk/europepmc/webservices/rest/{p}/fullTextXML',f'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={p[3:]}'):
        r=subprocess.run(['curl','-s','-m','40',u],capture_output=True).stdout
        if len(r)>best and b'<body' in r:open(f,'wb').write(r);best=len(r)
        if best>20000:break
    return k,p,best
for r in ThreadPoolExecutor(3).map(go,I):print(*r)
