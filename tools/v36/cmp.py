# cmp.py <P> <move> <times,> : how much runs into each other, online version against the solver; and the spec for the picture
import sys,json,numpy as np;sys.path.insert(0,sys.argv[1]+'/t');from scipy.spatial import cKDTree
P,m,fr=sys.argv[1:4];fr=list(map(int,fr.split(',')));O=P+'/dl/root/out/';A=sys.argv[:];sys.argv=['x',P];from cloth0 import near
z=np.load(O+m+'_drive.npz');keys=z['fr'].tolist();nb=np.load(O+'N_%s_body.npy'%m);ns=np.load(O+'N_%s_shorts.npy'%m);nt=np.load(O+'N_%s_shirt.npy'%m);S=z['S'];SF=np.load(P+'/b/body0.npz');rest=np.load(P+'/b/solid.npz')
def selfin(V,F,R0,mask):   # skin that is inside another part of the body
    cen=V[F].mean(1);nr=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-15;rc=R0[F].mean(1);i=np.where(mask)[0];d,c=cKDTree(cen).query(V[i],k=24,distance_upper_bound=.045);ok=np.isfinite(d);c=np.where(ok,c,0);far=(np.linalg.norm(rc[c]-R0[i][:,None],axis=2)>.09)&ok
    s=((V[i][:,None]-cen[c])*nr[c]).sum(2);d=np.where(far,d,9);k=d.argmin(1);a=np.arange(len(i));hit=(d[a,k]<9)&(s[a,k]<-.001)&(-s[a,k]>.5*d[a,k]);return hit.mean()*100,(-s[a,k][hit]).max()*1e3 if hit.any() else 0
R0o=np.load('v11/body.npz');Wo=(R0o['W']*np.isin(R0o['J'],[11,20])).sum(1);mo=(Wo<.2)&(R0o['V'][:,1]>.1)&(R0o['V'][:,1]<1.45)
sf=np.zeros(len(z['X']),bool);sf[np.unique(S)]=1;mn=sf&(rest['WX'][:,[11,20]].sum(1)<.2)&(rest['R'][:,1]>.1)&(rest['R'][:,1]<1.45)
sk,sh,te=[.80,.52,.38],[.16,.20,.29],[.72,.72,.70];spec=[];top={'ohp':1.3,'bsquat':.85,'frontsquat':.85}[m]
for i,f in enumerate(fr):
    j=min(range(1,len(nb)),key=lambda j:abs(keys[min(3*j-1,len(keys)-1)]-f));ob=np.load(O+'old_%s_body.npy'%m)[i].astype(float);oc=[np.load(O+'old_%s_%s.npy'%(m,k))[i].astype(float) for k in('shorts','shirt')]
    r=[]
    for nm,b,F,c,R0,mk in(('online',ob,R0o['F'],oc,SF['V'],mo),('solver',nb[j].astype(float),S,[ns[j].astype(float),nt[j].astype(float)],z['X'],mn)):
        q=np.concatenate(c);s=near(q,b,F)[0];s=s[np.abs(s)<.05];a=selfin(b,F,R0,mk);r.append('%s: cloth inside body %.2f%% deepest %.1f mm; body in itself %.2f%% deepest %.0f mm'%(nm,(s<-.0005).mean()*100,max(0,-s.min()*1e3),*a))
    print(m,'t',f,'frame',j,'key',keys[min(3*j-1,len(keys)-1)]);print('   ',r[0]);print('   ',r[1])
    np.save(O+'old_%s_shirt%d.npy'%(m,i),oc[1])
    for w in(0,1):
        for cam in([20,5,3.1,0,top,.1],[155,10,3.1,0,top,.1],[75,5,3.1,0,top,.1]):
            p=[dict(v=O+('old_%s_%s.npy'%(m,k) if w==0 else 'N_%s_%s.npy'%(m,k)),f=i if w==0 else j,t=O+(('tri_old.npy' if k=='body' else 'fine_%s.npy'%k) if w==0 else 'tri_%s.npy'%k),c=c) for k,c in(('body',sk),('shorts',sh),('shirt',te))];spec.append(dict(parts=p,cam=cam))
json.dump(spec,open(P+'/t/%s.json'%m,'w'))
