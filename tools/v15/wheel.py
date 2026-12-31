# ab wheel: the shoulder blade tipped 10 degrees further than in any other overhead move and dragged the trapezius into the ribs. Hold it at the same limit, turning about the shoulder joint
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as Ro
W=sys.argv[1];o=json.load(open('v15/before_abwheel.json'));F=np.array(o['frames'],float);C=np.array(json.load(open('v15/before/walk0.json'))['c0']);mx=0
for sc,hu in((22,8),(24,17)):
    for i in range(F.shape[1]):
        T=Ro.from_quat(F[1,i,:4]);S=Ro.from_quat(F[sc,i,:4]);v=(T.inv()*S).as_rotvec(degrees=True);x=-v[0];lim=x if x<44 else 44+6*np.tanh((x-44)/6)
        if x<=0:continue
        v[0]=-lim;S2=T*Ro.from_rotvec(v,degrees=True);d=C[hu]-C[sc];p=F[sc,i,4:]+S.apply(d)-S2.apply(d);mx=max(mx,np.linalg.norm(p-F[sc,i,4:]));F[sc,i,:4]=S2.as_quat();F[sc,i,4:]=p
o['frames']=np.round(F,5).tolist();json.dump(o,open(W+'/abwheel.json','w'),ensure_ascii=False,separators=(',',':'));print('blade moved mm',mx*1e3)
