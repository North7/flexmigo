import numpy as np,json
z=[np.load('v15/sq%d.npz'%i) for i in range(4)];W=json.load(open('v15/before/walk.json'));me={g['key']:g['squat'].get('m') for g in W['groups'] if g.get('squat')}
for k in z[0]:
    if k[:2]=='g_':print(k[2:],[round(float(q[k].max())*100) for q in z],'at',round(z[0][k].argmax()/60,2),me.get(k[2:]) or '',end=' | ')
print();print('hip',z[0]['slack'][:,0].round(0).tolist())
