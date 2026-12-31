# 2026-12-30: a muscle that has a tier but no number was drawn as grey hatching (timing only), so computed bystanders outshone the movers.
# Now a tier without a number lights up by its tier (主力 50, 輔助 25, 穩定 12, flagged inf = inferred; the panel still shows the tier, never a number).
# In the three forearm movements the chest, shoulders and upper back only prop the arm on the thigh: their computed levels are not reliable and are no longer coloured.   python3 fix23.py <walker>
import sys,json,glob,os
W=sys.argv[1];LV={'主力':50,'輔助':25,'穩定':12};KEEP=set('fcu ecu bra bb tb anc'.split());n=[0,0];ch=[]
for f in sorted(glob.glob(W+'/*.json')):
    d=json.load(open(f));m=os.path.basename(f)[:-5]
    if 'act' not in d:continue
    c0=list(n)
    for k,e in d['act'].items():
        if e.get('tier') in LV and not e.get('m') and not e.get('na') and not e.get('uv'):e.update(m=LV[e['tier']],lv=e['tier'],calc=1,inf=1);n[0]+=1
        elif m in('wristcurl','revwrist','forearmrot') and k not in KEEP and e.get('calc') and e.get('m') and not e.get('tier'):
            d['act'][k]=dict(c=e['c'],est=1,calc=1,na=1,why='<b>推算算不準，所以不給大小</b><span>這個動作裡它只是幫忙撐住坐姿和手臂。前臂撐在大腿上，撐多少力因人而異，算不出穩定的大小。</span>');n[1]+=1
    if n!=c0:json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'));ch.append(m)
print('lit by tier',n[0],'forearm bystanders set aside',n[1]);print(' '.join(ch))
