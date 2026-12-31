# joint angles of a move file at a few frames: knees, hips, trunk lean, elbows.  python v26/ang.py file.json [frames]
import json,sys,numpy as np
F=np.array(json.load(open(sys.argv[1]))['frames'])   # bones x 120 x 7
N={'pelvis':0,'thorax':1,'head':2,'thighL':3,'shankL':5,'footL':6,'toeL':7,'humL':8,'ulnaL':9,'handL':11,'thighR':12,'shankR':14,'footR':15,'toeR':16,'humR':17,'ulnaR':18,'handR':20}
P=lambda k,i:F[N[k],i,4:]
def ang(a,b):return np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1)))
for i in [int(x) for x in sys.argv[2:]] or [0,30,60]:
    o=[]
    for S in 'LR':
        t=P('shank'+S,i)-P('thigh'+S,i);s=P('foot'+S,i)-P('shank'+S,i);o.append('knee%s %.0f'%(S,ang(t,s)));tr=P('thorax',i)-P('pelvis',i);o.append('hip%s %.0f'%(S,180-ang(t,tr)))
        u=P('ulna'+S,i)-P('hum'+S,i);f=P('hand'+S,i)-P('ulna'+S,i);o.append('elbow%s %.0f armup%s %.0f'%(S,ang(u,f),S,180-ang(u,tr)))
    tr=P('thorax',i)-P('pelvis',i);o.append('trunk lean %.0f'%ang(tr,np.array([0,1,0.])));o.append('ankles L %s R %s'%(np.round(P('footL',i),2),np.round(P('footR',i),2)));o.append('hipsY %.2f'%P('pelvis',i)[1])
    print(i,' | '.join(o))
