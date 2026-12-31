# computed levels again after a movement's pose changed (2026-12-31: deadlift and sumo deadlift with straight arms, upright row with the wider grip). Same rules as v22/data22.py.
# Measured numbers and tiers are left alone; only entries that came from the mechanics run (calc, not inf) get their curve and level from the new run, and say so if the level changed.
# python v27/recalc.py <walker> move ...        (after v26/run26.py 24 move ...)
import sys,json,re,numpy as np;sys.path[:0]=['v16'];from pick import curve
D=sys.argv[1]+'/';NUM=set('gas sol ta ext fib fbr tp rf vl vm vi bf st sm gx gm gn tfl add ilp sar ers'.split());SHIN=set('ta ext fib fbr'.split());SHY=set('ra obl gm gn'.split())
HANG=('deadlift','sumo');LOW='算出來幾乎用不到它。和有實測的肌肉核對過，這種大約四塊有一塊其實超過 20%，所以別當成完全沒出力。';MID='算出來在 5–40% 之間；和實測核對過，再細就分不準，所以只寫「低到中」。';HI='算出來超過 40%；和實測核對過，這種幾乎都在 20% 以上，所以寫「中到高」。'
for m in sys.argv[2:]:
    d=json.load(open(D+m+'.json'));A=d['act'];ch=[]
    for k,e in A.items():
        if not e.get('calc') or e.get('inf'):continue
        if m in HANG and k not in NUM:continue      # arms hanging straight under a bar: the run lets the elbow flexors and the shoulder carry what bone and ligament carry in a locked arm (biceps 69 % in the sumo deadlift), so the arm and shoulder levels of these two stay as they were
        c=curve(m,k)
        if c is None:continue
        p=float(c.max())*100;was=e.get('lv') or ('很低' if e.get('uv') else '算不準' if e.get('na') else '?');T=e.get('tier');why=e.get('why','');say=(re.search(r'照 75 公斤的人.*?算。',why) or [''])[0]
        if e.get('na'):continue                      # set aside for a reason that does not depend on the pose
        e['c']=np.round(c/c.max(),3).tolist()
        if T:
            now='低到中' if p<40 else '中到高';e['lv'],e['m']=now,25 if p<40 else 50;e['why']=why.replace(MID,'§').replace(HI,'§').replace('§',MID if p<40 else HI)
        else:
            if p>=(60 if k in NUM else 70):now=was
            elif p<5:
                now='很低';e.pop('lv',None);e.pop('m',None);e['uv']=1;e['why']='<b>推算 · 力學計算，不是量測</b><span>'+say+LOW+'</span>'
            else:
                now='低到中' if p<40 else '中到高';e.pop('uv',None);e['lv'],e['m']=now,25 if p<40 else 50;e['why']='<b>推算 · 力學計算，不是量測</b><span>'+say+(MID if p<40 else HI)+'</span>'
        if now!=was:ch.append('%s %s→%s(%.0f)'%(k,was,now,p))
    json.dump(d,open(D+m+'.json','w'),ensure_ascii=False,separators=(',',':'));print(m,'changed:',' '.join(ch) or 'none')
