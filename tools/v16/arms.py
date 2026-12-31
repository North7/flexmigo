# largest lever of every strand about each arm/shoulder joint in a few poses: anything longer than the joint's reach is a kinked path
import sys,io,contextlib,json,numpy as np;sys.path[:0]=['v16']
with contextlib.redirect_stdout(io.StringIO()):import mech as m
for mv,k in(('squat',0),('bench',60),('pullup',0),('ohp',60),('bentrow',60)):
    Q=m.full(json.load(open('v16/before/%s.json'%mv))['frames']);M=m.mats(Q[:,k]);P=m.path(M);L=m.length(M);ch=np.linalg.norm(P[:,-1]-P[:,0],axis=1);bad={}
    for j in('clavL','scapL','humL','ulnaL'):
        p=Q[m.ix[j],k,4:7]
        for a in np.eye(3):
            d=(m.length(m.turn(M,j,p,a,2e-3))-m.length(m.turn(M,j,p,a,-2e-3)))/4e-3
            for i in np.where(abs(d)>.19)[0]:bad.setdefault((m.ST[i]['name'][:22],j),[]).append(round(float(d[i])*100))
    print(mv,bad);r=L/np.maximum(ch,.01);print('   wiggle L/chord:',{m.ST[i]['name'][:22]+str(m.ST[i]['c']):round(float(r[i]),2) for i in np.argsort(-r) if m.ST[i]['side']=='L' and r[i]>1.5})
