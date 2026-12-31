import sys,json,numpy as np,os
for m in sys.argv[1:]:
    z=np.load('v16/out/%s.npz'%m);A={} if m=='squat' else json.load(open('v16/before/%s.json'%m)).get('act',{});o={}
    for k in z.files:
        if k[:2]=='g_':o.setdefault(k[2:-2],[]).append(z[k])
    pk={g:[round(float(x.max()*100)) for x in v] for g,v in o.items()}
    print('##',m,'| measured>calc:',' '.join('%s %.0f>%s'%(k,v['m'],'/'.join(map(str,sorted(set(pk.get(k,['-'])))))) for k,v in A.items() if v.get('m')),'| tier only:',' '.join('%s(%s) %s'%(k,v.get('tier','')[:1],'/'.join(map(str,sorted(set(pk.get(k,['-'])))))) for k,v in A.items() if not v.get('m')),'| other:',' '.join('%s %s'%(k,'/'.join(map(str,sorted(set(v))))) for k,v in sorted(pk.items(),key=lambda x:-max(x[1])) if k not in A and max(v)>=8))
