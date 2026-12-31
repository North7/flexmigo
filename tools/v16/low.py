import sys,json,os,numpy as np;sys.path[:0]=['v16'];from pick import curve
W=json.load(open('v16/before/walk.json'));R=[]
for f in sorted(os.listdir('v16/out')):
    m=f[:-4];A={g['key']:g['squat'] for g in W['groups'] if g.get('squat')} if m=='squat' else json.load(open('v16/before/%s.json'%m))['act']
    for k,v in A.items():
        if v.get('m') and not v.get('calc'):
            c=curve(m,k)
            if c is not None:R.append((m,k,v['m'],c.max()*100))
LEG=set('gas sol ta ext fib fbr tp rf vl vm vi bf st sm gx gm gn tfl add ilp sar ers'.split())
for name,S in(('legs',[r for r in R if r[1] in LEG]),('belly',[r for r in R if r[1] in('ra','obl')]),('upper',[r for r in R if r[1] not in LEG|{'ra','obl'}])):
    for a,b in((0,5),(5,20),(20,40),(40,101)):
        q=[r[2] for r in S if a<=r[3]<b]
        if q:print(name,'calc %d-%d'%(a,b),'n',len(q),'measured median %.0f'%np.median(q),'quartiles %.0f-%.0f'%tuple(np.percentile(q,[25,75])),'over 20:',sum(x>20 for x in q))
    print('   low but measured>20:',[(r[0],r[1],round(r[2])) for r in S if r[3]<5 and r[2]>20])
    e=[abs(r[2]-r[3]) for r in S];print('   within 20 points %.0f%%'%(100*np.mean(np.array(e)<=20)),'median miss %.0f'%np.median(e))
