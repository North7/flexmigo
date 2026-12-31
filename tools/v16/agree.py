import sys,json,os,numpy as np;sys.path[:0]=['v16'];from pick import curve
src=sys.argv[1];R=[]
W=json.load(open('v16/before/walk.json'));sq={g['key']:g['squat'] for g in W['groups'] if (g.get('squat') or {}).get('m') and not g['squat'].get('calc')}
for f in sorted(os.listdir(src)):
    m=f[:-4];A=sq if m=='squat' else json.load(open('v16/before/%s.json'%m))['act']
    for k,v in A.items():
        if v.get('m'):
            c=curve(m,k,src)
            if c is not None:R.append((m,k,v.get('tier'),v['m'],c.max()*100))
rk=lambda x:np.argsort(np.argsort(x));T=lambda q:(len(q),'median ratio %.2f'%np.median([b/a for *_,a,b in q]),'typical miss %.0f points'%np.median([abs(b-a) for *_,a,b in q]),'rank r %.2f'%np.corrcoef(rk([a for *_,a,_ in q]),rk([b for *_,b in q]))[0,1])
LEG=set('gas sol ta ext fib fbr tp rf vl vm vi bf st sm gx gm gn tfl add ilp sar ers'.split())
print('legs+back main/helper',T([r for r in R if r[1] in LEG and r[2]!='出力低']));print('legs+back all',T([r for r in R if r[1] in LEG]));print('arms/chest/upper back main/helper',T([r for r in R if r[1] not in LEG|{'ra','obl'} and r[2]!='出力低']));print('arms all',T([r for r in R if r[1] not in LEG|{'ra','obl'}]));print('belly',T([r for r in R if r[1] in('ra','obl')]))
for k in dict.fromkeys(r[1] for r in R):
    q=[r for r in R if r[1]==k];print(k,'%d'%len(q),' '.join('%s %.0f>%.0f'%(a,c,d) for a,_,_,c,d in q))
