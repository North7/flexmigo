import sys,numpy as np;P,m,tag,fr=sys.argv[1:5];fr=int(fr);sys.argv=['x',P];sys.path.insert(0,P+'/t');from cloth0 import near
O=P+'/dl/root/out/';F=np.load(O+'tri_old.npy');b=np.load(O+'%s_skin.npy'%tag)[fr].astype(float);h=np.load(O+'%s_body.npy'%tag)[fr].astype(float);S=np.load(O+m+'_drive.npz')['S']
for k in('shorts','shirt'):
    q=np.load(O+'%sL_%s.npy'%(tag,k))[fr].astype(float);q0=np.load(O+'%s_%s.npy'%(tag,k))[fr].astype(float);s=near(q,b,F)[0];s0=near(q0,h,S)[0];i=np.where((s<-.002)&(s>-.05))[0];i=i[np.argsort(s[i])]
    print(k,'points deeper than 2 mm',len(i));[print('   mm %.1f at'%(s[j]*1e3),q[j].round(3),'| against the solid the solver used: %.1f'%(s0[j]*1e3)) for j in i[:8]]
