import json,sys;P='$WORK/ppf';O=P+'/dl/root/out/'
co={'body':[.80,.52,.38],'shorts':[.16,.20,.29],'shirt':[.72,.72,.70]};s=[]
def parts(kind,j):
    if kind=='on':return [dict(v=O+'old_bsquat_%s.npy'%k,f=j,t=O+('tri_old.npy' if k=='body' else 'fine_%s.npy'%k),c=co[k]) for k in co]
    return [dict(v=O+('%s_skin.npy'%kind if k=='body' else '%sL_%s.npy'%(kind,k)),f=j,t=O+('tri_old.npy' if k=='body' else 'tri_%s.npy'%k),c=co[k]) for k in co]
for k,f in(('on',2),('E_bsquat',21),('G_bsquat',21)):s.append(dict(parts=parts(k,f),cam=[25,10,1.0,.25,.42,.18]))
for k,f in(('on',0),('E_bsquat',12),('G_bsquat',12)):s.append(dict(parts=parts(k,f),cam=[180,40,.9,0,1.46,0]))
json.dump(s,open(P+'/t/close.json','w'))
