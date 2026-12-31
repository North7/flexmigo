# before any muscle model: is our squat balanced, and how much does plain squat depth already explain?
import json,sys,numpy as np
S=sys.argv[1];w=json.load(open(S+'/walker/walk.json'));F=np.array(json.load(open(S+'/walker/squat.json'))['frames'],float);C=np.array(w['c0'],float);P=F[:,:,4:7]
print('frames',F.shape,'names',w['bones']);n=F.shape[1]
def rot(q,v):
    u=q[:,:3];s=q[:,3:];return v+2*np.cross(u,np.cross(u,v)+s*v)
def pt(b,x):return P[b]+rot(F[b,:,:4],np.tile(np.array(x)-C[b],(n,1)))
seg=[(.0694,pt(2,C[2]+[0,.12,.02]))]
mid=(P[3]+P[12])/2;sh=(P[8]+P[17])/2;seg.append((.4346,mid+.55*(sh-mid)))
for o in(0,9):
    for m,a,b,k in((.0271,8,9,.577),(.0162,9,11,.457),(.1416,3,5,.41),(.0433,5,6,.44)):seg.append((m,P[a+o]+k*(P[b+o]-P[a+o])))
    seg+=[(.0061,P[11+o]),(.0137,P[6+o]+.45*(P[7+o]-P[6+o]))]
M=sum(m for m,_ in seg);com=sum(m*x for m,x in seg)/M;T=3.6;d=T/n
acc=(np.roll(com,-3,0)-2*com+np.roll(com,3,0))/(3*d)**2;fy=9.81+acc[:,1];cop=com[:,2]-com[:,1]*acc[:,2]/fy
toe=(P[7,:,2]+P[16,:,2])/2;ank=(P[6,:,2]+P[15,:,2])/2;print('mass sum',round(M,3))
print('ankle z %.3f..%.3f  ball z %.3f..%.3f'%(ank.min(),ank.max(),toe.min(),toe.max()));i=np.linspace(0,n-1,13).astype(int)
print('com z   ',com[i,2].round(3));print('cop-ankle',(cop-ank)[i].round(3),'range',(cop-ank).min().round(3),(cop-ank).max().round(3));print('load/bodyweight %.2f..%.2f'%(fy.min()/9.81,fy.max()/9.81))
ang=lambda a,b:np.degrees(np.arccos(np.clip((a*b).sum(1)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1),-1,1)))
kn=ang(P[5]-P[3],P[6]-P[5]);print('knee flex',kn[i].round(0),'max',kn.max().round(1),'at',kn.argmax()/n)
dep=(kn-kn.min())/np.ptp(kn)
for g in w['groups']:
    q=g.get('squat')
    if not q:continue
    c=np.array(q['c'],float);x=np.interp(np.arange(len(c))/len(c)*n,np.arange(n),dep);print('%-3s len %d peak at %3d%% range %.2f r with depth %.2f'%(g['key'],len(c),c.argmax()*100//len(c),np.ptp(c),np.corrcoef(c,x)[0,1]),{k:v for k,v in q.items() if k!='c'})
