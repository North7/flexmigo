# cmp2.py <P> <move> <times> <cloth tag> <skin npy> <every of the frames> : online against the solver on the fine skin, numbers and picture
import sys,json,numpy as np;P,m,fr,tag,sk_,ev=sys.argv[1:7];ev=int(ev);sys.path.insert(0,P+'/t');fr=list(map(int,fr.split(',')));O=P+'/dl/root/out/';sys.argv=['x',P];from cloth0 import near
keys=np.load(O+m+'_drive.npz')['fr'].tolist();F=np.load(O+'tri_old.npy');nb=np.load(O+sk_);c=[np.load(O+'%s_%s.npy'%(tag,k)) for k in('shorts','shirt')];key=lambda j:keys[min(max(ev*j-1,0),len(keys)-1)];n=min(len(nb),len(c[0]));spec=[]
for i,f in enumerate(fr):
    j=min(range(n),key=lambda j:abs(key(j)-f));ob=np.load(O+'old_%s_body.npy'%m)[i].astype(float);oc=[np.load(O+'old_%s_%s.npy'%(m,k))[i].astype(float) for k in('shorts','shirt')]
    for nm,b,q in(('online',ob,oc),('solver',nb[j].astype(float),[x[j].astype(float) for x in c])):
        s=near(np.concatenate(q),b,F)[0];s=s[np.abs(s)<.05];print(m,f,'key',key(j),nm,'cloth inside skin by >0.5 mm: %.2f%%, >2 mm: %.2f%%, deepest %.1f mm'%((s<-.0005).mean()*100,(s<-.002).mean()*100,max(0,-s.min()*1e3)))
    top={'ohp':1.3,'bsquat':.85,'frontsquat':.85}[m]
    for w in(0,1):
        for cam in([20,5,2.4,0,top,.1],[155,10,2.4,0,top,.1],[75,5,2.4,0,top,.1]):
            spec.append(dict(parts=[dict(v=O+(('old_%s_%s.npy'%(m,k)) if w==0 else (sk_ if k=='body' else '%s_%s.npy'%(tag,k))),f=i if w==0 else j,t=O+('tri_old.npy' if k=='body' else ('fine_%s.npy'%k if w==0 else 'tri_%s.npy'%k)),c=co) for k,co in(('body',[.80,.52,.38]),('shorts',[.16,.20,.29]),('shirt',[.72,.72,.70]))],cam=cam))
json.dump(spec,open(P+'/t/%s2.json'%m,'w'))
