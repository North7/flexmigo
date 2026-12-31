# what each hand of each move holds or leans on, read from the page (v23/survey.json), as a short list of cases to solve
import json,numpy as np
SV=json.load(open('v23/survey.json'))
RACK={'frontsquat'};   # front rack: the hand is open under the bar, which lies on the fingers; knuckles bent back by its weight, finger ends hooked a little round it
OPEN={'crunch','situp','deadbug','backext'};STRAIGHT=set();ASX=set()   # twist: the two palms meet on the trunk's middle plane, which lies at z = .0704 in either hand's own numbers   # ASX: the bar crosses this hand at 60 degrees, so it gets the plain grip of its thickness
# yoga (2026-12-31): nothing is held, so the page has nothing to survey; each pose takes a hand already solved.
# Arms up or out, and palms together: fingers straight and side by side (the pressed-together case of the twist). Hands on the floor: the push-up's flat palm, at the same wrist height.
_T=('plane',70.5,(0,0,-1),'together');_P=('plane',66.5,(0,0,-1));YOGA=dict(chair=_T,tree=_T,warrior2=_T,warrior1=_T,downdog=_P,cobra=_P)
for _m in YOGA:SV.setdefault(_m,dict(grip=-1,h=[]))
def spec(move,i):
    if move in YOGA:return YOGA[move]
    v=SV[move];g=v['grip'];g=g[i] if isinstance(g,list) else g;sg=1-2*i
    hs=[h for h in v['h'] if h['i']==i]
    if g==0:return ('rest',)
    if move in RACK:return ('rack',)
    if g>0:
        if move=='abwheel':return ('rod',14.8,(1.,0.,0.),81)
        c=[c for c in hs[0]['cyl'] if c['r']<.03][0];a=np.array(c['a']);a=a*np.sign(a[0] or 1)
        if move in ASX:a=np.array([1.,0,0])
        e=max(sg*c['a'][0]*c['t'][0],sg*c['a'][0]*c['t'][1]);stop=int(round((e-.004)*1000)) if e<.085 else None
        r=round(c['r']*1000,1);r=14.0 if r==13.0 else r   # the 13 mm curl bar takes the 14 mm grip: solved on its own, the thumb ended up standing off the bar
        return ('rod',r,tuple(np.round(a*[1,sg,sg],2).tolist()),stop)   # axis written as for a left hand
    if move=='twist':return ('plane',70.5,(0,0,-1),'together')
    if move in STRAIGHT:return ('straight',)
    if move in OPEN:return ('open',)
    if move=='sideplank' and i==1:return ('open',)
    hit=[h['pl'] for h in hs if h['pl']]+[h['pl'] for h in v['h'] if h['pl']]
    if not hit:return ('open',)
    p=hit[0];n=np.array(p['n'])*[sg,1,1];return ('plane',round(p['z']*2000)/2,tuple(np.round(n,2).tolist()))
if __name__=='__main__':
    from collections import defaultdict
    cl=defaultdict(list)
    for m in SV:
        for i in(0,1):cl[spec(m,i)].append(m+'LR'[i])
    for k,v in sorted(cl.items(),key=lambda t:str(t[0])):print(k,len(v),' '.join(v[:14]))
    print(len(cl),'cases')
