# Romanian deadlift: arms hung straight (2026-12-31). The trunk and legs stay as they were (v13/mov13.py); only the arms are solved again with the shoulder girdle of the newer movements,
# and the bar hangs as low as straight arms let it (elbows 26 degrees bent before, seen beside Booca All Sports; this body's arm reads 12 at rest). python v27/rdl2.py <walker>  -> v27/mov/rdl.json (frames, bar)
import sys,os,json;sys.path[:0]=['v21','v14','v11','.']
from up21 import *
RD=sys.argv[1];d=json.load(open(RD+'/rdl.json'));F=np.array(d['frames']);BA=np.array(d['bar']);NBN=json.load(open(RD+'/walk.json'))['bones'];n=F.shape[1]
gx=abs(float(F[NBN.index('handL'),0,4]));R_=(LA+LF+.070)*float(os.environ.get('RDARM','1.001'));FR=[];LG=[];NB=[]
lo=BA[:,0].min();hi=BA[:,0].max()
for i in range(n):
    b=B()
    for k,nm in enumerate(NBN[:F.shape[0]]):
        if nm[:-1] in('hum','ulna','rad','hand','clav','scap'):continue
        b.f[nm]=(Ro.from_quat(F[k,i,:4]).as_matrix(),F[k,i,4:].copy())
    s=(hi-BA[i,0])/(hi-lo);y,z=BA[i]
    for _ in range(5):
        b.log={'L':{},'R':{}};b.both(V3(gx,y,z),V3(.25,.2,-1.),t=OV,ext=0,prot=4*s,elev=-2);Sh=b.f['humL'][1];y=Sh[1]-np.sqrt(max(R_**2-(gx-Sh[0])**2-(z-Sh[2])**2,1e-6))
    b.log={'L':{},'R':{}};b.both(V3(gx,y,z),V3(.25,.2,-1.),t=OV,ext=0,prot=4*s,elev=-2);FR.append(b.f);LG.append(b.log['L']);NB.append([y,z])
NB=np.array(NB);print('bar lower by mm %.0f..%.0f'%((BA[:,0]-NB[:,0]).min()*1e3,(BA[:,0]-NB[:,0]).max()*1e3),'| bar y %.3f..%.3f'%(NB[:,0].min(),NB[:,0].max()))
rep('rdl',FR,LG);json.dump(dict(frames=pack(FR),bar=np.round(NB,4).tolist()),open('v27/mov/rdl.json','w'),separators=(',',':'))
