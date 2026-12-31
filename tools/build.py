import json,csv,re,sys,numpy as np
o=sys.argv[1];W=json.load(open('v7_walk.json'));A=json.load(open('../emg/atlas.json'));D=json.load(open('../emg/digi.json'));F=json.load(open('squat_f2.json'))
R=[r for r in csv.DictReader(open('../emg/atlas/gaitatlas_curves.csv',encoding='utf-8-sig')) if r['number']];DS={r['number']:r for r in csv.DictReader(open('../emg/atlas/gaitatlas_datasets.csv',encoding='utf-8-sig'))}
OK=('CC0-1.0','CC-BY-4.0','CC-BY-3.0-NL');used=set()
def mvc(mv,chs):
    P=[]
    for r in R:
        if r['movement']==mv and r['measure']=='EMG amplitude (%MVC)' and r['statistic']=='mean' and r['channel'] in chs and DS[r['number']]['cohort']=='healthy' and DS[r['number']]['licence'] in OK:
            P.append((max(float(r[str(i)] or 0) for i in range(101)),int(r['n_participants']),r['number']))
    if not P:return None
    used.update(x[2] for x in P);v=np.array([x[0] for x in P]);w=np.array([x[1] for x in P],float)
    return dict(m=round(float((v*w).sum()/w.sum()),1),lo=round(float(v.min()),1),hi=round(float(v.max()),1),mn=int(sum({x[2]:x[1] for x in P}.values())),ms=len({x[2] for x in P}))
x60=np.arange(60)/60*100
nrm=lambda c:np.round(np.asarray(c)/np.max(c),3).tolist()
def per(c):  # 0..100 % curve -> 60 samples, seam closed
    c=np.array(c,float);e=(c[0]+c[-1])/2;w=np.clip(1-np.arange(101)/8,0,1);c=c+(e-c[0])*w+(e-c[-1])*w[::-1];return np.interp(x60,range(101),c)
def sqt(c):
    c=np.array(c,float);p=np.arange(60)/60;y=np.interp(np.clip((p-.03)/.83,0,1)*100,range(101),c);
    q=((p-.86)%1)/.17;m=(p>.86)|(p<.03);y[m]=c[-1]+(c[0]-c[-1])*q[m];return y
def atl(mv,chs,f):
    k='walk' if mv=='Level Walking' else 'squat';P=[A[k][c] for c in chs if c in A[k]]
    if not P:return None
    for p in P:used.update(p['ids'])
    n=np.array([p['n'] for p in P],float);c=(np.array([p['mean'] for p in P])*n[:,None]).sum(0)/n.sum()
    return dict(c=nrm(f(c)),n=int(max(n)),s=max(p['sets'] for p in P),**(mvc(mv,chs) or {}))
S=lambda k,cap=.35:dict(c=nrm(per(D[k])),n=16 if k[0]=='S' else 9,s=1,cap=cap,ref=k[0])
def own(g):return dict(c=g['curve'],n=W['n'][{'gas':'GASnorm','ta':'TAnorm','rf':'RFnorm','vl':'VLnorm','bf':'BFnorm','st':'STnorm','ers':'ERSnorm'}[g['key']]],s=1,ref='V')
MG=['Med. gastrocnemius','Lat. gastrocnemius'];CH=dict(gas=MG,sol=['Soleus'],ta=['Tibialis anterior'],rf=['Rectus femoris'],vl=['Vastus lateralis'],vm=['Vastus medialis'],bf=['Biceps femoris'],st=['Semitendinosus'],gx=['Gluteus maximus'],gm=['Gluteus medius'],fib=['Peroneus longus'],tfl=['Tensor fasciae latae'])
old={g['key']:g for g in W['groups']};G=[]
REN=dict(vm=('股內側肌','Vastus medialis'),gm=('臀中肌','Gluteus medius'),fib=('腓骨長肌','Fibularis longus'))
for g in W['groups']:
    k=g['key'];w=s=None
    if g['measured']:w=own(g);w.update(mvc('Level Walking',CH[k]) or {} if k in CH else {})
    elif k in CH:w=atl('Level Walking',CH[k],per)
    if k in CH:s=atl('Squatting',CH[k],sqt)
    zh,en=REN.get(k,(g['zh'],g['en']));G.append(dict(key=k,zh=zh,en=en,walk=w,squat=s))
