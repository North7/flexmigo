import sys,json,os,time;sys.path[:0]=['v16'];n=int(os.environ.get('NF') or sys.argv[1]);W=sys.argv[2:];os.environ['NF']=str(n)
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):import mech as m,loads
import numpy as np,re
from concurrent.futures import ProcessPoolExecutor
TT=dict(re.findall(r"\{id:'(\w+)'[^}]*?T:([\d.]+)",open('v16/before/app.js').read()));TT.update(frontsquat='4.4',splitsquat='4.2',deadlift='4.6',kbswing='2.2',cablefly='4',sapulldown='3.8',dbpress='4',skull='3.8',goblet='4.4',sumo='4.6',bridge='3.8',goodmorning='4.6',incdb='4',cgbench='4',uprow='3.6',bbcurl='3.6',chair='8',tree='8',warrior2='8',warrior1='8',downdog='8',cobra='7');SQ=m.full(json.load(open('v16/before/squat.json'))['frames']);TAB=m.knee_tab(SQ)
def touch(p):
    o={}
    for(_,d,b,_),v in p:o[b]=o.get(b,0)+v*d
    return{(m.BN[b],''):[round(float(x)) for x in v] for b,v in o.items()}
def go(k):
    t=time.time();Q=m.full(json.load(open(('v26/mov/%s.json' if os.path.exists('v26/mov/%s.json'%k) else 'v22/mov/%s.json' if os.path.exists('v22/mov/%s.json'%k) else 'v21/mov/%s.json' if os.path.exists('v21/mov/%s.json'%k) else 'v16/before/%s.json')%k))['frames']);env,am,rec=loads.setup(k,Q,float(TT[k]));m.BAD.clear();A,I=m.solve(Q,float(TT[k]),n=n,tab=TAB,env=env,amins=am);o={}
    for g in dict.fromkeys(r['g'] for r in m.ST):
        for s in'LR':i=[j for j,r in enumerate(m.ST) if r['g']==g and r['side']==s];o[g+'_'+s]=(A[:,i]*m.FM[i]).sum(1)/m.FM[i].sum()
    np.savez('v16/out/'+k,rows=np.array(I['rows']),need=I['need'],arm=I['arm'],cap=I['cap'],pas=I['pas'],root=I['root'],slack=I['slack'],A=A,**{'g_'+a:b for a,b in o.items()})
    sl=np.abs(I['slack']).max(0);return k,time.time()-t,max(m.BAD),abs(I['root'][:,:3]).max(),abs(I['root'][:,3:]).max(),[(I['rows'][i],round(float(sl[i]))) for i in np.argsort(-sl)[:4]],touch(I['push'][n//2])
if __name__=='__main__':
    os.makedirs('v16/out',exist_ok=True)
    with ProcessPoolExecutor(2) as e:
        for r in e.map(go,W or list(loads.SPEC)):print('%-9s %.0fs miss %.2f | rest %.1f N %.1f Nm | slack %s | %s'%(*r[:5],r[5],{a[0]+str(a[1]):b for a,b in r[6].items() if any(b)}))
