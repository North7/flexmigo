# side plank: the free hand lies on the thigh instead of in it; back extension: the crossed forearms no longer share space
import sys,json,numpy as np;sys.path[:0]=['v14','v13','v11'];W=sys.argv[1];s=open('v14/up14.py').read()
for a,b in(("P@V3(-.205,-.03,.050)","P@V3(-.216,-.03,.050)"),("frame(V3(.10,-1,.12),V3(1,0,0))","frame(V3(-.10,-1,.12),V3(1,0,0))"),("('L',1,.0,.030)","('L',1,.0,.047)")):assert s.count(a)==1,a;s=s.replace(a,b)
g={'__name__':'up15','__file__':'v14/up14.py'};exec(compile(s,'up15','exec'),g);NB=json.load(open('v15/before/walk0.json'))['bones']
for m in('sideplank','backext'):
    d,_=g[m]();o=json.load(open('v15/before_%s.json'%m));a,n=np.array(o['frames']),np.array(d['frames']);print(m,'bones changed',[NB[b] for b in range(25) if np.abs(a[b]-n[b]).max()>2e-3]);o['frames']=d['frames'];json.dump(o,open(W+'/'+m+'.json','w'),ensure_ascii=False,separators=(',',':'))
