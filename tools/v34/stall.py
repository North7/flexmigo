import re,sys,io,contextlib,os
L=[l.split('#')[0].split() for l in open('v19/moves.txt') if l.strip() and l[0]!='#'];src=open('v34/stage.py').read()
for l in L:
    if len(l)<4 or not all(os.path.exists('v19/sim/%s.%s'%(l[0],e)) for e in('raw','out','xs.npz')) or os.path.getmtime('v19/sim/%s.raw'%l[0])<os.path.getmtime('v34/before/c7n.py')-3600:continue
    sys.argv=['x',l[0],l[1],l[3],'0','.2','.35','.5','.8'];f=io.StringIO()
    try:
        with contextlib.redirect_stdout(f):exec(src,{})
        n=[[int(v) for v in re.findall(r'\((\d+), (\d+)\)',s)[k]] for s in f.getvalue().splitlines() for k in range(3)];a=[sum(n[i]) for i in range(len(n))];print('%-11s sim %s  ironed %s  packed %s'%(l[0],a[0::3],a[1::3],a[2::3]),flush=True)
    except Exception as e:print(l[0],'?',repr(e)[:90])
