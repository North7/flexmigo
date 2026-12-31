# final.py <tag> : the comparison picture, online on the left, new on the right; same camera, bar at each one's own moment
import json,sys;P='$WORK/ppf';O=P+'/dl/root/out/';g=sys.argv[1]
co={'body':[.80,.52,.38],'shorts':[.16,.20,.29],'shirt':[.72,.72,.70]};bar=lambda f:dict(v=O+'show_bar.npy',f=f,t=O+'show_bar_t.npy',c=[.45,.46,.48])
on=lambda f:[dict(v=O+('old_bsquat_bodyG.npy' if k=='body' else 'old_bsquat_%s.npy'%k),f=f,t=O+('tri_online.npy' if k=='body' else 'fine_%s.npy'%k),c=co[k]) for k in co]+[bar(f)]
nw=lambda f,b:[dict(v=O+('%s_skin.npy'%g if k=='body' else '%sL_%s.npy'%(g,k)),f=f,t=O+('tri_old.npy' if k=='body' else 'tri_%s.npy'%k),c=co[k]) for k in co]+[bar(b)]
rows=[(0,8,0,[[180,15,.55,.40,1.44,0],[0,10,.55,.40,1.45,0]]),(0,8,0,[[180,48,.85,0,1.43,0],[205,25,.55,.10,1.43,0]]),(2,21,2,[[25,8,1.75,0,.62,.08],[150,14,1.75,0,.62,.08]])]
s=[dict(parts=q,cam=c) for a,b,f,cs in rows for q in(on(a),nw(b,f)) for c in cs];json.dump(s,open(P+'/t/final.json','w'))
l=[dict(parts=q,cam=c) for c in([0,10,.5,-.40,1.45,0],[0,10,.5,.40,1.45,0]) for q in(on(0),nw(8,0))];json.dump(l,open(P+'/t/both.json','w'))
