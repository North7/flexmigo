# clothview.py <out png> <drive move> tag:frame ... : back, collar and front of every run, solver surfaces as they are
import sys,json,numpy as np;P='$WORK/ppf';O=P+'/dl/root/out/'+__import__('os').environ.get('SUB','');out,mv=sys.argv[1:3];sp=[];z=np.load(O+mv+'_bar.npz');np.save(O+'q_barF.npy',z['F'])
for a in sys.argv[3:]:
    t,f=a.split(':');f=int(f);np.save(O+'q_bar_%s.npy'%a.replace(':','_'),z['Y'][min(max(f-1,0),len(z['Y'])-1)].astype('f4'));pt=[dict(v=O+t+'_body.npy',f=f,t=O+'tri_body.npy',c=[.78,.56,.44]),dict(v=O+t+'_shorts.npy',f=f,t=O+('tri_shorts.npy' if 'SUB' in __import__('os').environ else 'tri_%s_shorts.npy'%('thin' if t[0]=='L' else 'fine')),c=[.16,.2,.3]),dict(v=O+t+'_shirt.npy',f=f,t=O+('tri_shirt.npy' if 'SUB' in __import__('os').environ else 'tri_%s_shirt.npy'%('thin' if t[0]=='L' else 'fine')),c=[.72,.71,.68]),dict(v=O+'q_bar_%s.npy'%a.replace(':','_'),f=0,t=O+'q_barF.npy',c=[.5,.5,.55])]
    b=np.load(O+t+'_body.npy',mmap_mode='r')[f];y=float(np.quantile(b[:,1],.97));y0=y-1.6
    C=json.loads(sys.stdin.read()) if 0 else [[180,8,2.0,0,y-.38,0],[170,35,1.0,0,y-.10,-.03],[20,8,2.3,0,y-.50,0]]
    if 'SUB' in __import__('os').environ:C=[[180,8,2.3,0,y-.55,0],[165,30,1.0,0,y-.10,-.03],[15,8,2.3,0,y-.55,0],[25,5,1.0,0,y-.32,.05],[80,5,1.0,0,y-.32,.05]]
    sp+=[dict(label=a,parts=pt,cam=c) for c in C]
json.dump(sp,open(P+'/t/cv.json','w'));print(len(sp))
