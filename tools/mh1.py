import json,gzip,numpy as np
def load():
    V=[];F=[];G={};g=None
    for l in open('mh/base.obj'):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '):g=l.split()[1]
        elif l.startswith('f '):
            q=[int(x.split('/')[0])-1 for x in l.split()[1:]];G.setdefault(g,set()).update(q)
            if g=='body':F.append(q if len(q)==4 else q+[q[2]])
    return np.array(V),np.array(F),{k:np.array(sorted(v)) for k,v in G.items()}
def tgt(n,N):
    D=np.zeros((N,3))
    for l in gzip.open('mh/'+n+'.target.gz','rt'):
        p=l.split()
        if len(p)==4 and l[0]!='#':D[int(p[0])]=[float(x) for x in p[1:]]
    return D
V,F,G=load();N=len(V)
V=V+.5*tgt('caucasian-male-young',N)+.5*tgt('asian-male-young',N)+tgt('universal-male-young-averagemuscle-averageweight',N)+.5*tgt('male-young-averagemuscle-averageweight-idealproportions',N)+.15*tgt('universal-male-young-maxmuscle-averageweight',N)
J={k[6:]:V[v].mean(0) for k,v in G.items() if k.startswith('joint-')}
if __name__=='__main__':
    import sys
    b=V[np.unique(F)];print('body verts',len(b),'faces',len(F),b.min(0),b.max(0))
    for k in 'pelvis spine-4 spine-3 spine-2 spine-1 neck head head-2 l-clavicle l-scapula l-shoulder l-elbow l-hand l-finger-3-1 l-finger-3-4 l-upper-leg l-knee l-ankle l-foot-1 l-foot-2 ground'.split():print(k,J[k].round(3) if k in J else None)
    d=json.load(open(sys.argv[1]+'/walk.json'));c=np.array(d['c0']).reshape(-1,3)
    for n,x in zip(d['bones'],c):print(n,x.round(4))
    r=json.load(open('mh/rig.default.json'));b=r.get('bones',r)
    for k in('spine05','spine01','neck01','head','clavicle.L','shoulder01.L','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','upperleg02.L','lowerleg01.L','foot.L','toe3-1.L','finger3-1.L'):print(k,b[k]['head'].get('cube_name') or b[k]['head'],b[k]['tail'].get('cube_name'))
