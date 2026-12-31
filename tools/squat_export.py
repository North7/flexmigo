import json,sys,numpy as np
o=sys.argv[1];W=json.load(open(o+'/walk.json'));K=json.load(open('squat_f.json'));x=np.arange(60)/60
S=np.array(K['depth'])[::2]
b=lambda c,w,a:a*np.exp(-((x-c)/w)**2)
def cv(base,iso,up=0,dn=0):return np.clip(base+iso*S**1.3+b(.60,.10,up)+b(.30,.10,dn),0,1)
# rough textbook-style shapes (0..1 = guessed effort), NOT data
E=dict(gas=cv(.08,.12,.12),sol=cv(.10,.25,.15),ta=cv(.08,.35,0,.12),ext=cv(.06,.22),fib=cv(.08,.18),tp=cv(.08,.2),rf=cv(.06,.45,.10),vl=cv(.08,.72,.18),vm=cv(.08,.74,.18),bf=cv(.06,.12,.24),st=cv(.06,.10,.20),sm=cv(.06,.10,.22),gx=cv(.05,.30,.55),gm=cv(.10,.22,.12),tfl=cv(.06,.12),add=cv(.05,.32,.35),ilp=cv(.06,.12),sar=cv(.05,.14),ers=cv(.14,.46,.18))
assert set(E)=={g['key'] for g in W['groups']}
json.dump(dict(frames=K['frames'],curves={k:v.round(3).tolist() for k,v in E.items()}),open(o+'/squat.json','w'),separators=(',',':'))