NEW=[('dp','三角肌後束','Posterior deltoid',S('S_DELTp'),r'^Spinal part of \w+ deltoid'),('dm','三角肌中束','Middle deltoid',S('S_DELTm'),r'^Acromial part of \w+ deltoid'),('da','三角肌前束','Anterior deltoid',S('S_DELTa'),r'^Clavicular part of \w+ deltoid'),
('ld','背闊肌','Latissimus dorsi',S('P_LD'),r'latissimus dorsi'),('bb','肱二頭肌','Biceps brachii',S('S_BICB'),r'biceps brachii'),('tb','肱三頭肌','Triceps brachii',S('S_TRIC'),r'triceps brachii'),
('fcu','尺側屈腕肌','Flexor carpi ulnaris',S('S_FCU'),r'flexor carpi ulnaris'),('ecu','尺側伸腕肌','Extensor carpi ulnaris',S('S_ECU'),r'extensor carpi ulnaris'),('ra','腹直肌','Rectus abdominis',S('P_RA'),r'rectus abdominis'),
('tz','斜方肌','Trapezius',None,r'trapezius'),('pec','胸大肌','Pectoralis major',None,r'pectoralis major'),('obl','腹斜肌與腹橫肌','Obliques & transversus abdominis',None,r'(external|internal) oblique$|transversus abdominis'),('sa','前鋸肌','Serratus anterior',None,r'serratus anterior'),('bra','肱肌與肱橈肌','Brachialis & brachioradialis',None,r'\b(brachialis|brachioradialis)$'),
('vi','股中間肌','Vastus intermedius',None,r'vastus intermedius'),('gn','臀小肌','Gluteus minimus',None,r'gluteus minimus'),('fbr','腓骨短肌','Fibularis brevis',None,r'fibularis brevis')]
for k,zh,en,w,rx in NEW:
    i=len(G);G.append(dict(key=k,zh=zh,en=en,walk=w,squat=None));c=0
    for n in W['names']:
        if n and re.search(rx,n[0],re.I) and re.search('left|right',n[0],re.I):n[1]=(i+1)*2+(1 if re.search('right',n[0],re.I) else 0);c+=1
    print(k,'pieces',c)
for g in G:
    w=g['walk']
    if w and w.get('cap') and min(w['c'])>.65:w['flat']=1
    if w and w['ref' if 'ref' in w else 'n']=='S':w['uv']=round(max(D[{'dp':'S_DELTp','dm':'S_DELTm','da':'S_DELTa','bb':'S_BICB','tb':'S_TRIC','fcu':'S_FCU','ecu':'S_ECU'}[g['key']]]),1)
    for q in (w,g['squat']):
        if q and (q.pop('cap',0) or q.get('m',99)<10):q['low']=1
def J(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
W['groups']=G;W['src']=[dict(t=re.sub(r'\s+',' ',DS[i]['citation'])[:400],doi=DS[i]['doi'],l=DS[i]['licence']) for i in sorted(used,key=int)]
fr=json.load(open('v7_squat.json'));assert len(fr['frames'])==len(F['frames'])
open(o+'/walk.json','w').write(J(W));open(o+'/squat.json','w').write(J(dict(frames=F['frames'])))
for g in G:print(g['key'],*[(m,{k:v for k,v in g[m].items() if k!='c'},'pk@',int(np.argmax(g[m]['c'])/.6),'min',min(g[m]['c'])) if g[m] else (m,'-') for m in('walk','squat')])
print('sources',len(W['src']))
